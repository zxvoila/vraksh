from simplenlg.framework import *
from simplenlg.lexicon import Lexicon
from simplenlg.realiser.english import Realiser
from simplenlg.features import *

lexicon = Lexicon.getDefaultLexicon()
realiser = Realiser(lexicon)
pf = NLGFactory(lexicon)  # Changed from PhraseFactory to NLGFactory

subject = pf.createNounPhrase("Amit")
verb = pf.createVerbPhrase("eat")
obj = pf.createNounPhrase("apple")
clause = pf.createClause(subject, verb, obj)
sub_clause = pf.createClause(pf.createNounPhrase("he"), pf.createVerbPhrase("be"), pf.createAdjectivePhrase("hungry"))
sub_clause.setFeature(Feature.COMPLEMENTISER, "because")
clause.addComplement(sub_clause)
print(realiser.realiseSentence(clause))


clause.setFeature(Feature.INTERROGATIVE_TYPE, InterrogativeType.WHERE)
print(realiser.realiseSentence(clause))