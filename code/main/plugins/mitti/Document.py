## Mitti entity parser for actions, doers, and receivers
import os
from pydoc import doc
import string 
import spacy
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, StrictUndefined
from sympy import true
from spacy import displacy
import logging
import json 
import networkx as nx
import uuid

from .Sentence import Sentence

nlp = spacy.load("en_core_web_trf")

class Document:

    def get_sentences(self, doc_str : str):

        doc = nlp(doc_str)
        sentence_list = Sentence.scrap(doc)

        return [Sentence(sentence) for sentence in sentence_list]

    