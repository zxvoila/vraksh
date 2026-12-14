
import spacy.tokens

class VerbAdverb:

    def __init__(self, adverb: spacy.tokens.Token):
        self.adverb = adverb
    
    def to_dict(self):
        return {
            "adverb_text": self.adverb.text
        }
    
    @staticmethod
    def scrap(verb : spacy.tokens.Token) -> list:

        ## Check if the verb has any direct adverbial modifiers
        return [
            VerbAdverb(child)
            for child in verb.children
            if child.dep_ == "advmod" and child.head == verb
        ]