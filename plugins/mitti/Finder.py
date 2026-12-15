
from platform import machine
import spacy
from transitions import Machine

from .FinderUtility import FinderUtility
from .Verb import Verb
from .Noun import Noun
from .Clause import Clause
from .Document import Document


class Finder:

    def __init__(self, knowledge_document_list : list[Document], needle_document : Document):
        self.knowledge_document_list = knowledge_document_list
        self.needle_document = needle_document

    def suggest(self):

        needle_clause = self.needle_document.get_sentence_list()[0].get_clause_list()[0]

        final_suggestions = []

        if (needle_clause.clause_root == "verb"):    
            final_suggestions.extend(self.traverse_knowledge_base_by_doer(needle_clause.get_verb_doer(), needle_clause))
            final_suggestions.extend(self.traverse_knowledge_base_by_verb(needle_clause.get_verb(), needle_clause))
            # final_suggestions.extend(self.traverse_knowledge_base_by_receiver(needle_clause.get_verb_receiver(), needle_clause))

        else:

            ## It means this clause has something else as root 
            ## find that is the root 

            if (needle_clause.clause_root == "noun"):
                ## Handle the case when the root is a noun
                needle_noun_list = needle_clause.get_clause_noun_list()

                for needle_noun in needle_noun_list:
                    final_suggestions.extend(self.traverse_knowledge_base_by_doer(needle_noun, needle_clause))

        return final_suggestions



    def traverse_knowledge_base_by_doer(self, needle_doer: Noun, needle_clause: Clause):

        ## Find all the verbs of this doer
        needle_doer_kb_verb_list = FinderUtility.find_verb_list_by_doer(self.knowledge_document_list, needle_doer)
        
        ## Find verb from elements_present in the doer's verb list
        if needle_clause.get_verb():
            
            ## Check if the verb from elements_present is in the doer's verb list
            for kb_verb in needle_doer_kb_verb_list:
                if kb_verb.verb_text == needle_clause.get_verb().verb_text:
                    needle_doer_verb_kb_receiver = FinderUtility.find_receiver_by_doer_and_verb(self.knowledge_document_list, needle_doer, kb_verb)
                    return [{
                            "doer": needle_doer.noun_text,
                            "verb": kb_verb.verb_text,
                            "receiver": needle_doer_verb_kb_receiver.noun_text if needle_doer_verb_kb_receiver else None
                        }]



        for kb_verb in needle_doer_kb_verb_list:
                
            ## find list of receivers for this verb and doer 
            needle_doer_verb_kb_receiver = FinderUtility.find_receiver_by_doer_and_verb(self.knowledge_document_list, needle_doer, kb_verb)
            return [{
                    "doer": needle_doer.noun_text if needle_doer else None,
                    "verb": kb_verb.verb_text if kb_verb else None,
                    "receiver": needle_doer_verb_kb_receiver.noun_text if needle_doer_verb_kb_receiver else None
                }]
            
        return []
            

    def traverse_knowledge_base_by_verb(self, needle_verb: Verb, needle_clause : Clause):

        ## Find all the doers of this verb
        verb_doer_list = FinderUtility.find_doer_list_by_verb(self.knowledge_document_list, needle_verb)

        ## Find doer from needle_clause in the verb's doer list
        if needle_clause.get_verb_doer():
            for doer in verb_doer_list:
                if doer.noun_text == needle_clause.get_verb_doer().noun_text:
                    receiver = FinderUtility.find_receiver_by_doer_and_verb(self.knowledge_document_list, doer, needle_verb)
                    return [{
                            "doer": doer.noun_text if doer else None,
                            "verb": needle_verb.verb_text if needle_verb else None,
                            "receiver": receiver.noun_text if receiver else None
                        }]

            return []

        ## If no specific doer is present in elements_present, create list for all doers
        verb_doer_receiver_list = []
        for doer in verb_doer_list:
            receiver = FinderUtility.find_receiver_by_doer_and_verb(self.knowledge_document_list, doer, needle_verb)
            if receiver:
                verb_doer_receiver_list.append({
                    "doer": doer.noun_text if doer else None,
                    "verb": needle_verb.verb_text if needle_verb else None,
                    "receiver": receiver.noun_text if receiver else None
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