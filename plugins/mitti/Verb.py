
import spacy.tokens

from .VerbAdverb import VerbAdverb

from .VerbReceiver import VerbReceiver

from .VerbTemporal import VerbTemporal

from .VerbDoer import VerbDoer
from .VerbLocation import VerbLocation

class Verb:

    def __init__(self, verb: spacy.tokens.Token):
        self.verb_text = verb.text
        self.spacy_token_verb = verb


    @staticmethod
    def scrap(spacy_verb : spacy.tokens.Token):
        return Verb(spacy_verb)

    def is_aux_verb(self) -> bool:
        return self.spacy_token_verb.pos_.lower() == "aux"
    
    def get_doer_list(self) -> list[VerbDoer]:
        return VerbDoer.scrap(self.spacy_token_verb)

    def get_receiver_list(self) -> list[VerbReceiver]:
        return VerbReceiver.scrap(self.spacy_token_verb)

    def get_location(self) -> VerbLocation:
        return VerbLocation.scrap(self.spacy_token_verb)

    def get_adverb_list(self) -> list[VerbAdverb]:
        return VerbAdverb.scrap(self.spacy_token_verb)

    def get_temporal(self) -> VerbTemporal:
        return VerbTemporal.scrap(self.spacy_token_verb)


    def to_dict(self):
        return {
            "verb_text": self.verb_text,
            "doer_list": [doer.to_dict() for doer in self.get_doer_list()],
            "receiver_list": [receiver.to_dict() for receiver in self.get_receiver_list()],
            "verb_location": self.get_location().to_dict(),
            "verb_adverb_list": [adverb.to_dict() for adverb in self.get_adverb_list()],
            "verb_temporal": self.get_temporal().to_dict()
        }