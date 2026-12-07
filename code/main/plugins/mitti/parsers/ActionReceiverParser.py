from plugins.mitti.parsers.ActionParser import ActionParser
from plugins.mitti.beans.Action import Action
from plugins.mitti.beans.ActionReceiver import ActionReceiver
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

# VR-1212
class ActionReceiverParser():

    def set_verbosity(self, level = 0):
        self.verbose_level = level 
        logging.info(json.dumps({"event": f"Verbosity set to level {self.verbose_level}"})) if self.verbose_level > 0 else None


    def get_action_receiver(self, token_action : Action):
        
        for token in token_action.children:

            secondary_receiver_token = next((child for child in token.children if child.dep_.casefold() == "conj".casefold()), None)
            cc_token = next((child for child in token.children if child.dep_.casefold() == "cc".casefold()), None)
            
            ## Now check if this action has any direct object which is non living
            if (token.dep_.casefold() == "dobj"):
                action_receiver_list = []
                if secondary_receiver_token is not None:
                    secondary_receiver = ActionReceiver()
                    secondary_receiver.set_spacy_token(secondary_receiver_token)
                    secondary_receiver.set_primary_receiver_id(token.i)
                    secondary_receiver.set_link_to_primary_by(cc_token.text if cc_token is not None else None)
                    action_receiver_list.append(secondary_receiver)

                action_receiver = ActionReceiver()
                logging.info(json.dumps({"event": f"Extract", "token": f"{token.text}", "type" : "action_receiver"})) if self.verbose_level > 0 else None
                action_receiver.set_spacy_token(token)
                action_receiver_list.append(action_receiver)
                return action_receiver_list

            ## We have to handle the cases when object is not direct object and living object
            if (token.dep_.casefold() == "prep"):
                return self._parse_prep(token)


        logging.warning(json.dumps({"event": f"Extract", "type" : "action_receiver", "_message": "No action receiver found"})) if self.verbose_level > 0 else None
        return None


    # In this method we will evaluate if object could be the prep object
    def _parse_prep(self, token):

        result = []

        if (token.text.casefold() == "with") or (token.text.casefold() == "to"):

            prep_obj_list = [child for child in token.children if child.dep_.casefold() == "pobj"]
            if list(prep_obj_list):
                action_receiver = ActionReceiver()
                logging.info(json.dumps({"event": f"Extract", "token": f"{prep_obj_list[0].text}", "type" : "action_receiver"})) if self.verbose_level > 0 else None
                action_receiver.set_spacy_token(prep_obj_list[0])
                return action_receiver

        logging.warning(json.dumps({"event": f"Extract", "type" : "action_receiver", "_message": "No action receiver found"})) if self.verbose_level > 0 else None
        return None


### Testing 
# action_parser = ActionParser()
# scene = action_parser.nlp("I am playing with my calculator which is placed on the table")
# action_token_playing = action_parser.get_action_by_text(scene, "playing")

# action_receiver_parser = ActionReceiverParser()
# result = action_receiver_parser.get_action_receiver(action_token_playing)
# assert result[0].text == "calculator" 

# scene = action_parser.nlp("I am going to school")
# action_parser = ActionParser()
# action_token_going = action_parser.get_action_by_text(scene, "going")

# action_receiver_parser = ActionReceiverParser()
# result = action_receiver_parser.get_action_receiver(action_token_going)
# assert result[0].text == "school"

# scene = action_parser.nlp("I am playing cricket in the ground")
# action_parser = ActionParser()
# action_token_playing = action_parser.get_action_by_text(scene, "playing")

# action_receiver_parser = ActionReceiverParser()
# result = action_receiver_parser.get_action_receiver(action_token_playing)
# assert result[0].text == "cricket", "FAILED" 