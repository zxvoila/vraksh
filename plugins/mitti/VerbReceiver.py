import spacy

from .NounAdjective import NounAdjective



class VerbReceiver:

    def __init__(self, receiver: dict):
        self.spacy_token_receiver = receiver["spacy_token_receiver"]
        self.receiver_text = receiver["receiver_text"]
        self.receiver_type = receiver["receiver_type"]
        self.cc = receiver["cc"]

    def to_dict(self):
        dict = {}
        dict["receiver_text"] = self.receiver_text
        dict["receiver_type"] = self.receiver_type
        dict["cc"] = self.cc.text if self.cc else None
        dict["adjective_list"] = [adj.to_dict() for adj in self.get_adjective()]
        return dict

    def get_adjective(self) -> list[NounAdjective]:
        return NounAdjective.scrap(self.spacy_token_receiver)

    @staticmethod
    def scrap(verb : spacy.tokens.Token) -> list:
        receiver_data = []
        receiver = next((child for child in verb.children if child.dep_ in ("dobj", "obj", "dative", "iobj")), None)
        if receiver is not None:
            receiver_data.append(VerbReceiver({
                "spacy_token_receiver": receiver,
                "receiver_text": receiver.text,
                "receiver_type": "main",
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
                    "spacy_token_receiver": receiver_child,
                    "receiver_text": receiver_child.text,
                    "receiver_type": "conj",
                    "cc": receiver_cc,
                })) 

            receiver = receiver_child

        return receiver_data
