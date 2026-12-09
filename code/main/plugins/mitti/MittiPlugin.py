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

        
    def index(self, doc_str):

        document = Document(doc_str)
        self.kb = document.to_dict()
        print(json.dumps(self.kb, default=str))