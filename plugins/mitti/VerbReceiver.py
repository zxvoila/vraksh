import spacy

from .NounAdjective import NounAdjective



class VerbReceiver:

    def __init__(self, receiver: dict):
        self.receiver = receiver

    def to_dict(self):
        self.receiver["adjective_list"] = [adj.to_dict() for adj in self.get_adjective()]
        return self.receiver

    def get_adjective(self) -> list[NounAdjective]:
        return NounAdjective.scrap(self.receiver["receiver"])

    @staticmethod
    def scrap(verb : spacy.tokens.Token) -> list:
        receiver_data = []
        receiver = next((child for child in verb.children if child.dep_ in ("dobj", "obj", "dative", "iobj")), None)
        if receiver is not None:
            receiver_data.append(VerbReceiver({
                "receiver": receiver,
                "type": "main",
                "cc": None,
            }))
            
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
                receiver_data.append(VerbReceiver({
                    "receiver": receiver_child,
                    "type": "conj",
                    "cc": receiver_cc,
                })) 

            receiver = receiver_child

        return receiver_data
