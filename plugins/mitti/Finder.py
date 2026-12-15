
from platform import machine
import spacy
from transitions import Machine

from .FinderUtility import FinderUtility
from .Verb import Verb
from .Noun import Noun
from .Clause import Clause
from .Document import Document
from .Traverser import TraverserByVerb, TraverserByVerbDoer


class Finder:

    def __init__(self, knowledge_document_list : list[Document], needle_document : Document):
        self.knowledge_document_list = knowledge_document_list
        self.needle_document = needle_document

    def suggest(self):

        needle_clause = self.needle_document.get_sentence_list()[0].get_clause_list()[0]

        final_suggestions = []

        if needle_clause.get_verb_doer():
            final_suggestions.extend(TraverserByVerbDoer.traverse_knowledge_base_by_noun(self.knowledge_document_list, needle_clause.get_verb_doer(), needle_clause))

        if needle_clause.get_verb():
            final_suggestions.extend(TraverserByVerb.traverse_knowledge_base_by_verb(self.knowledge_document_list, needle_clause.get_verb(), needle_clause))
        
        if needle_clause.clause_root == "noun":
            needle_noun_list = needle_clause.get_clause_noun_list()
            for needle_noun in needle_noun_list:
                final_suggestions.extend(TraverserByVerbDoer.traverse_knowledge_base_by_noun(self.knowledge_document_list, needle_noun, needle_clause))

        return final_suggestions


     


    

    # def traverser_by_receiver(self, receiver: VerbReceiver, elements_present):

    #     ## Find all verbs performed on this receiver
    #     receiver_verb_list = []
    #     for sentence in self.given_document.get_sentence_list():
    #         for clause in sentence.get_clause_list():
    #             clause_main_verb = clause.get_verb()
    #             for verb_receiver in clause_main_verb.get_receiver_list():
    #                 if verb_receiver.receiver_text == receiver.receiver_text:
    #                     receiver_verb_list.append(clause_main_verb)

    #     return receiver_verb_list

        
    def find_anchor(self):
        self.anchor_states = [ "start", "sub_match" , "verb_match", "receiver_match", "end"]

        machine = Machine(model=self, states=self.anchor_states, initial="start", auto_transitions=False)

        machine.add_transition(trigger="match", source="start", dest="sub_match", after="match_sub")
        machine.add_transition(trigger="match", source="sub_match", dest="verb_match", after="match_verb")
        machine.add_transition(trigger="match", source="verb_match", dest="receiver_match", after="match_receiver")
        machine.add_transition(trigger="match", source="*", dest="end")

        self.match() 

    def match_verb(self):
        print("Entered verb_match state")
        self.match()
    
    def match_end(self):
        print("Entered end state")
    
    def match_receiver(self):
        print("Entered receiver_match state")
        self.match()    
    
    def match_sub(self):
        print("Entered sub_match state")
        self.match()