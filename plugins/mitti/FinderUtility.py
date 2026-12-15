
from .Verb import Verb
from .Document import Document
from .Noun import Noun

class FinderUtility:


    @staticmethod
    def is_doer_present_in_kb(kb_document_list: list[Document], doer: Noun):
        return bool(FinderUtility.find_verb_list_by_doer(kb_document_list, doer))


    @staticmethod
    def is_verb_present_in_kb(kb_document_list: list[Document], verb: Verb):
        return bool(FinderUtility.find_doer_list_by_verb(kb_document_list, verb))


    @staticmethod
    def find_verb_list_by_doer(kb_document_list: list[Document], doer: Noun):

        verb_list_by_doer = []
        for kb_document in kb_document_list:
            for sentence in kb_document.get_sentence_list():
                for clause in sentence.get_clause_list():
                    clause_main_verb = clause.get_verb()
                    if not clause_main_verb:
                        continue
                    verb_doer = clause.get_verb_doer()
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
                    clause_main_verb = clause.get_verb()

                    if not clause_main_verb:
                        continue
                    if clause_main_verb.verb_text == verb.verb_text:
                        verb_doer = clause.get_verb_doer()
                        if not verb_doer:
                            continue
                        doer_list_by_verb.append(verb_doer)
        return doer_list_by_verb


    @staticmethod
    def is_doer_performed_verb(kb_document_list: list[Document], doer: Noun, verb: Verb):
        receiver = FinderUtility.find_receiver_by_doer_and_verb(kb_document_list, doer, verb)
        return receiver is not None

    @staticmethod
    def find_receiver_by_doer_and_verb(kb_document_list : list[Document], doer: Noun, verb: Verb):

        for kb_document in kb_document_list:
            for sentence in kb_document.get_sentence_list():
                for clause in sentence.get_clause_list():
                    clause_main_verb = clause.get_verb()
                    if not clause_main_verb:
                        continue
                    if clause_main_verb.verb_text == verb.verb_text:
                        verb_doer = clause.get_verb_doer()
                        if verb_doer and verb_doer.noun_text == doer.noun_text:
                            receiver = clause.get_verb_receiver()
                            if receiver:
                                return receiver
        return None