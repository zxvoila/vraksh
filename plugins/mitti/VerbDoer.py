
import spacy

from .NounAdjective import NounAdjective


class VerbDoer:

    def __init__(self, doer : dict):
        self.spacy_token_doer = doer["spacy_token_doer"]
        self.doer_text = doer["spacy_token_doer"].text
        self.doer_type = doer["doer_type"]
        self.cc = doer["cc"]

    def to_dict(self):
        dict = {}
        dict["doer_text"] = self.doer_text
        dict["doer_type"] = self.doer_type
        dict["cc"] = self.cc.text if self.cc else None
        dict["adjective_list"] = [adj.to_dict() for adj in self.get_adjective()]
        return dict


    def get_adjective(self) -> list["NounAdjective"]:
        return NounAdjective.scrap(self.spacy_token_doer)
        

    @staticmethod
    def scrap(verb : spacy.tokens.Token) -> list:
        
        doer_data = []

        ## get child which has nsubj 
        doer = next((child for child in verb.children if child.dep_ == "nsubj"), None)

        if doer:
            main_doer = {
                "doer_text": doer.text,
                "spacy_token_doer": doer,
                "doer_type": "main",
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
                    "doer_text": doer.text,
                    "spacy_token_doer": doer,
                    "doer_type": "main",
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
                    "doer_text": doer_child.text,
                    "spacy_token_doer": doer_child,
                    "doer_type": "conj",
                    "cc": doer_cc,
                }))

            doer = doer_child
                

        return doer_data