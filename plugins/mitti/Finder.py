
from platform import machine
import spacy
from transitions import Machine

from .FinderUtility import FinderUtility
from .Verb import Verb
from .Noun import Noun
from .Clause import Clause
from .Document import Document
from .Traverser import TraverserByVerb, TraverserByVerbDoer

states = ["start", "start_verb_doer", "add_verb_suggestions", "add_verb_receiver_suggestions", "add_verb_location", "add_verb_temporal"]
class Finder:

    def __init__(self, knowledge_document_list : list[Document], needle_document : Document):
        self.knowledge_document_list = knowledge_document_list
        self.needle_document = needle_document
        self.needle_clause : Clause = self.needle_document.get_sentence_list()[0].get_clause_list()[0]
        self.suggestion = Suggestion(self.knowledge_document_list, self.needle_clause)

        self.machine = Machine(model=self.suggestion, states=states, initial="verb_doer", auto_transitions=True)
        self.machine.add_transition(trigger="match", source="start", dest="start_verb_doer",  condition= self.suggestion.has_verb_doer())
        self.machine.add_transition(trigger="match", source="start_verb_doer", dest="add_verb_suggestions", unless = [self.suggestion.has_verb, self.suggestion.are_suggestions_available], after=self.suggestion.add_verb)
        self.machine.add_transition(trigger="match", source="start_verb_doer", dest="add_verb_receiver_suggestions", condition = self.suggestion.has_verb(), unless = [self.suggestion.has_verb_receiver, self.suggestion.are_suggestions_available], after=self.suggestion.add_verb_receiver)
        self.machine.add_transition(trigger="match", source="start_verb_doer", dest="add_verb_location", condition = [self.suggestion.has_verb], unless = [self.suggestion.has_verb_location, self.suggestion.are_suggestions_available], after=self.suggestion.add_verb_location)
        self.machine.add_transition(trigger="match", source="start_verb_doer", dest="add_verb_temporal", condition = [self.suggestion.has_verb], unless = [self.suggestion.has_verb_temporal, self.suggestion.are_suggestions_available], after=self.suggestion.add_verb_temporal)
    

        # self.machine.add_transition(trigger="match", source="add_verb", dest="add_receiver", prepare = self.suggestion.needle_clause.get_verb is None)
        # self.machine.add_transition(trigger="match", source="add_verb", dest="add_verb_location", prepare = self.suggestion.needle_clause.get_verb is None)
        # self.machine.add_transition(trigger="match", source="add_verb_location", dest="add_verb_temporal", prepare = self.suggestion.needle_clause.get_verb is None)


    def suggest(self):
        self.machine.match()

    # def suggest(self):

    #     needle_clause = self.needle_document.get_sentence_list()[0].get_clause_list()[0]

    #     final_suggestions = []

    #     if needle_clause.get_verb_doer():
    #         final_suggestions.extend(TraverserByVerbDoer.traverse_knowledge_base_by_noun(self.knowledge_document_list, needle_clause.get_verb_doer(), needle_clause))

    #     if needle_clause.get_verb():
    #         final_suggestions.extend(TraverserByVerb.traverse_knowledge_base_by_verb(self.knowledge_document_list, needle_clause.get_verb(), needle_clause))
        
    #     if needle_clause.clause_root == "noun":
    #         needle_noun_list = needle_clause.get_clause_noun_list()
    #         for needle_noun in needle_noun_list:
    #             final_suggestions.extend(TraverserByVerbDoer.traverse_knowledge_base_by_noun(self.knowledge_document_list, needle_noun, needle_clause))

    #     return final_suggestions


class Suggestion:

    def __init__(self, knowledge_base, needle_clause):
        self.knowledge_base = knowledge_base
        self.needle_clause = needle_clause
        self.suggestion_list = []

    def has_verb_doer(self):
        if self.needle_clause.get_verb_doer():
            return True
        return False

    def has_verb(self):
        if self.needle_clause.get_verb():
            return True
        return False

    def has_verb_receiver(self):
        if self.needle_clause.get_verb_receiver():
            return True
        return False

    def has_verb_location(self):
        if self.needle_clause.get_verb_location():
            return True
        return False

    def has_verb_temporal(self):
        if self.needle_clause.get_verb_temporal():
            return True
        return False

    def are_suggestions_available(self):
        return len(self.suggestion_list) > 0

    def add_verb(self):

        ## find all verbs for the doer of needle_clause 
        verb_doer = self.needle_clause.get_verb_doer()

        if verb_doer:
            verb_doer_kb_verb_list = FinderUtility.find_verb_list_by_noun(self.knowledge_base, verb_doer)
            for kb_verb in verb_doer_kb_verb_list:

                self.suggestion_list.append({
                        "doer": verb_doer.noun_text if verb_doer else None,
                        "verb": kb_verb.verb_text if kb_verb else None,
                                        
                    })


    def add_verb_receiver(self):
        ## find all receivers for the verb and doer of needle_clause
        verb_doer = self.needle_clause.get_verb_doer()
        verb = self.needle_clause.get_verb()

        if verb_doer and verb:
            verb_doer_verb_kb_receiver_list = FinderUtility.find_receiver_list_by_doer_and_verb(self.knowledge_base, verb_doer, verb)
            for kb_receiver in verb_doer_verb_kb_receiver_list:

                self.suggestion_list.append({
                        "doer": verb_doer.noun_text if verb_doer else None,
                        "verb": verb.verb_text if verb else None,
                        "receiver": kb_receiver.noun_text if kb_receiver else None
                    })
                
                    

    def add_verb_location(self):
        ## find all locations for the verb and doer of needle_clause
        verb_doer = self.needle_clause.get_verb_doer()
        verb = self.needle_clause.get_verb()

        if verb_doer and verb:
            verb_doer_verb_kb_location_list = FinderUtility.find_location_list_by_doer_and_verb(self.knowledge_base, verb_doer, verb)
            for kb_location in verb_doer_verb_kb_location_list:

                self.suggestion_list.append({
                        "doer": verb_doer.noun_text if verb_doer else None,
                        "verb": verb.verb_text if verb else None,
                        "location": kb_location.location_text if kb_location else None
                    })