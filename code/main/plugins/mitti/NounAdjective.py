import spacy
class NounAdjective:

    def __init__(self, adjective : spacy.tokens.Token):
        self.adjective = adjective

    def to_dict(self):
        return {
            "adjective_text": self.adjective.text,
        }
    
    @staticmethod
    def scrap(noun) -> list["NounAdjective"]:
    
        ## Check if the noun has any direct adjectival modifiers
        return [
            NounAdjective(child)
            for child in noun.children
            if child.dep_ == "amod" and child.head == noun
        ]

    