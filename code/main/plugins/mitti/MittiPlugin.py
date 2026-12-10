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
        self.G = nx.DiGraph()

    def index(self, doc_str):

        document =  Indexer().index(doc_str)

        for sentence in document.get_sentence_list():
            for clause in sentence.get_clause_list():
                verb = clause.get_verb()
                verb_name = verb.verb.lemma_
                doers = verb.get_doer_list()
                receivers = verb.get_receiver_list()

                ## If verb is not auxillary like is, are, am  then do below processing
                if verb_name in ["is", "are", "am"]:
                    continue

                ## Get list of doers and receivers and collect them in a list
                for doer in doers:
                    doer_name = doer.doers["doer"].text
                    # adjective = doer.doers["doer"]["adjective"]

                    ## Add doer if it does not exists
                    if doer_name not in self.G.nodes:
                        self.G.add_node(doer_name, type="doer", verb = [verb_name], adjective = [])

                    else:
                        ## add verb to the existing node if it does not exists
                        if verb_name not in self.G.nodes[doer_name]["verb"]:
                            self.G.nodes[doer_name]["verb"].append(verb_name)

                    ## Now find all nodes in a graph G where verb is applied but there is not relationship between them
                    ## do not create the self relationship with this node itself
                    for node in self.G.nodes:
                        if "verb" in self.G.nodes[node] and verb_name in self.G.nodes[node]["verb"]:
                            if node != doer_name and not self.G.has_edge(doer_name, node):
                                self.G.add_edge(doer_name, node, verb = verb_name)


                for receiver in receivers:
                    receiver_name = receiver.receiver["receiver"].text
                    # adjective = receiver.receiver["receiver"]["adjective"]

                    ## Add receiver if it does not exists
                    if receiver_name not in self.G.nodes:
                        self.G.add_node(receiver_name, type="receiver", verb = [verb_name], adjective = [])
                    else:
                        ## add verb to the existing node if it does not exists
                        if verb_name not in self.G.nodes[receiver_name]["verb"]:
                            self.G.nodes[receiver_name]["verb"].append(verb_name)

                    ## Now find all nodes in a graph G where verb is applied but there is not relationship between them
                    ## do not create the self relationship with this node itself
                    for node in self.G.nodes:
                        if "verb" in self.G.nodes[node] and verb_name in self.G.nodes[node]["verb"]:
                            if node != receiver_name and not self.G.has_edge(node, receiver_name):
                                self.G.add_edge(node, receiver_name, verb = verb_name)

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

    




