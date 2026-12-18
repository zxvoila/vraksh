
import spacy.tokens

from .VerbAdverb import VerbAdverb

from .Temporal import Temporal

from .Noun import Noun
from .Location import Location

class Verb:

    def __init__(self, clause_id: str, verb: spacy.tokens.Token):
        self.clause_id = clause_id
        self.verb_text = verb.text
        self.spacy_token_verb = verb


    def __bool__(self):
        return bool(self.verb_text)
        

    @staticmethod
    def scrap(clause_id: str, spacy_verb : spacy.tokens.Token):
        return Verb(clause_id, spacy_verb)

    def is_aux_verb(self) -> bool:
        return self.spacy_token_verb.pos_.lower() == "aux"

    def get_adverb_list(self) -> list[VerbAdverb]:
        return VerbAdverb.scrap(self.spacy_token_verb)


    def to_dict(self):
        return {
            "verb_text": self.verb_text,
            "verb_adverb_list": [adverb.to_dict() for adverb in self.get_adverb_list()],
        }