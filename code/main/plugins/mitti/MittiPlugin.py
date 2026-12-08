## Mitti entity parser for actions, doers, and receivers
import os 
import spacy
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, StrictUndefined
from sympy import true
from plugins.mitti.parsers.ActionParser import ActionParser
from plugins.mitti.parsers.ActionDoerParser import ActionDoerParser
from plugins.mitti.parsers.ActionReceiverParser import ActionReceiverParser
from plugins.mitti.parsers.ActionTemporalParser import ActionTemporalParser
from plugins.mitti.beans.Action import Action
from spacy import displacy
import logging
import json 
import networkx as nx
import uuid


from tinydb import TinyDB, where
db = TinyDB('mitti_plugin_db.json')
db.truncate()

SCRIPT_DIR = Path(__file__).resolve().parent
LOG_FILE = SCRIPT_DIR / "app.log"

## Add list of all prepositions
PREPOSITION_LIST = ["at", "on", "under", "over", "around", "in", "at", "on", "under", "over", "near", "inside", "outside"]

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    force=True,
    format="%(message)s",
    encoding="utf-8",
)

class MittiPlugin:

    # Initialize the Mitti entity parser with a document
    def __init__(self):
        self.verbose_level = 0
        self.type = "processor"
        self.kb = []


    def set_verbosity(self, level = 0):
        self.verbose_level = level 
        logging.info(json.dumps({"event": f"Verbosity set to level {self.verbose_level}"})) if self.verbose_level > 0 else None

    def truncate(self):
        db.truncate()
        logging.info(json.dumps({"event": "Database truncated."})) if self.verbose_level > 0 else None


    def get_root_verb(self,sentence):

        ## Get root verb from sentence 
        return next((token for token in sentence if token.dep_ == "ROOT" and token.pos_ in ("VERB", "AUX")), None)


    def extract_clause_from_sentence(self, sentence, data):

        root_verb = self.get_root_verb(sentence)
        main_verb_clause = self.prepare_clause_for_verb(root_verb)
        main_verb_clause["parent_clause_id"] = None
        data.append(main_verb_clause)

        self._extract_clause_from_verb(root_verb, data)



    def _extract_clause_from_verb(self, verb, data):

        ## Now check if has any advcl children
        advcl_child_list = [child for child in verb.children if child.dep_ == "advcl"]
        if advcl_child_list:
            
            for advcl_verb in advcl_child_list:
                advcl_clause = self.prepare_clause_for_verb(advcl_verb)
                advcl_clause["parent_clause_id"] = verb.i
                advcl_clause["spacy_clause_type"] = "advcl"

                ## Find its mark from verb 
                advcl_clause["marker"] = next((child for child in advcl_verb.children if child.dep_ == "mark"), None)

                data.append(advcl_clause)
                self._extract_clause_from_verb(advcl_verb, data)


        ## Now check if has any xcomp children
        xcomp_child_list = [child for child in verb.children if child.dep_ == "xcomp"]
        if xcomp_child_list:
            for xcomp_verb in xcomp_child_list:
                xcomp_clause = self.prepare_clause_for_verb(xcomp_verb)
                xcomp_clause["parent_clause_id"] = verb.i
                xcomp_clause["spacy_clause_type"] = "xcomp"

                xcomp_clause["marker"] = next((child for child in xcomp_verb.children if child.dep_ == "mark"), None)

                data.append(xcomp_clause)
                self._extract_clause_from_verb(xcomp_verb, data)


        ## Now check if has any ccomp children
        ccomp_child_list = [child for child in verb.children if child.dep_ == "ccomp"]
        if ccomp_child_list:
            for ccomp_verb in ccomp_child_list:
                ccomp_clause = self.prepare_clause_for_verb(ccomp_verb)
                ccomp_clause["parent_clause_id"] = verb.i
                ccomp_clause["spacy_clause_type"] = "ccomp"

                ccomp_clause["marker"] = next((child for child in ccomp_verb.children if child.dep_ == "mark"), None)

                data.append(ccomp_clause)
                self._extract_clause_from_verb(ccomp_verb, data)


        ## Now check has any conj children
        conj_child_list = [child for child in verb.children if child.dep_ == "conj"]
        if conj_child_list:
            for conj_verb in conj_child_list:
                conj_clause = self.prepare_clause_for_verb(conj_verb)
                conj_clause["parent_clause_id"] = verb.i
                conj_clause["spacy_clause_type"] = "conj"
                conj_clause["cc"] = next((child for child in verb.children if child.dep_ == "cc"), None)
                ## With verb find its cc relationship 
                

                data.append(conj_clause)
                self._extract_clause_from_verb(conj_verb, data)


    def prepare_clause_for_verb(self, verb):

        ## create a clause from this verb excluding advcl, xcomp, ccomp, and conj subtrees
        excluded_tokens = {
            token
            for child in verb.children
            if child.dep_ in ("advcl", "xcomp", "ccomp", "conj", "cc")
            for token in child.subtree
        }
        clause = " ".join(
            token.text for token in verb.subtree if token not in excluded_tokens
        )

        return {
            "clause_id": verb.i,
            "semantic_clause_type": "",
            "clause_str": clause,
            "verb": verb.text,
            "spacy_token": verb,
            "spacy_token_id": verb.i,
            "spacy_clause_type": "",
            "parent_clause_id": None
        }

    def prepare_doer_for_verb(self, verb):

        doer_data = []

        ## get child which has nsubj 
        doer = next((child for child in verb.children if child.dep_ == "nsubj"), None)

        if doer:
            main_doer = {
                "doer": doer,
                "type": "main",
                "cc": None,
            }

            doer_data.append(main_doer)


        ## If doer is none then check if verb is sub ordinate i.e conj or xcomp then inherit the doer from the parent verb
        if doer is None and verb.dep_ in ("conj", "xcomp"):
            parent_verb = verb.head
            doer = next(
                (child for child in parent_verb.children if child.dep_ == "nsubj"),
                None,
            )
            if doer is not None:
                doer_data.append({
                    "doer": doer,
                    "type": "main",
                    "cc": None,
                })


        ## find if any other doer linked with this doer with AND OR BUT and append their doer, cc into doer_data
        while doer is not None:
            doer_child = next(
                (child for child in doer.children if child.dep_ == "conj"),
                None,
            )
            if doer_child is None:
                break

            doer_cc = next(
                (child for child in doer.children if child.dep_ == "cc"),
                None,
            )

            if doer_cc is not None and doer_cc.text.lower() in ("and", "or", "but"):
                doer_data.append({
                    "doer": doer_child,
                    "type": "conj",
                    "cc": doer_cc,
                })

            doer = doer_child
                

        return doer_data

    

    def prepare_receiver_for_verb(self, verb):

        receiver_data = []
        receiver = next((child for child in verb.children if child.dep_ in ("dobj", "obj", "dative", "iobj")), None)
        if receiver is not None:
            receiver_data.append({
                "receiver": receiver,
                "type": "main",
                "cc": None,
            })
            
        while receiver is not None:
            receiver_child = next(
                (child for child in receiver.children if child.dep_ == "conj"),
                None,
            )
            if receiver_child is None:
                break

            receiver_cc = next(
                (child for child in receiver.children if child.dep_ == "cc"),
                None,
            )
            if receiver_cc is not None and receiver_cc.text.lower() in ("and", "or", "but"):
                receiver_data.append({
                    "receiver": receiver_child,
                    "type": "conj",
                    "cc": receiver_cc,
                })

            receiver = receiver_child

        return receiver_data

    def prepare_temporal_for_verb(self, verb):

        temp_result = []
        result = ""
        
        ## Parse the verb's children to extract day and time information
        for child in verb.children:
        
            if child.dep_.casefold() == "npadvmod":
                temp_result.append("".join(tok.text_with_ws for tok in child.subtree).strip())
        
            if child.dep_.casefold() == "prep" and child.text.casefold() in {"at", "around", "on", "in", "during", "before", "after", "since", "until", "by"}:
                temp_result.append("".join(tok.text_with_ws for tok in child.subtree).strip())
        
        
        result = " ".join(temp_result)
        return result


    def prepare_location_from_verb(self, verb):

        ## from this verb find any child which is in a prepositional phrase indicating location
        ## Check also that if it is at on then it is not TIME or DATE 
        main_verb_preposition = next(
            (
                child
                for child in verb.children
                if child.dep_ == "prep"
                and child.text.lower() in ("in", "at", "on", "under", "over", "near", "inside", "outside")
            ),
            None,
        )
        if main_verb_preposition is None:
            return None


        ## Find all preposition tokens which are part of this main_verb_preposition subtree
        all_prep_tokens = []
        for token in main_verb_preposition.subtree:
            if token.text.lower() in PREPOSITION_LIST:
                all_prep_tokens.append(token)


        ## Now traverse all prep tokens and check if their pobj is time or location 
        location_data = []
        for prep_token in all_prep_tokens:
            pobj = next((child for child in prep_token.children if child.dep_ == "pobj"), None)
            if pobj is None:
                continue

            ## Check if pobj is related to time     
            if pobj.ent_type_ in ("TIME", "DATE") or pobj.text.lower() in {"morning", "afternoon", "evening", "night", "noon", "midnight"}:
                continue

            location_data.append(" ".join(tok.text_with_ws for tok in prep_token.subtree).strip())

        return " ".join(location_data) if location_data else None

    def extract_entity_from_clauses(self, data):

        for clause in data:
            spacy_token = clause["spacy_token"]
            doer_data = self.prepare_doer_for_verb(spacy_token)
            receiver_data = self.prepare_receiver_for_verb(spacy_token)
            location = self.prepare_location_from_verb(spacy_token)
            temporal = self.prepare_temporal_for_verb(spacy_token)
            clause["verb_temporal"] = temporal
            clause["verb_location"] = location
            clause["verb_doer"] = doer_data
            clause["verb_receiver"] = receiver_data

        return data

        
    def index(self, spacy_doc):

        for i, sentence in enumerate(spacy_doc.sents):
            data = []
            self.extract_clause_from_sentence(sentence, data)
            self.extract_entity_from_clauses(data)
            self.kb.append(data)

                        
        print(json.dumps(self.kb, default=str))


    

    def who_action(self, action):
        
        logging.info(json.dumps({"event": "Searching", "search" : "doer" ,  "action_spacy_token_id": action.i, "action": action.text})) if self.verbose_level > 0 else None

        for sentence in self.kb:
            for clause in sentence:
                if clause["spacy_token_id"] == action.i:

                    ## check if clause is main or subordinate 
                    if clause["parent_clause_id"] is None:
                        return clause["doer"]["spacy_token_id"]

                    else:

                        if clause["spacy_clause_type"] == "advcl":
                            return clause["doer"]["spacy_token_id"]

                        if clause["spacy_clause_type"] == "xcomp":
                            parent_clause_id = clause["parent_clause_id"]

                            ## find clause in self.data which has parent_clause_id = parent_clause_id
                            parent_clause = next((c for c in self.kb if c["clause_id"] == parent_clause_id), None)
                            if parent_clause is not None:
                                return parent_clause["doer"]["spacy_token_id"]

                            return f"Cannot find doer of this action"

                        if clause["spacy_clause_type"] == "ccomp":
                            return clause["doer"]["spacy_token_id"]

                        


        
    
    def whom_doer_action(self, action, doer):
        logging.info(json.dumps({"event": "Searching", "search" : "receiver" , "action_spacy_token_id": action.i, "action_text": action.text, "doer_spacy_token_id": doer.i, "doer_text" : doer.text})) if self.verbose_level > 0 else None
        
        matches = db.search((where('doer').spacy_token_id == doer.i) & (where('action').spacy_token_id == action.i))
        
        logging.info(json.dumps({"event": "Match", "search" : "receiver" , "action_spacy_token_id": action.i, "action_text": action.text, "doer_spacy_token_id": doer.i, "doer_text" : doer.text, "matches": matches})) if self.verbose_level > 0 else None

        for match in matches:
            receiver = match['receiver']
            if receiver and 'spacy_token_id' in receiver:
                return receiver['spacy_token_id']

        return None

    def when_action(self, action, doer):
        logging.info(json.dumps({"event": "Searching", "search" : "time" , "action_spacy_token_id": action.i, "action_text": action.text, "doer_spacy_token_id": doer.i , "doer_text": doer.text})) if self.verbose_level > 0 else None
        
        matches = db.search((where('doer').spacy_token_id == doer.i) & (where('action').spacy_token_id == action.i))
        
        logging.info(json.dumps({"event": "Match", "search" : "time" , "action_spacy_token_id": action.i, "action_text": action.text, "doer_spacy_token_id": doer.i , "doer_text": doer.text, "matches": matches})) if self.verbose_level > 0 else None

        for match in matches:
            time = match['time']["action_time"] if 'time' in match and match['time'] else None
            return time

        return None


    def get_all_actions(self):
        matches = db.all()
        actions = []
        for match in matches:
            if 'action' in match and match['action']:
                actions.append(match['action'])
        return actions

        
    def print_ascii_graph(self, graph):
        """Print graph in ASCII format"""
        print("=== GRAPH STRUCTURE ===")
        print(f"Nodes: {list(graph.nodes())}")
        print(f"Edges: {list(graph.edges())}")
        print(f"Number of nodes: {graph.number_of_nodes()}")
        print(f"Number of edges: {graph.number_of_edges()}")
        
        print("\n=== ADJACENCY ===")
        for node, data in graph.nodes(data=True):
            successors = list(graph.successors(node))
            predecessors = list(graph.predecessors(node))
            print(f"{node}:")

            for key, value in data.items():

                if key in ["doer", "receiver", "temporal"]:
                    print(f"  {key}: {value.to_dict() if value else None}")
                else:
                    print(f"  {key}: {value}")
            
            print(f"  → {successors}")
            print(f"  ← {predecessors}")