from plugins.mitti.beans.ActionDoer import ActionDoer
from plugins.mitti.beans.Action import Action

import logging, json

from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parents[2]
LOG_FILE = SCRIPT_DIR / "app.log"

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    force=True,
    format="%(message)s",
    encoding="utf-8",
)

# VR-4323
class ActionDoerParser():


    def set_verbosity(self, level = 0):
        self.verbose_level = level 
        import logging, json
        logging.info(json.dumps({"event": f"Verbosity set to level {self.verbose_level}"})) if self.verbose_level > 0 else None

    def get_action_doer(self, token_verb: Action):

        action_doer_list = []
        for token in token_verb.children:

            if token.dep_.casefold() == "nsubj".casefold():

                ## Check if token has an child with cc dep_ 
                secondary_doer_token = next((child for child in token.children if child.dep_.casefold() == "conj".casefold()), None)
                cc_token = next((child for child in token.children if child.dep_.casefold() == "cc".casefold()), None)
                if secondary_doer_token is not None:
                    action_doer = ActionDoer()
                    action_doer.set_spacy_token(secondary_doer_token)
                    action_doer.set_primary_doer_id(token.i)
                    action_doer.set_link_to_primary_by(cc_token.text if cc_token is not None else None)
                    action_doer_list.append(action_doer)

                action_doer = ActionDoer()
                logging.info(json.dumps({"event": f"Extract", "token": f"{token.text}", "type" : "action_doer"})) if self.verbose_level > 0 else None
                action_doer.set_spacy_token(token)
                action_doer_list.append(action_doer)
                return action_doer_list

        logging.warning(json.dumps({"event": f"Extract", "type" : "action_doer", "_message": "No action doer found"})) if self.verbose_level > 0 else None
        return None

    def get_action_doer_by_text(self, token_verb: Action, token_text: str):
        
        for token in token_verb.children:

            if token.dep_.casefold() == "nsubj".casefold() and token.text.casefold() == token_text.casefold():
                action_doer = ActionDoer()
                logging.info(json.dumps({"event": f"Extract", "token": f"{token.text}", "type" : "action_doer_by_text"})) if self.verbose_level > 0 else None
                action_doer.set_spacy_token(token)
                return action_doer

        logging.warning(json.dumps({"event": f"Extract", "type" : "action_doer_by_text", "_message": "No action doer found by text"})) if self.verbose_level > 0 else None
        return None





### Testing 

# scene = nlp("Amit eats fruits")
# action_doer_parser = ActionDoerParser()
# action_parser = ActionParser()
# action_eat = action_parser.get_action_by_text(scene, "eats")
# action_doer_amit = action_doer_parser.get_action_doer_by_text(action_eat, "Amit")[0]
# assert action_doer_parser.is_person(action_doer_amit) == True

# scene = nlp("India does good job")
# action_doer_parser = ActionDoerParser()
# action_parser = ActionParser()
# action_does = action_parser.get_action_by_text(scene, "does")
# action_doer_india = action_doer_parser.get_action_doer_by_text(action_does, "India")[0]
# assert action_doer_parser.is_gpe(action_doer_india) == True

# action_doer_parser = ActionDoerParser()
# scene = action_doer_parser.nlp("Amit drinks juice")
# action_doer_parser.graph(scene)
