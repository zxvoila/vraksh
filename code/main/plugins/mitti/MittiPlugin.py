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


        ## find if any other doer linked with this doer with cc AND OR BUT and append their doer, cc into doer_data
        if doer is not None:
            for child in doer.children:
                if child.dep_ == "conj":
                    cc = next(
                        (
                            cc
                            for cc in child.children
                            if cc.dep_ == "cc" and cc.text.lower() in ("and", "or", "but")
                        ),
                        None,
                    )
                    if cc is not None:
                        doer_data.append({
                            "doer": child,
                            "type": "conj",
                            "cc": cc,
                        })

        return doer_data

    

    def prepare_receiver_for_verb(self, verb):
        receiver = next((child for child in verb.children if child.dep_ in ("dobj", "obj", "dative", "iobj")), None)

        receiver_data = []
        if receiver is not None:
            receiver_data.append({
                "receiver": receiver,
                "type": "main",
                "cc": None,
            })

            for child in receiver.children:
                if child.dep_ == "conj":
                    cc = next(
                        (
                            cc
                            for cc in child.children
                            if cc.dep_ == "cc" and cc.text.lower() in ("and", "or", "but")
                        ),
                        None,
                    )
                    if cc is not None:
                        receiver_data.append({
                            "receiver": child,
                            "type": "conj",
                            "cc": cc,
                        })

        return receiver_data

    # def prepare_temporal_for_verb(self, verb):
    #     pass

    def extract_entity_from_clauses(self, data):

        for clause in data:
            spacy_token = clause["spacy_token"]
            doer_data = self.prepare_doer_for_verb(spacy_token)
            receiver_data = self.prepare_receiver_for_verb(spacy_token)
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