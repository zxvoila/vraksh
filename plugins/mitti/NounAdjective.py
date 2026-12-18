import spacy
class NounAdjective:

    def __init__(self, adjective : dict):
        self.spacy_token_adjective = adjective["spacy_token_adjective"]
        self.adjective_text = adjective["spacy_token_adjective"].text
        self.type = adjective["type"]

    def __bool__(self):
        return bool(self.adjective_text)
    
    def to_dict(self):
        return {
            "adjective_text": self.adjective_text,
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
                    adjective_list.append(NounAdjective({"spacy_token_adjective": child , "type": "acomp"}))
        adjective_list.extend([
            NounAdjective({"spacy_token_adjective": child , "type": "amod"})
            for child in noun.children
            if child.dep_ == "amod" and child.head == noun
        ])

        return adjective_list


    