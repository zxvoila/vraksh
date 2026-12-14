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

from .KnowledgeGraph import KnowledgeGraph
from .Parser import Parser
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
        pass

    def parse(self, doc_str):
        return Parser().parse(doc_str)
    
    def index(self, doc_str):

        self.document =  Parser().parse(doc_str)
        kb = KnowledgeGraph()
        kb.index(self.document)
        kb.print()


    def find(self, doc_str):
        doc = Parser().parse(doc_str)
        finder = Finder(self.document, doc)
        return finder.dissect_clause()

    def index_and_find(self, index_document, find_document):
        self.index(index_document)
        return self.find(find_document)