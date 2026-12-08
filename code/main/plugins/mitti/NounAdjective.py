
class NounAdjective:

    def __init__(self, adjective):
        self.adjective = adjective

    
    @staticmethod
    def scrap(noun):
    
        ## Check if the noun has any direct adjectival modifiers
        return [
            child
            for child in noun.children
            if child.dep_ == "amod" and child.head == noun
        ]

    