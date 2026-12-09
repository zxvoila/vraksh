
import spacy

from .NounAdjective import NounAdjective


class VerbDoer:

    def __init__(self, doers : dict):
        self.doers = doers

    def to_dict(self):
        self.doers["adjective"] = [adj.to_dict() for adj in self.get_adjective()]
        return self.doers


    def get_adjective(self) -> list["NounAdjective"]:
        return NounAdjective.scrap(self.doers["doer"])
        

    @staticmethod
    def scrap(verb : spacy.tokens.Token) -> list:
        
        doer_data = []

        ## get child which has nsubj 
        doer = next((child for child in verb.children if child.dep_ == "nsubj"), None)

        if doer:
            main_doer = {
                "doer": doer,
                "type": "main",
                "cc": None,
            }

            doer_data.append(VerbDoer(main_doer))


        ## If doer is none then check if verb is sub ordinate i.e conj or xcomp then inherit the doer from the parent verb
        if doer is None and verb.dep_ in ("conj", "xcomp"):
            parent_verb = verb.head
            doer = next(
                (child for child in parent_verb.children if child.dep_ == "nsubj"),
                None,
            )
            if doer is not None:
                doer_data.append(VerbDoer({
                    "doer": doer,
                    "type": "main",
                    "cc": None,
                }))


        ## find if any other doer linked with this doer with AND OR BUT and append their doer, cc into doer_data
        while doer is not None:
            doer_child = next(
                (child for child in doer.children if child.dep_ == "conj"),
                None,
            )
            if doer_child is None:
                break

            doer_cc = next(
                (child for child in doer.children if child.dep_ == "cc"),
                None,
            )

            if doer_cc is not None and doer_cc.text.lower() in ("and", "or", "but"):
                doer_data.append(VerbDoer({
                    "doer": doer_child,
                    "type": "conj",
                    "cc": doer_cc,
                }))

            doer = doer_child
                

        return doer_data