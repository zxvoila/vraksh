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

from .Verb import Verb
from .Location import Location
from .Temporal import Temporal  
from .VerbDoer import VerbDoer
from .VerbReceiver import VerbReceiver
from .Location import Location
from .Temporal import Temporal

class Clause:

    def __init__(self, clause :dict):
        self.clause_id = clause["clause_id"]
        self.clause_root = clause["clause_root"]
        self.clause_text = clause["clause_text"]
        self.clause_root_text = clause["clause_root_text"]
        self.spacy_token_clause_root = clause["spacy_token_clause_root"]
        self.spacy_clause_type = clause["spacy_clause_type"]
        self.parent_clause_id = clause["parent_clause_id"]
        self.clause_location = clause["clause_location"]
        self.clause_time = clause["clause_time"]

    @staticmethod
    def scrap(sentence : spacy.tokens.Doc) -> list["Clause"]:
        data = []
        Clause._extract_clause_from_sentence(sentence, data)
        return data

    def get_verb(self) -> Verb:
        return Verb.scrap(self.spacy_token_clause_root)

    def is_main_clause(self):
        return self.parent_clause_id is None

    def to_dict(self):
        return {
            "clause_id": self.clause_id,
            "clause_root" : self.clause_root,
            "clause_text": self.clause_text,
            "clause_root_text" : self.clause_root_text,

            ## We do not have to pass spacy token in serialization 
            # "spacy_token_clause_root" : self.spacy_token_clause_root,
            "spacy_clause_type": self.spacy_clause_type,
            "parent_clause_id": self.parent_clause_id,
            "clause_location": self.clause_location.to_dict() if self.clause_location else None,
            "clause_time": self.clause_time.to_dict() if self.clause_time else None,
            "clause_main_verb": self.get_verb().to_dict() if self.clause_root is "verb" else None            
        }


    @staticmethod
    def _extract_clause_from_sentence(sentence, data: list["Clause"]) -> None:

        if Clause._find_root(sentence).pos_ in ("VERB", "AUX"):
            verb = Clause._get_root_verb(sentence)
            main_verb_clause = Clause.prepare_clause_for_verb(verb)
            main_verb_clause["parent_clause_id"] = None
            data.append(Clause(main_verb_clause))
            Clause._extract_clause_from_verb(verb, data)

        elif Clause._find_root(sentence).pos_ in ("NOUN", "PROPN"):
            noun_root_token = Clause._find_root(sentence)
            main_noun_clause = Clause.prepare_clause_for_noun(noun_root_token)
            main_noun_clause["parent_clause_id"] = None
            data.append(Clause(main_noun_clause))

        elif Clause._find_root(sentence).pos_ in ("ADJ"):
            adj_root_token = Clause._find_root(sentence)
            main_adj_clause = Clause.prepare_clause_for_adjective_or_adverb(adj_root_token)
            main_adj_clause["parent_clause_id"] = None
            data.append(Clause(main_adj_clause))

        elif Clause._find_root(sentence).pos_ in ("ADV"):
            adv_root_token = Clause._find_root(sentence)
            main_adv_clause = Clause.prepare_clause_for_adjective_or_adverb(adv_root_token)
            main_adv_clause["parent_clause_id"] = None
            data.append(Clause(main_adv_clause))
            

    @staticmethod
    def _find_root(sentence):
        return next((token for token in sentence if token.dep_ == "ROOT"), None)

    @staticmethod
    def _get_root_verb(sentence) -> spacy.tokens.Token:

        ## Get root verb from sentence 
        root_verb = next((token for token in sentence if token.dep_ == "ROOT" and token.pos_ in ("VERB", "AUX")), None)
        return root_verb
    

    @staticmethod
    def _get_fallback_verb(sentence):
        return next((token for token in sentence if token.pos_ in ("VERB", "AUX")), None)  # type: spacy.tokens.Token


    
    @staticmethod
    def _extract_clause_from_verb(verb, data: list["Clause"]) -> None:

        ## Now check if has any advcl children
        advcl_child_list = [child for child in verb.children if child.dep_ == "advcl"]
        if advcl_child_list:
            
            for advcl_verb in advcl_child_list:
                advcl_clause = Clause.prepare_clause_for_verb(advcl_verb)
                advcl_clause["parent_clause_id"] = verb.i
                advcl_clause["spacy_clause_type"] = "advcl"

                ## Find its mark from verb 
                advcl_clause["marker"] = next((child for child in advcl_verb.children if child.dep_ == "mark"), None)

                data.append(Clause(advcl_clause))
                Clause._extract_clause_from_verb(advcl_verb, data)


        ## Now check if has any xcomp children
        xcomp_child_list = [child for child in verb.children if child.dep_ == "xcomp"]
        if xcomp_child_list:
            for xcomp_verb in xcomp_child_list:
                xcomp_clause = Clause.prepare_clause_for_verb(xcomp_verb)
                xcomp_clause["parent_clause_id"] = verb.i
                xcomp_clause["spacy_clause_type"] = "xcomp"

                xcomp_clause["marker"] = next((child for child in xcomp_verb.children if child.dep_ == "mark"), None)

                data.append(Clause(xcomp_clause))
                Clause._extract_clause_from_verb(xcomp_verb, data)


        ## Now check if has any ccomp children
        ccomp_child_list = [child for child in verb.children if child.dep_ == "ccomp"]
        if ccomp_child_list:
            for ccomp_verb in ccomp_child_list:
                ccomp_clause = Clause.prepare_clause_for_verb(ccomp_verb)
                ccomp_clause["parent_clause_id"] = verb.i
                ccomp_clause["spacy_clause_type"] = "ccomp"

                ccomp_clause["marker"] = next((child for child in ccomp_verb.children if child.dep_ == "mark"), None)

                data.append(Clause(ccomp_clause))
                Clause._extract_clause_from_verb(ccomp_verb, data)


        ## Now check has any conj children
        conj_child_list = [child for child in verb.children if child.dep_ == "conj"]
        if conj_child_list:
            for conj_verb in conj_child_list:
                conj_clause = Clause.prepare_clause_for_verb(conj_verb)
                conj_clause["parent_clause_id"] = verb.i
                conj_clause["spacy_clause_type"] = "conj"
                conj_clause["cc"] = next((child for child in verb.children if child.dep_ == "cc"), None)
                ## With verb find its cc relationship 
                
                data.append(Clause(conj_clause))
                Clause._extract_clause_from_verb(conj_verb, data)

    @staticmethod
    def prepare_clause_for_verb(verb) -> dict:

        ## create a clause from this verb excluding advcl, xcomp, ccomp, and conj subtrees
        excluded_tokens = {
            token
            for child in verb.children
            if child.dep_ in ("advcl", "xcomp", "ccomp", "conj", "cc")
            for token in child.subtree
        }
        clause = " ".join(
            token.text for token in verb.subtree if token not in excluded_tokens
        )

        ## Now find if there is any time is present in the clause 
        clause_location = Location.scrap(verb)
        
        ## Now find time 
        clause_time = Temporal.scrap(verb)
        
        return {
            "clause_id": verb.i,
            "clause_root": "verb",
            "clause_text": clause,
            "clause_root_text": verb.text,
            "spacy_token_clause_root": verb,
            "spacy_clause_type": "",
            "parent_clause_id": None,
            "clause_location": clause_location,
            "clause_time": clause_time
        }


    @staticmethod
    def prepare_clause_for_noun(noun) -> dict:
    
        clause = " ".join(
            token.text for token in noun.subtree
        )

        ## Now find if there is any time is present in the clause 
        clause_location = Location.scrap(noun)

        ## Now find time 
        clause_time = Temporal.scrap(noun)
        
    
        return {
            "clause_id": noun.i,
            "clause_root": "noun",
            "clause_text": clause,
            "clause_root_text": noun.text,
            "spacy_token_clause_root": noun,
            "spacy_clause_type": "",
            "parent_clause_id": None,
            "clause_location": clause_location,
            "clause_time" : clause_time
        }
    

    
    