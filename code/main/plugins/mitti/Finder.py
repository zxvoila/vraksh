
from platform import machine

from transitions import Machine

from .Document import Document


class Finder:

    def __init__(self, doc_str, kb):
        self.document = Document(doc_str)
        self.kb = kb    

    def dissect(self):

        ## find sentences in the document
        sentence_list = self.document.get_sentence_list()
        for sentence in sentence_list:
            clause_list = sentence.get_clause_list()
            for clause in clause_list:
                self.verb = clause.get_verb()
                # Further processing for doers, receivers, locations, temporals, adverbs can be added here
                self.doers = clause.get_doer_list()
                self.receivers = clause.get_receiver_list()
                self.locations = clause.get_location_list()
                self.temporals = clause.get_temporal_list()
                self.adverbs = clause.get_adverb_list()

    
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