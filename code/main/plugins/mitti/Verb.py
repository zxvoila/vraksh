
import spacy.tokens

from .VerbReceiver import VerbReceiver

from .VerbTemporal import VerbTemporal

from .VerbDoer import VerbDoer
from .VerbLocation import VerbLocation

class Verb:

    def __init__(self, verb: spacy.tokens.Token):
        self.verb = verb

    @staticmethod
    def scrap(clause):
        return Verb(clause["spacy_token"])

    def get_doer_list(self):
        return VerbDoer.scrap(self.verb)


    def get_receiver_list(self):
        return VerbReceiver.scrap(self.verb)


    def get_location(self):

        return VerbLocation.scrap(self.verb)

    def get_temporal(self):
        return VerbTemporal.scrap(self.verb)

    def to_dict(self):
        return {
            "verb": self.verb
        }