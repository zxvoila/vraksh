import spacy

from .NounAdjective import NounAdjective



class VerbReceiver:

    def __init__(self, receiver):
        self.receiver = receiver

    def get_receiver_adjective(self):
        adjectives = NounAdjective.scrap(self.receiver)
        return [NounAdjective(adjective) for adjective in adjectives]


    @staticmethod
    def scrap(verb : spacy.tokens.Token):
        receiver_data = []
        receiver = next((child for child in verb.children if child.dep_ in ("dobj", "obj", "dative", "iobj")), None)
        if receiver is not None:
            receiver_data.append({
                "receiver": receiver,
                "type": "main",
                "cc": None,
            })
            
        while receiver is not None:
            receiver_child = next(
                (child for child in receiver.children if child.dep_ == "conj"),
                None,
            )
            if receiver_child is None:
                break

            receiver_cc = next(
                (child for child in receiver.children if child.dep_ == "cc"),
                None,
            )
            if receiver_cc is not None and receiver_cc.text.lower() in ("and", "or", "but"):
                receiver_data.append({
                    "receiver": receiver_child,
                    "type": "conj",
                    "cc": receiver_cc,
                })

            receiver = receiver_child

        return receiver_data
