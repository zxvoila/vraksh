## Mitti entity parser for actions, doers, and receivers
import os 
import spacy
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, StrictUndefined
from sympy import true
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
PREPOSITION_LIST_TIME = ["at" , "around", "on", "in", "during", "before", "after", "since", "until", "by"]
LIST_TIME_NOUN = ["yesterday", "today","morning" , "afternoon" , "evening", "night" , "midnight" , "noon"]

PREPOSITION_LIST_LOCATION = ["in", "at", "on", "under", "over", "near", "inside", "outside"]
PREPOSITION_LIST_ALL = PREPOSITION_LIST_TIME + PREPOSITION_LIST_LOCATION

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


    def prepare_amod_for_noun(self, noun):

        ## Check if the noun has any direct adjectival modifiers
        return [
            child
            for child in noun.children
            if child.dep_ == "amod" and child.head == noun
        ]

    def prepare_advmod_for_verb(self, verb):

        ## Check if the verb has any direct adverbial modifiers
        return [
            child
            for child in verb.children
            if child.dep_ == "advmod" and child.head == verb
        ]

    
    def prepare_temporal_for_verb(self, verb):

        ## Find all preposition tokens which are part of this main_verb_preposition subtree
        all_prep_tokens = self._find_all_prep_tokens(verb) + self._find_all_npadvmod_tokens(verb)

        ## Now traverse all prep tokens and check if their pobj is time or location 
        temporal_token_list = []
        non_temporal_token_list = []
        for prep_token in all_prep_tokens:

            if prep_token.dep_ == "npadvmod":
                temporal_token_list.append(prep_token)
                continue
            else:
                pobj = next((child for child in prep_token.children if child.dep_ == "pobj"), None)
                if pobj is None:
                    continue

                ## Check if pobj is related to object 
                # Here i am considering, it if not related to time then it must be place      
                if not pobj.ent_type_ in ("TIME", "DATE") and not pobj.text.lower() in LIST_TIME_NOUN:
                    non_temporal_token_list.append(prep_token)
                    continue
            
                temporal_token_list.append(prep_token)

        return self._prepare_exclusive_clause(temporal_token_list, non_temporal_token_list)
        
    
    def prepare_location_for_token(self, token):

        ## Find all preposition tokens which are part of this main_verb_preposition subtree
        all_prep_tokens = self._find_all_prep_tokens(token)
        
        ## Now traverse all prep tokens and check if their pobj is time or location 
        location_token_list = []
        non_location_token_list = []
        for prep_token in all_prep_tokens:

            ## I am excluding token like with, by because they usually do not manage location
            if prep_token.text.lower() in ["with", "by"]:
                non_location_token_list.append(prep_token)
                continue
        
            pobj = next((child for child in prep_token.children if child.dep_ == "pobj"), None)
            if pobj is None:
                continue
        
            ## Check if pobj is related to time     
            if pobj.ent_type_ in ("TIME", "DATE") or pobj.text.lower() in LIST_TIME_NOUN:
                non_location_token_list.append(prep_token)
                continue
        
            else:
                location_token_list.append(prep_token)

        return self._prepare_exclusive_clause(location_token_list, non_location_token_list)


    def prepare_manner_for_verb(self, token):
    
            ## Find all preposition tokens which are part of this main_verb_preposition subtree
            all_prep_tokens = self._find_all_prep_tokens(token)
            
            ## Now traverse all prep tokens and check if their pobj is time or location 
            location_token_list = []
            non_location_token_list = []
            for prep_token in all_prep_tokens:
    
                ## What are the prepositions that indicate manner?
                if prep_token.text.lower() in ["with", "by"]:
                    location_token_list.append(prep_token)
                    continue
            
                pobj = next((child for child in prep_token.children if child.dep_ == "pobj"), None)
                if pobj is None:
                    continue
            
                ## Check if pobj is related to time     
                if pobj.ent_type_ in ("TIME", "DATE") or pobj.text.lower() in LIST_TIME_NOUN:
                    non_location_token_list.append(prep_token)
                    continue
            
                else:
                    non_location_token_list.append(prep_token)
    
            return self._prepare_exclusive_clause(location_token_list, non_location_token_list)


    def _prepare_exclusive_clause(self, inclusive_token_list, excluding_token_list):            

        ## Now for each location token, create a string and remove substr which are generated from non location tokens
        location_str_list = []

        for location_token in inclusive_token_list:
            location_str = " ".join(token.text for token in location_token.subtree)
            for non_location_token in excluding_token_list:
                non_location_str = " ".join(token.text for token in non_location_token.subtree)
                location_str = location_str.replace(non_location_str, "").strip()
            if location_str:
                location_str_list.append(location_str)


        ## If one string in location_str_list is substring then do not join it
        location_str_list = [
            location_str
            for location_str in location_str_list
            if not any(
                location_str != other_str and location_str in other_str
                for other_str in location_str_list
            )
        ]

        if location_str_list:
            return " ".join(location_str_list)

        return None


    def _find_all_prep_tokens(self, token):

        prep_token_list = []

        direct_prep_list = []
        ## First find direct prep from this token 
        for child in token.children:
            if child.dep_ == "prep":
                direct_prep_list.append(child)

        ## Check if any child of this token is amod or advmod then also take them into the grandchild list
        for child in token.children:
            if child.dep_ in ("amod", "advmod"):
                for grandchild in child.children:
                    if grandchild.dep_ == "prep":
                        direct_prep_list.append(grandchild)


        ## Check if all tokens of this subtree are ADP then it is preposition token
        for token in direct_prep_list:
            for t in token.subtree:
                if t.pos_ == "ADP":
                    prep_token_list.append(t)


        return prep_token_list


    def _find_all_npadvmod_tokens(self, token):
    
        npadvmod_token_list = []

        for t in token.subtree:
            if t.dep_ == "npadvmod":
                npadvmod_token_list.append(t)
    
        return npadvmod_token_list


    def extract_entity_from_clauses(self, data):

        for clause in data:
            spacy_token = clause["spacy_token"]
            doer_data = self.prepare_doer_for_verb(spacy_token)

            for doer in doer_data:
                doer["location"] = self.prepare_location_for_token(doer["doer"])
                doer["adjective"] = self.prepare_amod_for_noun(doer["doer"])

            receiver_data = self.prepare_receiver_for_verb(spacy_token)
            for receiver in receiver_data:
                receiver["location"] = self.prepare_location_for_token(receiver["receiver"])
                receiver["adjective"] = self.prepare_amod_for_noun(receiver["receiver"])

            verb_location = self.prepare_location_for_token(spacy_token)
            temporal = self.prepare_temporal_for_verb(spacy_token)
            verb_advmod = self.prepare_advmod_for_verb(spacy_token)
            clause["verb_modifier"] = verb_advmod
            clause["verb_temporal"] = temporal
            clause["verb_location"] = verb_location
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