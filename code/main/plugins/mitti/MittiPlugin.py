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


    def get_verbs_from_sentence(self,sentence):
        return [token for token in sentence if token.pos_ == "VERB" or token.pos_ == "AUX"]


    def extract_clause_from_verbs(self, verb):
        data = []

        ## Here handle the case when verb is linked with conjuction like "and" or "or" 


        data.append({
                        "clause_id" : verb.i,
                        "semantic_clause_type" : "",
                        "clause_str": " ".join(token.text for token in verb.subtree),
                        "verb": verb.text,
                        "spacy_token": verb,
                        "spacy_token_id" : verb.i,
                        "spacy_clause_type" :  "",
                        "parent_clause_id" : None
                    })
        
        return data

    def extract_advcl_clause_from_verbs(self, verb_list):

        data = []
        for verb in verb_list:
            
            advcl_child_list = [child for child in verb.children if child.dep_ == "advcl"]
            clause_rel_with_parent = None
            if advcl_child_list:
                ## Block for main clause 
                advcl_child = advcl_child_list[0]
                clause = " ".join(token.text for token in verb.subtree
                                  if token not in advcl_child.subtree)
            else:

                ## Block for sub-ordinate clause
                clause = " ".join(token.text for token in verb.subtree)

                ## If it is sub ordinate clause then find its SCONJ
                sconj_child = next((child for child in verb.children if child.dep_ == "mark" and child.pos_ == "SCONJ"), None)
                if sconj_child is not None:
                    clause_rel_with_parent = f"{sconj_child.text}"


            ## below type should be reason if clause contains because, trigger if clause contains "if" or "when"
            semantic_rel_with_parent = ""
            if clause_rel_with_parent:
                if clause_rel_with_parent.casefold() in ("because", "since"):
                    semantic_rel_with_parent = "reason"
                elif clause_rel_with_parent.casefold() in ("if", "when", "unless"):
                    semantic_rel_with_parent = "condition"

                elif clause_rel_with_parent.casefold() in ("although", "though", "even though"):
                    semantic_rel_with_parent = "concession"

                elif clause_rel_with_parent.casefold() == "while":
                    semantic_rel_with_parent = "contrast"

            data.append({
                "clause_id" : verb.i,
                "semantic_rel_with_parent" : semantic_rel_with_parent,
                "clause_str": clause,
                "clause_verb": verb.text,
                "spacy_token": verb,
                "spacy_token_id" : verb.i,
                "spacy_clause_type" :  "advcl",
                "spacy_rel_with_parent" : clause_rel_with_parent if clause_rel_with_parent else None,
                "parent_clause_id" : verb.head.i if verb.dep_ == "advcl" else None,
            })

        return data

    ## extract xcomp clause from verbs
    def extract_xcomp_clause_from_verbs(self, verb_list):

        data = []
        for verb in verb_list:

            xcomp_child_list = [child for child in verb.children if child.dep_ == "xcomp"]
            if xcomp_child_list:
                xcomp_child = xcomp_child_list[0]
                clause = " ".join(token.text for token in verb.subtree
                              if token not in xcomp_child.subtree)
            else:
                clause = " ".join(token.text for token in verb.subtree)
            


            data.append({
                "clause_id" : verb.i,
                "semantic_rel_with_parent" : "",
                "clause_str": clause,
                "clause_verb": verb.text,
                "spacy_token": verb,
                "spacy_token_id" : verb.i,
                "spacy_clause_type" :  "xcomp",
                "spacy_rel_with_parent" : "",
                "parent_clause_id" : verb.head.i if verb.dep_ == "xcomp" else None,
            })

        return data

    ## extract ccomp clause from verbs
    def extract_ccomp_clause_from_verbs(self, verb_list):

        data = []
        for verb in verb_list:

            ccomp_child_list = [child for child in verb.children if child.dep_ == "ccomp"]
            if ccomp_child_list:
                ccomp_child = ccomp_child_list[0]
                clause = " ".join(token.text for token in verb.subtree
                                  if token not in ccomp_child.subtree)
            else:
                clause = " ".join(token.text for token in verb.subtree)

            data.append({
                "clause_id" : verb.i,
                "semantic_rel_with_parent" : "",
                "clause_str": clause,
                "clause_verb": verb.text,
                "spacy_token": verb,
                "spacy_token_id" : verb.i,
                "spacy_clause_type" :  "ccomp",
                "spacy_rel_with_parent" : "",
                "parent_clause_id" : verb.head.i if verb.dep_ == "ccomp" else None,
            })

        return data

    def extract_entity_from_clauses(self, data):

        for item in data:
            spacy_token = item["spacy_token"]
            action_doer_parser = ActionDoerParser()
            action_doer_parser.set_verbosity(self.verbose_level - 1)
            doer_list = action_doer_parser.get_action_doer(spacy_token)

            doer_data = [doer.to_dict() for doer in doer_list] if doer_list else []

            action_receiver_parser = ActionReceiverParser()
            action_receiver_parser.set_verbosity(self.verbose_level - 1)
            receiver = action_receiver_parser.get_action_receiver(spacy_token)

            receiver_data = [receiver.to_dict() for receiver in receiver] if receiver else []

            action_temporal_parser = ActionTemporalParser()
            action_temporal_parser.set_verbosity(self.verbose_level - 1)
            temporal = action_temporal_parser.get_action_time(spacy_token)


            item["verb_doer"] = doer_data
            item["verb_receiver"] = receiver_data
            item["verb_temporal"] = temporal.to_dict() if temporal else None

        return data

        
    def index(self, spacy_doc):

        for i, sentence in enumerate(spacy_doc.sents):
            verb_list = self.get_verbs_from_sentence(sentence)

            ## Now check which is main verb out of the above and check whether it has any advcl children
            main_verb = next((verb for verb in verb_list if verb.dep_ == "ROOT"), None)

            ## Now check if main verb has any child with advcl or xcomp or ccomp child then call relevant method
            if main_verb is not None:

                which_sentence = None
                # If any child of main verb has advcl dep_ 
                for child in main_verb.children:
                    if child.dep_ == "advcl":
                        which_sentence = "advcl"

                    if child.dep_ == "xcomp":
                        which_sentence = "xcomp"

                    if child.dep_ == "ccomp":
                        which_sentence = "ccomp"


                if which_sentence == "advcl":
                    data_with_clauses = self.extract_advcl_clause_from_verbs(verb_list)
                    data_with_unit_entities = self.extract_entity_from_clauses(data_with_clauses)
                    self.kb.append(data_with_unit_entities)
                elif which_sentence == "xcomp":
                    data_with_clauses = self.extract_xcomp_clause_from_verbs(verb_list)
                    data_with_unit_entities = self.extract_entity_from_clauses(data_with_clauses)
                    self.kb.append(data_with_unit_entities)
                elif which_sentence == "ccomp":
                    data_with_clauses = self.extract_ccomp_clause_from_verbs(verb_list)
                    data_with_unit_entities = self.extract_entity_from_clauses(data_with_clauses)
                    self.kb.append(data_with_unit_entities)

                else:
                    data_with_clauses = self.extract_clause_from_verbs(main_verb)
                    data_with_unit_entities = self.extract_entity_from_clauses(data_with_clauses)
                    self.kb.append(data_with_unit_entities)

                        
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