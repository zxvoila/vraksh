
class VerbAdverb:

    def prepare_advmod_for_verb(self, verb):

        ## Check if the verb has any direct adverbial modifiers
        return [
            child
            for child in verb.children
            if child.dep_ == "advmod" and child.head == verb
        ]