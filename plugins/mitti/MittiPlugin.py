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
import matplotlib.pyplot as plt

from .lib.KnowledgeGraph import KnowledgeGraph
from .Indexer import Indexer
from .Finder import Finder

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

    def __init__(self):
        self.G = nx.MultiGraph()

    def index(self, doc_str):

        document =  Indexer().index(doc_str)
        kb = KnowledgeGraph()
        kb.add_document(document)
        kb.print()

        