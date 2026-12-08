
from .VerbReceiver import VerbReceiver

from .VerbTemporal import VerbTemporal

from .VerbDoer import VerbDoer
from .VerbLocation import VerbLocation

class Verb:

    def __init__(self, verb):
        self.verb = verb

    @staticmethod
    def scrap(clause):
        return [clause["spacy_token"]]

    def get_doer(self):

        doer_list = []
        doers = VerbDoer.scrap(self.verb)

        for doer in doers:
            doer_list.append(VerbDoer(doer))

        return doer_list


    def get_receiver(self):

        receiver_list = []
        receivers = VerbReceiver.scrap(self.verb)

        for receiver in receivers:
            receiver_list.append(VerbReceiver(receiver))

        return receiver_list


    def get_location(self):

        locations = VerbLocation.scrap(self.verb)
        return [VerbLocation(location) for location in locations] if locations else []

    def get_temporal(self):
        temporals = VerbTemporal.scrap(self.verb)
        return [VerbTemporal(temporal) for temporal in temporals] if temporals else []
