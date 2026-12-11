import spacy
class NounAdjective:

    def __init__(self, adjective : dict):
        self.adjective = adjective["adjective"]
        self.type = adjective["type"]

    def to_dict(self):
        return {
            "text": self.adjective.text,
            "type": self.type,
        }
    
    @staticmethod
    def scrap(noun) -> list["NounAdjective"]:

        adjective_list = []

        ## Check if the noun has any direct adjectival modifiers
        ## Check if noun verb is aux and has acomp
        if noun.head.pos_ == "AUX":
            for child in noun.head.children:
                if child.dep_ == "acomp":
                    adjective_list.append(NounAdjective({"adjective": child , "type": "acomp"}))
        adjective_list.extend([
            NounAdjective({"adjective": child , "type": "amod"})
            for child in noun.children
            if child.dep_ == "amod" and child.head == noun
        ])

        return adjective_list


    