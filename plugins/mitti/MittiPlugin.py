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

from .WordRelationship import WordRelationship
from .DocumentParser import DocumentParser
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
        self.kb = {"knowledge_document" : [], "word_relationship": None}

    def parse(self, doc_str):
        return DocumentParser().parse(doc_str)
    
    def index(self, doc_str):
        parsed_document = DocumentParser().parse(doc_str)
        self.kb["knowledge_document"].append(parsed_document)
        self.kb["word_relationship"] = WordRelationship()
        self.kb["word_relationship"].index(parsed_document)

    def _find(self, find_doc_str):

        if not self.kb.get("knowledge_document"):
            raise ValueError("No document has been indexed yet.")
        
        doc = DocumentParser().parse(find_doc_str)
        finder = Finder(self.kb["knowledge_document"], doc)
        return finder.suggest()


    def index_and_find(self, knowledge_document, find_document):
        self.index(knowledge_document)
        return self._find(find_document)