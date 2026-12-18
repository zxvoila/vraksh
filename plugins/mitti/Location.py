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

class Location:

    def __init__(self, location: str):
        self.location_text = location

    def __bool__(self):
        return bool(self.location_text)
    
    def to_dict(self):
        return {
            "text": self.location_text
        }

    @staticmethod
    def scrap(token) -> "Location":

        ## Find all preposition tokens which are part of this main_verb_preposition subtree
        all_prep_tokens = Location._find_all_prep_tokens(token)
        
        ## Now traverse all prep tokens and check if their pobj is time or location 
        location_token_list = []
        non_location_token_list = []
        for prep_token in all_prep_tokens:

            ## I am excluding token like with, by because they usually do not manage location
            if prep_token.text.lower() in ["with", "by"]:
                non_location_token_list.append(prep_token)
                continue
        
            pobj = next((child for child in prep_token.children if child.dep_ == "pobj"), None)
            if pobj is None:
                continue
            ## Check if pobj is related to time     
            if pobj.ent_type_ in ("TIME", "DATE") or pobj.text.lower() in LIST_TIME_NOUN:
                non_location_token_list.append(prep_token)
                continue
        
            else:
                location_token_list.append(prep_token)

        return Location(Location._prepare_exclusive_clause(location_token_list, non_location_token_list))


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