
from .Clause import Clause

from .Verb import Verb
from .Document import Document
from .Noun import Noun

class FinderUtility:


    def find_clause_by_id(kb_document_list: list[Document], clause_id: str) -> "Clause":
        for kb_document in kb_document_list:
            for sentence in kb_document.get_sentence_list():
                for clause in sentence.get_clause_list():
                    if clause.clause_id == clause_id:
                        return clause
        return None

    @staticmethod
    def find_verb_list_by_noun(kb_document_list: list[Document], doer: Noun):
        verb_list_by_doer = []
        for kb_document in kb_document_list:
            for sentence in kb_document.get_sentence_list():
                for clause in sentence.get_clause_list():
                    clause_main_verb = clause.get_root_verb()
                    if not clause_main_verb:
                        continue
                    verb_doer = clause.get_root_verb_doer()
                    if not verb_doer:
                        continue
                    if doer.noun_text == verb_doer.noun_text:
                        verb_list_by_doer.append(clause_main_verb)

        return verb_list_by_doer

    @staticmethod
    def find_doer_list_by_verb(kb_document_list: list[Document], verb: Verb):

        doer_list_by_verb = []
        for kb_document in kb_document_list:
            for sentence in kb_document.get_sentence_list():
                for clause in sentence.get_clause_list():
                    clause_main_verb = clause.get_root_verb()

                    if not clause_main_verb:
                        continue
                    if clause_main_verb.verb_text == verb.verb_text:
                        verb_doer = clause.get_root_verb_doer()
                        if not verb_doer:
                            continue
                        doer_list_by_verb.append(verb_doer)
        return doer_list_by_verb
    
    @staticmethod
    def find_location_by_doer_and_verb(kb_document_list: list[Document], doer: Noun, verb: Verb):  
        location_list = []
        for kb_document in kb_document_list:
            for sentence in kb_document.get_sentence_list():
                for clause in sentence.get_clause_list():
                    clause_main_verb = clause.get_root_verb()
                    if not clause_main_verb:
                        continue
                    if clause_main_verb.verb_text == verb.verb_text:
                        verb_doer = clause.get_root_verb_doer()
                        if verb_doer and verb_doer.noun_text == doer.noun_text:
                            location = clause.clause_location
                            if location and location.location_text is not None:
                                location_list.append(location)
        return location_list if location_list else None



    def find_location_by_doer_and_verb_and_receiver(kb_document_list: list[Document], doer: Noun, verb: Verb, receiver: Noun):
        location_list = []
        for kb_document in kb_document_list:
            for sentence in kb_document.get_sentence_list():
                for clause in sentence.get_clause_list():
                    clause_main_verb = clause.get_root_verb()
                    if not clause_main_verb:
                        continue
                    if clause_main_verb.verb_text == verb.verb_text:
                        verb_doer = clause.get_root_verb_doer()
                        verb_receiver = clause.get_root_verb_receiver()
                        if verb_doer and verb_doer.noun_text == doer.noun_text and verb_receiver and verb_receiver.noun_text == receiver.noun_text:
                            location = clause.clause_location
                            if location and location.location_text is not None:
                                location_list.append(location)
        return location_list if location_list else None
    
    
    @staticmethod
    def find_receiver_list_by_doer_and_verb(kb_document_list : list[Document], doer: Noun, verb: Verb):
        receiver_list = []
        for kb_document in kb_document_list:
            for sentence in kb_document.get_sentence_list():
                for clause in sentence.get_clause_list():
                    clause_main_verb = clause.get_root_verb()
                    if not clause_main_verb:
                        continue
                    if clause_main_verb.verb_text == verb.verb_text:
                        verb_doer = clause.get_root_verb_doer()
                        if verb_doer and verb_doer.noun_text == doer.noun_text:
                            receiver = clause.get_root_verb_receiver()
                            if receiver:
                                receiver_list.append(receiver)
        return receiver_list if receiver_list else None