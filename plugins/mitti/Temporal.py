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

## Add list of all prepositions
PREPOSITION_LIST_TIME = ["at" , "around", "on", "in", "during", "before", "after", "since", "until", "by"]
LIST_TIME_NOUN = ["yesterday", "today","morning" , "afternoon" , "evening", "night" , "midnight" , "noon"]

PREPOSITION_LIST_LOCATION = ["in", "at", "on", "under", "over", "near", "inside", "outside"]
PREPOSITION_LIST_ALL = PREPOSITION_LIST_TIME + PREPOSITION_LIST_LOCATION

class Temporal:


    def __init__(self, temporal: str):
        self.temporal_text = temporal

    def __bool__(self):
        return bool(self.temporal_text)
    
    def to_dict(self):
        return {
            "text": self.temporal_text
        }
    
    @staticmethod
    def scrap(verb):

        ## Find all preposition tokens which are part of this main_verb_preposition subtree
        all_prep_tokens = Temporal._find_all_prep_tokens(verb) + Temporal._find_all_npadvmod_tokens(verb)

        ## Now traverse all prep tokens and check if their pobj is time or location 
        temporal_token_list = []
        non_temporal_token_list = []
        for prep_token in all_prep_tokens:

            if prep_token.dep_ == "npadvmod":
                temporal_token_list.append(prep_token)
                continue
            else:
                pobj = next((child for child in prep_token.children if child.dep_ == "pobj"), None)
                if pobj is None:
                    continue

                ## Check if pobj is related to object 
                # Here i am considering, it if not related to time then it must be place      
                if not pobj.ent_type_ in ("TIME", "DATE") and not pobj.text.lower() in LIST_TIME_NOUN:
                    non_temporal_token_list.append(prep_token)
                    continue
            
                temporal_token_list.append(prep_token)

        return Temporal(Temporal._prepare_exclusive_clause(temporal_token_list, non_temporal_token_list))
    

    @staticmethod
    def _prepare_exclusive_clause(inclusive_token_list, excluding_token_list):            

        ## Now for each location token, create a string and remove substr which are generated from non location tokens
        location_str_list = []

        for location_token in inclusive_token_list:
            location_str = " ".join(token.text for token in location_token.subtree)
            for non_location_token in excluding_token_list:
                non_location_str = " ".join(token.text for token in non_location_token.subtree)
                location_str = location_str.replace(non_location_str, "").strip()
            if location_str:
                location_str_list.append(location_str)


        ## If one string in location_str_list is substring then do not join it
        location_str_list = [
            location_str
            for location_str in location_str_list
            if not any(
                location_str != other_str and location_str in other_str
                for other_str in location_str_list
            )
        ]

        if location_str_list:
            return " ".join(location_str_list)

        return None
    
    @staticmethod
    def _find_all_npadvmod_tokens(token):
    
        npadvmod_token_list = []

        for t in token.subtree:
            if t.dep_ == "npadvmod":
                npadvmod_token_list.append(t)
    
        return npadvmod_token_list


    @staticmethod
    def _find_all_prep_tokens(token):

        prep_token_list = []

        direct_prep_list = []
        ## First find direct prep from this token 
        for child in token.children:
            if child.dep_ == "prep":
                direct_prep_list.append(child)

        ## Check if any child of this token is amod or advmod then also take them into the grandchild list
        for child in token.children:
            if child.dep_ in ("amod", "advmod"):
                for grandchild in child.children:
                    if grandchild.dep_ == "prep":
                        direct_prep_list.append(grandchild)


        ## Check if all tokens of this subtree are ADP then it is preposition token
        for token in direct_prep_list:
            for t in token.subtree:
                if t.pos_ == "ADP":
                    prep_token_list.append(t)


        return prep_token_list