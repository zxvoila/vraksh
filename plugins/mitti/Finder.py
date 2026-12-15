
from platform import machine
import spacy
from transitions import Machine

from .FinderUtility import FinderUtility
from .VerbReceiver import VerbReceiver
from .Verb import Verb, VerbDoer, VerbLocation, VerbTemporal, VerbReceiver
from .Clause import Clause
from .Document import Document


class Finder:

    def __init__(self, knowledge_document_list : list[Document], needle_document : Document):
        self.knowledge_document_list = knowledge_document_list
        self.needle_document = needle_document

    def suggest(self):

        needle_clause = self.needle_document.get_sentence_list()[0].get_clause_list()[0]

        needle_verb = needle_clause.get_verb()
        # Further processing for doers, receivers, locations, temporals, adverbs can be added here
        needle_doer_list = needle_verb.get_doer_list()
        needle_receiver_list = needle_verb.get_receiver_list()
        needle_location_list = needle_verb.get_location()
        needle_temporal_list = needle_verb.get_temporal()
        needle_adverb_list = needle_verb.get_adverb_list()


        ## Find which elements are present in the clause
        needle_elements_present = {
            "verb": needle_verb,
            "doers": needle_doer_list,
            "receivers": needle_receiver_list,
            "locations": needle_location_list,
            "temporals": needle_temporal_list,
            "adverbs": needle_adverb_list
        }

        final_suggestions = []

        if (needle_elements_present["doers"]):
            for needle_doer in needle_elements_present["doers"]:
                final_suggestions.extend(self.traverse_knowledge_base_by_doer(needle_doer, needle_elements_present))


        if (needle_elements_present["verb"]):
            final_suggestions.extend(self.traverse_knowledge_base_by_verb(needle_elements_present["verb"], needle_elements_present))

            
        if (needle_elements_present["receivers"]):
            for receiver in needle_elements_present["receivers"]:
                final_suggestions.extend(self.traverse_knowledge_base_by_receiver(receiver, needle_elements_present))


        return final_suggestions



    def traverse_knowledge_base_by_doer(self, needle_doer: VerbDoer, needle_elements_present):

        ## Find all the verbs of this doer
        needle_doer_kb_verb_list = FinderUtility.find_verb_list_by_doer(self.knowledge_document_list, needle_doer)
        
        ## Find verb from elements_present in the doer's verb list
        if needle_elements_present["verb"]:

            ## Check if the verb from elements_present is in the doer's verb list
            for kb_verb in needle_doer_kb_verb_list:
                if kb_verb.verb_text == needle_elements_present["verb"].verb_text:
                    needle_doer_verb_kb_receiver_list = FinderUtility.find_receiver_by_doer_and_verb(self.knowledge_document_list, needle_doer, kb_verb)
                    
                    ## Now create a list of dictionary which contains doer, verb and receiver 
                    needle_doer_verb_kb_receiver_list = []
                    for kb_receiver in needle_doer_verb_kb_receiver_list:
                        needle_doer_verb_kb_receiver_list.append({
                            "doer": needle_doer.doer_text,
                            "verb": kb_verb.verb_text,
                            "receiver": kb_receiver.receiver_text
                    })
                    
                    return needle_doer_verb_kb_receiver_list



        for kb_verb in needle_doer_kb_verb_list:
                
            ## find list of receivers for this verb and doer 
            needle_doer_verb_kb_receiver_list = FinderUtility.find_receiver_by_doer_and_verb(self.knowledge_document_list, needle_doer, kb_verb)

            ## Now create a list of dictionary which contains doer, verb and receiver 
            needle_doer_verb_kb_receiver_list = []
            for kb_receiver in needle_doer_verb_kb_receiver_list:
                needle_doer_verb_kb_receiver_list.append({
                    "doer": needle_doer.doer_text,
                    "verb": kb_verb.verb_text,
                    "receiver": kb_receiver.receiver_text
                })

            if needle_doer_verb_kb_receiver_list:
                return needle_doer_verb_kb_receiver_list
            
        return []
            

    def traverse_knowledge_base_by_verb(self, needle_verb: Verb, needle_elements_present):

        ## Find all the doers of this verb
        verb_doer_list = FinderUtility.find_doer_list_by_verb(self.knowledge_document_list, needle_verb)

        ## Find doer from needle_elements_present in the verb's doer list
        if needle_elements_present["doers"]:
            for doer in verb_doer_list:
                if doer.doer_text in [ doer.doer_text for doer in needle_elements_present["doers"]]:
                    receiver_list = FinderUtility.find_receiver_by_doer_and_verb(self.knowledge_document_list, doer, needle_verb)
                    
                    ## Now create a list of dictionary which contains doer, verb and receiver 
                    verb_doer_receiver_list = []
                    for receiver in receiver_list:
                        verb_doer_receiver_list.append({
                            "doer": doer.doer_text,
                            "verb": needle_verb.verb_text,
                            "receiver": receiver.receiver_text
                        })
                    
                    return verb_doer_receiver_list

        ## If no specific doer is present in elements_present, create list for all doers
        verb_doer_receiver_list = []
        for doer in verb_doer_list:
            receiver_list = FinderUtility.find_receiver_by_doer_and_verb(self.knowledge_document_list, doer, needle_verb)
            for receiver in receiver_list:
                verb_doer_receiver_list.append({
                    "doer": doer.doer_text,
                    "verb": needle_verb.verb_text,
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