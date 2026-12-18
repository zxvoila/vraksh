
import spacy

from .NounAdjective import NounAdjective


class Noun:

    def __init__(self, clause_id: str, noun : dict):
        self.clause_id = clause_id
        self.spacy_token_noun = noun["spacy_token_noun"]
        self.noun_text = noun["spacy_token_noun"].text
        self.context_attributes = noun["context_attributes"]


    def to_dict(self):
        dict = {}
        dict["clause_id"] = self.clause_id
        dict["noun_text"] = self.noun_text
        dict["context_attributes"] = self.context_attributes
        dict["adjective_list"] = [adj.to_dict() for adj in self.get_adjective()]
        return dict


    def get_adjective(self) -> list["NounAdjective"]:
        return NounAdjective.scrap(self.spacy_token_noun)


    def __bool__(self):
        return bool(self.noun_text)
        