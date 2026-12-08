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
from .Document import Document
from .Sentence import Sentence
from .Clause import Clause
from .Verb import Verb
from .VerbDoer import VerbDoer
from .VerbReceiver import VerbReceiver
from .VerbLocation import VerbLocation
from .VerbTemporal import VerbTemporal
from .NounAdjective import NounAdjective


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

        
    def index(self, doc_str):

        
        document = Document()
        sentence_list : list[Sentence] = document.get_sentences(doc_str)
        for sentence in sentence_list:
            sentence_data = []
            clause_list : list[Clause]= sentence.get_clause_list()
            for clause in clause_list:
                verb : Verb = clause.get_verb()
                verb_doer_list : list[VerbDoer] = verb.get_doer_list()
                for verb_doer in verb_doer_list:
                    verb_doer.adjective = verb_doer.get_adjective()

                verb_receiver_list : list[VerbReceiver] = verb.get_receiver_list()
                for verb_receiver in verb_receiver_list:
                    verb_receiver.adjective = verb_receiver.get_adjective()

                verb_location : VerbLocation = verb.get_location()
                verb_temporal : VerbTemporal = verb.get_temporal()
                # verb_adjective : NounAdjective = verb.get_adjective()

                sentence_data.append({
                    "clause_str": clause.get_clause_str(),
                    "parent_clause_id": clause.get_parent_clause_id(),
                    "spacy_clause_type": clause.get_semantic_clause_type(),
                    "clause_id": clause.get_clause_id(),
                    "verb": clause.get_verb_from_clause(),
                    "doer": [verb_doer.to_dict() for verb_doer in verb_doer_list],
                    "receiver": [verb_receiver.to_dict() for verb_receiver in verb_receiver_list],
                    "location": verb_location.to_dict(),
                    "temporal": verb_temporal.to_dict(),
                    # "adjective": verb_adjective,
                })

            self.kb.append(sentence_data)
                        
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