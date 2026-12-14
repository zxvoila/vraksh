## Mitti entity parser for actions, doers, and receivers
import os
from pydoc import doc 
import spacy
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, StrictUndefined
import spacy.tokens
from sympy import true
from spacy import displacy
import logging
import json 
import networkx as nx
import uuid

from .Clause import Clause

class Sentence:

    def __init__(self, sentence :spacy.tokens.Span):
        self.spacy_token_sentence = sentence
        self.sentence_text = sentence.text


    @staticmethod
    def scrap(doc : spacy.tokens.Doc):

        ## if sentence in doc.sentences is empty then return an empty list
        return [Sentence(sentence) for sentence in doc.sents if sentence.text.strip() != ""]   

    
    def get_clause_list(self) -> list[Clause]:
        return Clause.scrap(self.spacy_token_sentence)

    def to_dict(self):
        return {
            "sentence_text": self.sentence_text,
            "clause_list": [clause.to_dict() for clause in self.get_clause_list()]
        }
