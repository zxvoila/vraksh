
from platform import machine
from pydantic import InstanceOf
import spacy
from transitions import Machine

from .FinderUtility import FinderUtility
from .Verb import Verb
from .Noun import Noun
from .Clause import Clause
from .Document import Document
from .Location import Location
from .Temporal import Temporal
from .Traverser import TraverserByVerb, TraverserByVerbDoer

## Add all states before initializing the machine
states = []
class Finder:

    def __init__(self, knowledge_document_list : list[Document], needle_document : Document):
        self.knowledge_document_list = knowledge_document_list
        self.needle_document = needle_document
        self.needle_clause : Clause = self.needle_document.get_sentence_list()[0].get_clause_list()[0]
        self.suggestion = Suggestion(self.knowledge_document_list, self.needle_clause)

        states.extend([
            "start", 
            "process_anchor_noun", 
            "process_anchor_verb", 
            "process_anchor_location", 
            "process_anchor_temporal", 
            "extract_anchor_noun_verb", 
            "anchor_noun_verb_already_exists", 
            "anchor_noun_verb_not_exists", 
            "anchor_noun_add_verb_suggestion",
            "extract_anchor_verb_doer",
            "anchor_verb_doer_already_exists",
            "anchor_verb_doer_not_exists",
            "anchor_verb_add_doer_suggestion",
            "extract_anchor_noun_verb_receiver",
            "extract_anchor_noun_verb_receiver_already_exists",
            "extract_anchor_noun_verb_receiver_not_exists",
            "anchor_noun_verb_add_receiver_suggestion",
            "end"
        ])
        self.machine = Machine(model=self.suggestion, states=states, initial="start", auto_transitions=False)
        self.machine.add_transition(trigger="ready", source="start", dest="start",  prepare=self.suggestion.prepare_anchor_points)
        self.machine.add_transition(trigger="match", source="start", dest="process_anchor_noun",  conditions= lambda: self.suggestion.get_anchor_type() == "noun")
        self.machine.add_transition(trigger="match", source="start", dest="process_anchor_verb",  conditions= lambda: self.suggestion.get_anchor_type() == "verb")
        self.machine.add_transition(trigger="match", source="start", dest="process_anchor_location",  conditions= lambda: self.suggestion.get_anchor_type() == "location")
        self.machine.add_transition(trigger="match", source="start", dest="process_anchor_temporal",  conditions= lambda: self.suggestion.get_anchor_type() == "temporal")




        # When anchor is a noun, extract the noun-verb pair and handle the transitions accordingly
        self.machine.add_transition(trigger="match", source="process_anchor_noun", dest="extract_anchor_noun_verb", prepare = self.suggestion.extract_anchor_noun_verb)
        self.machine.add_transition(trigger="match", source="extract_anchor_noun_verb", dest="anchor_noun_verb_already_exists", conditions = self.suggestion.anchor_noun_verb_exists)

        ### Branching receiver does not exists however noun and verb both exists
        self.machine.add_transition(trigger="match", source="anchor_noun_verb_already_exists", dest="extract_anchor_noun_verb_receiver", prepare = self.suggestion.extract_anchor_noun_verb_receiver)
        self.machine.add_transition(trigger="match", source="extract_anchor_noun_verb_receiver", dest="extract_anchor_noun_verb_receiver_already_exists", conditions = self.suggestion.anchor_noun_verb_receiver_exists)
        self.machine.add_transition(trigger="match", source="extract_anchor_noun_verb_receiver", dest="extract_anchor_noun_verb_receiver_not_exists", unless = self.suggestion.anchor_noun_verb_receiver_exists)
        self.machine.add_transition(trigger="match", source="extract_anchor_noun_verb_receiver_not_exists", dest="anchor_noun_verb_add_receiver_suggestion", after = self.suggestion.add_verb_receiver)
        self.machine.add_transition(trigger="match", source="anchor_noun_verb_add_receiver_suggestion", dest="start", prepare = self.suggestion.prepare_next_anchor_point, conditions = self.suggestion.anchor_point_exists)
        self.machine.add_transition(trigger="match", source="anchor_noun_verb_add_receiver_suggestion", dest="end")


        ## Branching when verb does not exists for noun anchor
        self.machine.add_transition(trigger="match", source="extract_anchor_noun_verb", dest="anchor_noun_verb_not_exists", unless = self.suggestion.anchor_noun_verb_exists)
        self.machine.add_transition(trigger="match", source="anchor_noun_verb_not_exists", dest="anchor_noun_add_verb_suggestion", after = self.suggestion.add_verb)
        self.machine.add_transition(trigger="match", source="anchor_noun_add_verb_suggestion", dest="start", prepare = self.suggestion.prepare_next_anchor_point, conditions = self.suggestion.anchor_point_exists)
        self.machine.add_transition(trigger="match", source="anchor_noun_add_verb_suggestion", dest="end")






        ## When anchor is a verb, extract the verb doer and handle the transitions accordingly
        self.machine.add_transition(trigger="match", source="process_anchor_verb", dest="extract_anchor_verb_doer", prepare = self.suggestion.extract_anchor_verb_doer)
        self.machine.add_transition(trigger="match", source="extract_anchor_verb_doer", dest="anchor_verb_doer_already_exists", conditions = self.suggestion.anchor_verb_doer_exists)

        self.machine.add_transition(trigger="match", source="anchor_verb_doer_already_exists", dest="extract_anchor_noun_verb_receiver", prepare = self.suggestion.extract_anchor_noun_verb_receiver)
        self.machine.add_transition(trigger="match", source="extract_anchor_noun_verb_receiver", dest="extract_anchor_noun_verb_receiver_already_exists", conditions = self.suggestion.anchor_noun_verb_receiver_exists)
        self.machine.add_transition(trigger="match", source="extract_anchor_noun_verb_receiver", dest="extract_anchor_noun_verb_receiver_not_exists", unless = self.suggestion.anchor_noun_verb_receiver_exists)
        self.machine.add_transition(trigger="match", source="extract_anchor_noun_verb_receiver_not_exists", dest="anchor_noun_verb_add_receiver_suggestion", after = self.suggestion.add_verb_receiver)
        self.machine.add_transition(trigger="match", source="anchor_noun_verb_add_receiver_suggestion", dest="start", prepare = self.suggestion.prepare_next_anchor_point, conditions = self.suggestion.anchor_point_exists)
        self.machine.add_transition(trigger="match", source="anchor_noun_verb_add_receiver_suggestion", dest="end")

        

        self.machine.add_transition(trigger="match", source="extract_anchor_verb_doer", dest="anchor_verb_doer_not_exists", unless = self.suggestion.anchor_verb_doer_exists)
        self.machine.add_transition(trigger="match", source="anchor_verb_doer_not_exists", dest="anchor_verb_add_doer_suggestion", after = self.suggestion.add_verb_doer)
        self.machine.add_transition(trigger="match", source="anchor_verb_add_doer_suggestion", dest="start", prepare = self.suggestion.prepare_next_anchor_point, conditions = self.suggestion.anchor_point_exists)
        self.machine.add_transition(trigger="match", source="anchor_verb_add_doer_suggestion", dest="end")

        # self.machine.add_transition(trigger="match", source="anchor_doer", dest="end", conditions = [self.suggestion.has_verb])
        # self.machine.add_transition(trigger="match", source="add_verb_suggestions", dest="end", conditions = self.suggestion.are_suggestions_available)
        # self.machine.add_transition(trigger="match", source="start_verb_doer", dest="add_verb_receiver_suggestions", condition = self.suggestion.has_verb, unless = [self.suggestion.has_verb_receiver, self.suggestion.are_suggestions_available], after=self.suggestion.add_verb_receiver)
        # self.machine.add_transition(trigger="match", source="start_verb_doer", dest="add_clause_location", condition = self.suggestion.has_verb, unless = [self.suggestion.are_suggestions_available], after=self.suggestion.add_verb_location)
        # self.machine.add_transition(trigger="match", source="start_verb_doer", dest="add_clause_temporal", condition = self.suggestion.has_verb, unless = [self.suggestion.are_suggestions_available], after=self.suggestion.add_verb_temporal)
    

        # self.machine.add_transition(trigger="match", source="add_verb", dest="add_receiver", prepare = self.suggestion.needle_clause.get_verb is None)
        # self.machine.add_transition(trigger="match", source="add_verb", dest="add_verb_location", prepare = self.suggestion.needle_clause.get_verb is None)
        # self.machine.add_transition(trigger="match", source="add_verb_location", dest="add_verb_temporal", prepare = self.suggestion.needle_clause.get_verb is None)


    def suggest(self):
        
        self.suggestion.ready()
        while(self.suggestion.state != "end"):  
            print(self.suggestion.state)  
            self.suggestion.match()

        return self.suggestion.suggestion_list

class Suggestion:

    def __init__(self, knowledge_base, needle_clause : Clause):
        self.knowledge_base = knowledge_base
        self.needle_clause = needle_clause
        self.suggestion_list = []
        self.anchor_point_list = []

        self.anchor_noun_transist_data = {}

    def prepare_anchor_points(self):

        if self.needle_clause.clause_root == "verb":
            ## if clause if verb type then anchor points will be the doer of the verb
            if self.needle_clause.get_root_verb_doer():
                self.anchor_point_list.append(self.needle_clause.get_root_verb_doer())
            ## if clause has a verb receiver, add it as an anchor point
            if self.needle_clause.get_root_verb_receiver():
                self.anchor_point_list.append(self.needle_clause.get_root_verb_receiver())
            ## if clause has verb then add it to its anchor point
            if self.needle_clause.get_root_verb():
                self.anchor_point_list.append(self.needle_clause.get_root_verb())
            ## if clause has verb location then add it to its anchor point
            if self.needle_clause.clause_location.text != None:
                self.anchor_point_list.append(self.needle_clause.clause_location)
            ## if clause has verb temporal then add it to its anchor point
            if self.needle_clause.clause_temporal.text != None:
                self.anchor_point_list.append(self.needle_clause.clause_temporal)

        elif self.needle_clause.clause_root == "noun":
            if self.needle_clause.get_root_noun():
                self.anchor_point_list.append(self.needle_clause.get_root_noun())
    
        return self.anchor_point_list

    
    def get_anchor_type(self):

        anchor_point = self.anchor_point_list[0] if self.anchor_point_list else None

        if isinstance(anchor_point, Noun):
            return "noun"
        if isinstance(anchor_point, Verb):
            return "verb"
        if isinstance(anchor_point, Location):
            return "location"   
        if isinstance(anchor_point, Temporal):
            return "temporal"
        

        ## Check if anchor point is 

    def has_verb(self):
        if self.needle_clause.get_root_verb():
            return True
        return False

    def has_verb_receiver(self):
        if self.needle_clause.get_root_verb_receiver():
            return True
        return False

    def has_verb_location(self):
        if self.needle_clause.clause_location.text != None:
            return True
        return False

    def has_verb_temporal(self):
        if self.needle_clause.clause_temporal.text != None:
            return True
        return False

    def are_suggestions_available(self):
        return len(self.suggestion_list) > 0

    def prepare_next_anchor_point(self):
        if self.anchor_point_list:
            self.anchor_point_list.pop(0)

    def extract_anchor_noun_verb(self):
        anchor_point = self.anchor_point_list[0] if self.anchor_point_list else None
        verb_doer_kb_verb_list = FinderUtility.find_verb_list_by_noun(self.knowledge_base, anchor_point)
        self.anchor_noun_transist_data["kb_verb_list"] = verb_doer_kb_verb_list

    def extract_anchor_noun_verb_receiver(self):
        anchor_point = self.needle_clause.get_root_verb()
        clause_verb = self.needle_clause.get_root_verb()
        kb_receiver_list = FinderUtility.find_receiver_list_by_doer_and_verb(self.knowledge_base, anchor_point, clause_verb)
        self.anchor_noun_transist_data["kb_verb_receiver_list"] = kb_receiver_list

    def extract_anchor_verb_doer(self):
            anchor_point = self.anchor_point_list[0] if self.anchor_point_list else None
            verb_doer_kb_verb_list = FinderUtility.find_doer_list_by_verb(self.knowledge_base, anchor_point)
            self.anchor_noun_transist_data["kb_doer_list"] = verb_doer_kb_verb_list


    def anchor_noun_verb_exists(self):

        ## Get doer verb associated with this anchor noun 
        clause_verb = self.needle_clause.get_root_verb()
        if clause_verb is None:
            return False
        
        for verb in self.anchor_noun_transist_data["kb_verb_list"]:
            if verb.verb_text == clause_verb.verb_text:
                return True
            
        return False


    def anchor_noun_verb_receiver_exists(self):

        clause_verb_receiver = self.needle_clause.get_root_verb_receiver()
        if clause_verb_receiver is None:
            return False
        for verb_receiver in self.anchor_noun_transist_data["kb_verb_receiver_list"]:
            if verb_receiver.noun_text == clause_verb_receiver.noun_text:
                return True
            
        return False
    

    def anchor_verb_doer_exists(self):
    
            ## Get doer verb associated with this anchor noun 
            clause_verb_doer = self.needle_clause.get_root_verb_doer()
            if clause_verb_doer is None:
                return False
            
            for verb_doer in self.anchor_noun_transist_data["kb_doer_list"]:
                if verb_doer.noun_text == clause_verb_doer.noun_text:
                    return True
                
            return False
    

    def anchor_point_exists(self):
        return len(self.anchor_point_list) > 0 
        
    def add_verb(self):

        ## find all verbs for the doer of needle_clause 
        doer = self.anchor_point_list[0]
        for kb_verb in self.anchor_noun_transist_data["kb_verb_list"]:

            self.suggestion_list.append({
                    "doer": doer.noun_text if doer else None,
                    "verb": kb_verb.verb_text if kb_verb else None,
                                        
                })

    def add_verb_doer(self):
    
            ## find all verbs for the doer of needle_clause 
            clause_verb = self.anchor_point_list[0]
            for kb_verb_doer in self.anchor_noun_transist_data["kb_doer_list"]:
    
                self.suggestion_list.append({
                        "doer": kb_verb_doer.noun_text if kb_verb_doer else None,
                        "verb": clause_verb.verb_text if clause_verb else None,
                                            
                    })

                

    def add_verb_receiver(self):

        clause_verb_doer = self.needle_clause.get_root_verb_doer()
        clause_verb = self.needle_clause.get_root_verb()
        for kb_receiver in self.anchor_noun_transist_data["kb_verb_receiver_list"]:

            self.suggestion_list.append({
                    "doer": clause_verb_doer.noun_text if clause_verb_doer else None,
                    "verb": clause_verb.verb_text if clause_verb else None,
                    "receiver": kb_receiver.noun_text if kb_receiver else None
                })
                    

    def add_verb_location(self):
        ## find all locations for the verb and doer of needle_clause
        verb_doer = self.needle_clause.get_root_verb_doer()
        verb = self.needle_clause.get_root_verb()

        if verb_doer and verb:
            verb_doer_verb_kb_location_list = FinderUtility.find_location_list_by_verb_doer_and_verb(self.knowledge_base, verb_doer, verb)
            for kb_location in verb_doer_verb_kb_location_list:

                self.suggestion_list.append({
                        "doer": verb_doer.noun_text if verb_doer else None,
                        "verb": verb.verb_text if verb else None,
                        "location": kb_location.location_text if kb_location else None
                    })

    def add_verb_temporal(self):
        ## find all temporals for the verb and doer of needle_clause
        verb_doer = self.needle_clause.get_root_verb_doer()
        verb = self.needle_clause.get_root_verb()

        if verb_doer and verb:
            verb_doer_verb_kb_temporal_list = FinderUtility.find_temporal_list_by_doer_and_verb(self.knowledge_base, verb_doer, verb)
            for kb_temporal in verb_doer_verb_kb_temporal_list:

                self.suggestion_list.append({
                        "doer": verb_doer.noun_text if verb_doer else None,
                        "verb": verb.verb_text if verb else None,
                        "temporal": kb_temporal.temporal_text if kb_temporal else None
                    })
        