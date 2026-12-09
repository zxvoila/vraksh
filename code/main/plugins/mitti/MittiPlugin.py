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

from .VerbAdverb import VerbAdverb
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

        document = Document(doc_str)
        self.kb = document.to_dict()
        print(json.dumps(self.kb, default=str))