
from .Verb import Verb
from .VerbDoer import VerbDoer
from .Document import Document
from .VerbReceiver import VerbReceiver

class FinderUtility:


    @staticmethod
    def is_doer_present_in_kb(kb_document_list: list[Document], doer: VerbDoer):
        return bool(FinderUtility.find_verb_list_by_doer(kb_document_list, doer))


    @staticmethod
    def is_verb_present_in_kb(kb_document_list: list[Document], verb: Verb):
        return bool(FinderUtility.find_doer_list_by_verb(kb_document_list, verb))


    @staticmethod
    def find_verb_list_by_doer(kb_document_list: list[Document], doer: VerbDoer):

        verb_list_by_doer = []
        for kb_document in kb_document_list:
            for sentence in kb_document.get_sentence_list():
                for clause in sentence.get_clause_list():
                    clause_main_verb = clause.get_verb()
                    for verb_doer in clause_main_verb.get_doer_list():
                        if doer.doer_text == verb_doer.doer_text:
                            verb_list_by_doer.append(clause_main_verb)
        return verb_list_by_doer

    @staticmethod
    def find_doer_list_by_verb(kb_document_list: list[Document], verb: Verb):

        doer_list_by_verb = []
        for kb_document in kb_document_list:
            for sentence in kb_document.get_sentence_list():
                for clause in sentence.get_clause_list():
                    clause_main_verb = clause.get_verb()
                    if clause_main_verb.verb_text == verb.verb_text:
                        doer_list_by_verb.extend(clause_main_verb.get_doer_list())
        return doer_list_by_verb


    @staticmethod
    def is_doer_performed_verb(kb_document_list: list[Document], doer: VerbDoer, verb: Verb):
        receiver = FinderUtility.find_receiver_by_doer_and_verb(kb_document_list, doer, verb)
        return receiver is not None

    @staticmethod
    def find_receiver_by_doer_and_verb(kb_document_list : list[Document], doer: VerbDoer, verb: Verb):

        for kb_document in kb_document_list:
            for sentence in kb_document.get_sentence_list():
                for clause in sentence.get_clause_list():
                    clause_main_verb = clause.get_verb()
                    if clause_main_verb.verb_text == verb.verb_text:
                        for verb_doer in clause_main_verb.get_doer_list():
                            if verb_doer.doer_text == doer.doer_text:
                                receiver_list = clause_main_verb.get_receiver_list()
                                if receiver_list:
                                    return receiver_list
        return []   