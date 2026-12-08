## Mitti entity parser for actions, doers, and receivers
import os
from pydoc import doc 
import spacy
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, StrictUndefined
from sympy import true
from spacy import displacy
import logging
import json 
import networkx as nx
import uuid

from .Clause import Clause

class Sentence:

    def __init__(self, sentence : spacy.tokens.Span):
        self.sentence = sentence


    @staticmethod
    def scrap(doc):
        return [Sentence(sentence) for sentence in doc.sents]   

    
    def get_clause_list(self):
        clause_list = Clause.scrap(self.sentence)
        return [ Clause(clause) for clause in clause_list]
