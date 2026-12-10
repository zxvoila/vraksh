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
        self.G = nx.MultiDiGraph()

    def index(self, doc_str):

        document =  Indexer().index(doc_str)
        return document

        for sentence in document.get_sentence_list():
            for clause in sentence.get_clause_list():
                verb = clause.get_verb()
                verb_name = verb.verb.lemma_
                doers = verb.get_doer_list()
                receivers = verb.get_receiver_list()

                ## If verb is not auxillary like is, are, am  then do below processing
                if verb_name in ["is", "are", "am"]:
                    continue

            
        ## now print the whole graph in a visual format of pyvis
        from pyvis.network import Network
        net = Network(
            notebook=False,
            cdn_resources="remote",  # Eliminates the Jupyter/local CDN warning
            directed=True
        )
        
        net.from_nx(self.G)
        net.write_html("graph.html")


        # self.kb = Indexer().index(doc_str)

    def finder(self, doc_str):
        finder = Finder(doc_str, "")
        return finder.find_anchor()

    




