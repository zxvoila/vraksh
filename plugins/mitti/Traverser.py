
from xml.dom.minidom import Document

from .FinderUtility import FinderUtility
from .Noun import Noun
from .Clause import Clause
from .Verb import Verb

class Traverser:
    def __init__(self, knowledge_document_list):
        self.knowledge_document_list = knowledge_document_list




class TraverserByVerbDoer:

    @staticmethod
    def traverse_knowledge_base_by_noun(knowledge_document_list, needle_doer: Noun, needle_clause: Clause):

        suggested_verb_list = []

        ## Find all the verbs of this doer
        needle_doer_kb_verb_list = FinderUtility.find_verb_list_by_noun(knowledge_document_list, needle_doer)
            
        ## Find verb from elements_present in the doer's verb list
        if needle_clause.get_root_verb():
                
            ## Check if the verb from elements_present is in the doer's verb list
            for kb_verb in needle_doer_kb_verb_list:
                if kb_verb.verb_text == needle_clause.get_root_verb().verb_text:
                    needle_doer_verb_kb_receiver_list = FinderUtility.find_receiver_list_by_doer_and_verb(knowledge_document_list, needle_doer, kb_verb)

                    ## Create sentence with receiver 
                    for receiver in needle_doer_verb_kb_receiver_list if needle_doer_verb_kb_receiver_list else []:
                        suggested_verb_list.append({
                                "doer": needle_doer.noun_text,
                                "verb": kb_verb.verb_text,
                                "receiver": receiver.noun_text if receiver else None
                            })

                    ## Create suggestion with clause location and clause temporal
                    kb_clause = FinderUtility.find_clause_by_id(knowledge_document_list, kb_verb.clause_id)
                    location = kb_clause.clause_location if kb_clause else None
                    temporal = kb_clause.clause_temporal if kb_clause else None
                    if location or temporal:
                        suggested_verb_list.append({
                            "doer": needle_doer.noun_text,
                            "verb": kb_verb.verb_text,
                            "location": location.text if location else None,
                            "temporal": temporal.text if temporal else None
                        })

            return suggested_verb_list
        
        else:

            ## If means that needle clause do not have any verb 
            ## It means , find all verbs for this doer and suggest till then 
            for kb_verb in needle_doer_kb_verb_list:
                ## find list of receivers for this verb and doer 
                needle_doer_verb_kb_receiver_list = FinderUtility.find_receiver_list_by_doer_and_verb(knowledge_document_list, needle_doer, kb_verb)
                for receiver in needle_doer_verb_kb_receiver_list if needle_doer_verb_kb_receiver_list else []:
                    suggested_verb_list.append({
                        "doer": needle_doer.noun_text if needle_doer else None,
                        "verb": kb_verb.verb_text if kb_verb else None,
                        "receiver": receiver.noun_text if receiver else None
                    })
                

            return suggested_verb_list

class TraverserByVerb:

    @staticmethod
    def traverse_knowledge_base_by_verb(knowledge_document_list: list[Document], needle_verb: Verb, needle_clause : Clause):

        suggestion_list = []

        ## Find all the doers of this verb
        verb_doer_list = FinderUtility.find_doer_list_by_verb(knowledge_document_list, needle_verb)

        ## Find doer from needle_clause in the verb's doer list
        if needle_clause.get_verb_doer():
            for doer in verb_doer_list if verb_doer_list else []:
                if doer.noun_text == needle_clause.get_verb_doer().noun_text:

                    ## Create further suggestion from receiver 
                    receiver_list = FinderUtility.find_receiver_list_by_doer_and_verb(knowledge_document_list, doer, needle_verb)
                    for receiver in receiver_list if receiver_list else []:
                        suggestion_list.append({
                                "doer": doer.noun_text if doer else None,
                                "verb": needle_verb.verb_text if needle_verb else None,
                                "receiver": receiver.noun_text if receiver else None
                            })

                    ## Create further suggestion from clause location and clause temporal 
                    kb_clause = FinderUtility.find_clause_by_id(knowledge_document_list, doer.clause_id)
                    location = kb_clause.clause_location if kb_clause else None
                    temporal = kb_clause.clause_temporal if kb_clause else None
                    if location or temporal:
                        suggestion_list.append({
                            "doer": doer.noun_text if doer else None,
                            "verb": needle_verb.verb_text if needle_verb else None,
                            "location": location.text if location else None,
                            "temporal": temporal.text if temporal else None
                        })

            return suggestion_list

        ## If no specific doer is present in elements_present, create list for all doers
        verb_doer_receiver_list = []
        if verb_doer_list:
            for doer in verb_doer_list if verb_doer_list else []:
                receiver_list = FinderUtility.find_receiver_list_by_doer_and_verb(knowledge_document_list, doer, needle_verb)
                for receiver in receiver_list if receiver_list else []:
                    verb_doer_receiver_list.append({
                        "doer": doer.noun_text if doer else None,
                        "verb": needle_verb.verb_text if needle_verb else None,
                        "receiver": receiver.noun_text if receiver else None
                    })

        return verb_doer_receiver_list