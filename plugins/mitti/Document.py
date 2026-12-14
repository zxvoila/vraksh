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

    def __init__(self, doc_str):
        self.spacy_token_doc = nlp(doc_str)
        self.doc_text = doc_str

    def get_sentence_list(self) -> list[Sentence]:

        sentence_list = Sentence.scrap(self.spacy_token_doc)
        return sentence_list

    def to_dict(self):
        return {
            "doc_text": self.doc_text,
            "sentence_list": [sentence.to_dict() for sentence in self.get_sentence_list()]
        }