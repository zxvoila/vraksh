from simplenlg.framework import NLGFactory
from simplenlg.lexicon import Lexicon
from simplenlg.realiser.english import Realiser
from simplenlg.features import Tense

class ClauseGenerator:
    """Generate English sentences from semantic suggestion data"""
    
    def __init__(self):
        self.lexicon = Lexicon.getDefaultLexicon()
        self.nlg_factory = NLGFactory(self.lexicon)
        self.realiser = Realiser(self.lexicon)
    
    def generate_sentence(self, suggestion, tense="past"):
        """
        Generate natural English sentence from suggestion dict
        
        Args:
            suggestion: dict with 'doer', 'verb', 'receiver', 'location', etc.
            tense: "past", "present", or "future"
        
        Returns:
            str: Generated English sentence
        """
        clause = self.nlg_factory.createClause()
        
        clause.setSubject(suggestion.get('doer', 'They'))
        clause.setVerb(suggestion.get('verb', 'do'))
        
        if suggestion.get('receiver'):
            clause.setObject(suggestion.get('receiver'))
        
        if suggestion.get('location'):
            clause.addModifier(suggestion.get('location'))
        
        if suggestion.get('temporal'):
            clause.addModifier(suggestion.get('temporal'))
        
        # Set tense
        tense_map = {"past": Tense.PAST, "present": Tense.PRESENT, "future": Tense.FUTURE}
        clause.setFeature("TENSE", tense_map.get(tense, Tense.PAST))
        
        return self.realiser.realiseSentence(clause)