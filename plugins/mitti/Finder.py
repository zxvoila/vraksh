
from platform import machine

import spacy
from transitions import Machine

from .VerbReceiver import VerbReceiver

from .Verb import Verb, VerbDoer, VerbLocation, VerbTemporal

from .Clause import Clause

from .Document import Document


class Finder:

    def __init__(self, doc_str : Document, to_fullfill_str : Document):
        self.given_document = doc_str
        self.expected_document = to_fullfill_str

    def dissect_clause(self):

        return_clause = {}
        clause = self.expected_document.get_sentence_list()[0].get_clause_list()[0]

        
        verb = clause.get_verb()
        # Further processing for doers, receivers, locations, temporals, adverbs can be added here
        doers = verb.get_doer_list()
        receivers = verb.get_receiver_list()
        locations = verb.get_location()
        temporals = verb.get_temporal()
        adverbs = verb.get_adverb_list()


        ## Find which elements are present in the clause
        elements_present = {
            "verb": verb,
            "doers": doers,
            "receivers": receivers,
            "locations": locations,
            "temporals": temporals,
            "adverbs": adverbs
        }

        final_suggestions = []

        if (elements_present["doers"]):
            for doer in elements_present["doers"]:
                final_suggestions.extend(self.traverse_by_doer(doer, elements_present))
        if (elements_present["verb"]):
            final_suggestions.extend(self.traverse_by_verb(elements_present["verb"], elements_present))
        if (elements_present["receivers"]):
            for receiver in elements_present["receivers"]:
                final_suggestions.extend(self.traverse_by_receiver(receiver, elements_present))

        return final_suggestions



    def traverse_by_doer(self, doer: VerbDoer, elements_present):

        ## Find all the verbs of this doer
        doer_verb_list = self._find_verb_list_by_doer(doer)
        
        ## Find verb from elements_present in the doer's verb list
        if elements_present["verb"]:

            ## Check if the verb from elements_present is in the doer's verb list
            for verb in doer_verb_list:
                if verb.verb_text == elements_present["verb"].verb_text:
                    receiver_list = self._find_receiver_by_doer_and_verb(doer, verb)
                    
                    ## Now create a list of dictionary which contains doer, verb and receiver 
                    doer_verb_receiver_list = []
                    for receiver in receiver_list:
                        doer_verb_receiver_list.append({
                            "doer": doer.doer_text,
                            "verb": verb.verb_text,
                            "receiver": receiver.receiver_text
                    })
                    
                    return doer_verb_receiver_list



        for verb in doer_verb_list:
                
            ## find list of receivers for this verb and doer 
            receiver_list = self._find_receiver_by_doer_and_verb(doer, verb)

            ## Now create a list of dictionary which contains doer, verb and receiver 
            doer_verb_receiver_list = []
            for receiver in receiver_list:
                doer_verb_receiver_list.append({
                    "doer": doer.doer_text,
                    "verb": verb.verb_text,
                    "receiver": receiver.receiver_text
                })

            if doer_verb_receiver_list:
                return doer_verb_receiver_list
            
        return []
            

    def traverse_by_verb(self, verb: Verb, elements_present):

        ## Find all the doers of this verb
        verb_doer_list = self._find_doer_list_by_verb(verb)

        ## Find doer from elements_present in the verb's doer list
        if elements_present["doers"]:
            for doer in verb_doer_list:
                if doer.doer_text in [ doer.doer_text for doer in elements_present["doers"]]:
                    receiver_list = self._find_receiver_by_doer_and_verb(doer, verb)
                    
                    ## Now create a list of dictionary which contains doer, verb and receiver 
                    verb_doer_receiver_list = []
                    for receiver in receiver_list:
                        verb_doer_receiver_list.append({
                            "doer": doer.doer_text,
                            "verb": verb.verb_text,
                            "receiver": receiver.receiver_text
                        })
                    
                    return verb_doer_receiver_list

        ## If no specific doer is present in elements_present, create list for all doers
        verb_doer_receiver_list = []
        for doer in verb_doer_list:
            receiver_list = self._find_receiver_by_doer_and_verb(doer, verb)
            for receiver in receiver_list:
                verb_doer_receiver_list.append({
                    "doer": doer.doer_text,
                    "verb": verb.verb_text,
                    "receiver": receiver.receiver_text
                })

        return verb_doer_receiver_list


    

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

        

            



    def _is_doer_present_in_kb(self, doer: VerbDoer):
        return bool(self._find_verb_list_by_doer(doer))


    def _is_verb_present_in_kb(self, verb: Verb):
        return bool(self._find_doer_list_by_verb(verb))

    
    def _find_verb_list_by_doer(self, doer: VerbDoer):

        verb_list_by_doer = []
        for sentence in self.given_document.get_sentence_list():
            for clause in sentence.get_clause_list():
                clause_main_verb = clause.get_verb()
                for verb_doer in clause_main_verb.get_doer_list():
                    if doer.doer_text == verb_doer.doer_text:
                        verb_list_by_doer.append(clause_main_verb)
        return verb_list_by_doer

    def _find_doer_list_by_verb(self, verb: Verb):

        doer_list_by_verb = []
        for sentence in self.given_document.get_sentence_list():
            for clause in sentence.get_clause_list():
                clause_main_verb = clause.get_verb()
                if clause_main_verb.verb_text == verb.verb_text:
                    doer_list_by_verb.extend(clause_main_verb.get_doer_list())
        return doer_list_by_verb


    def _is_doer_performed_verb(self, doer: VerbDoer, verb: Verb):
        receiver = self._find_receiver_by_doer_and_verb(doer, verb)
        return receiver is not None


    def _find_receiver_by_doer_and_verb(self, doer: VerbDoer, verb: Verb):


        for sentence in self.given_document.get_sentence_list():
            for clause in sentence.get_clause_list():
                clause_main_verb = clause.get_verb()
                if clause_main_verb.verb_text == verb.verb_text:
                    for verb_doer in clause_main_verb.get_doer_list():
                        if verb_doer.doer_text == doer.doer_text:
                            receiver_list = clause_main_verb.get_receiver_list()
                            if receiver_list:
                                return receiver_list
        return []   
        

    
    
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