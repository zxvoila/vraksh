import pytest

from plugins.entry.DocumentToSpacyPlugin import DocumentToSpacyPlugin
from plugins.mitti.MittiPlugin import MittiPlugin


def test_clause_parsing():
    mitti = MittiPlugin()
    mitti.set_verbosity(0)
    entry = DocumentToSpacyPlugin()
    story = "On a sunny afternoon in the park at 10:00 AM, a little boy named Ravi lost his favorite red ball. He searched everywhere until he found it stuck in a bush near the old oak tree. With a big smile, Ravi hugged the ball and ran back to his mother, happy to have his friend back."
    doc = entry.spacy_doc(story)
    mitti.index(doc)

def test_clause_parsing_1():
    mitti = MittiPlugin()
    mitti.set_verbosity(0)
    entry = DocumentToSpacyPlugin()
    story = "Ravi hugged the ball and ran back to his mother, happy to have his friend back."
    doc = entry.spacy_doc(story)
    mitti.index(doc)

def test_clause_parsing_2():
    mitti = MittiPlugin()
    mitti.set_verbosity(0)
    entry = DocumentToSpacyPlugin()
    story = "Yesterday evening in New York City, Tom ran from Central Park to Times Square. He stopped briefly at a street vendor near 42nd Street. Finally, he reached the train station at Grand Central Terminal."
    # story = "On Monday at 2:00 PM, Sarah arrived at the coffee shop downtown. She ordered an espresso and sat by the window. After 30 minutes, she left the coffee shop and walked home"
    # story = "ram and shyam eats apple at 10:00 AM"
    doc = entry.spacy_doc(story)
    mitti.index(doc)

def test_clause_parsing_3():
    mitti = MittiPlugin()
    mitti.set_verbosity(0)
    entry = DocumentToSpacyPlugin()
    story = "Yesterday evening in New York City, Tom ran from Central Park to Times Square. He stopped briefly at a street vendor near 42nd Street. Finally, he reached the train station at Grand Central Terminal."
    # story = "ram and shyam eats apple at 10:00 AM"
    doc = entry.spacy_doc(story)
    mitti.index(doc)

def test_clause_parsing_4():
    mitti = MittiPlugin()
    mitti.set_verbosity(0)
    entry = DocumentToSpacyPlugin()
    story = "Yesterday evening in New York City, Tom ran from Central Park to Times Square."
    story = "ram and shyam eats apple at 10:00 AM"
    doc = entry.spacy_doc(story)
    mitti.index(doc)


def test_who_run_action_1():

    mitti = MittiPlugin()
    mitti.set_verbosity(0)
    entry = DocumentToSpacyPlugin()
    doc = entry.spacy_doc("Ram eats an apple. Amit eats an orange")

    mitti.index(doc)
    doer_id = mitti.who_action(doc[1])
    assert doer_id is not None
    assert entry.get_token_by_id(doc, doer_id).text == "Ram"


    token = entry.get_token_by_text(doc, "eats", 2)
    doer_id_2 = mitti.who_action(token)
    assert doer_id_2 is not None
    assert entry.get_token_by_id(doc, doer_id_2).text == "Amit"


def test_who_run_action_2():

    mitti = MittiPlugin()
    mitti.set_verbosity(0)
    entry = DocumentToSpacyPlugin()
    story = "amit works in freshworks because he likes it and enjoys the challenges. he wants to become an architect. he said that he will succeed."
    doc = entry.spacy_doc(story)

    mitti.index(doc)
    doer_id = mitti.who_action(doc[6])
    assert doer_id is not None
    assert entry.get_token_by_id(doc, doer_id).text == "he"


    token = entry.get_token_by_text(doc, "works", 1)
    doer_id_2 = mitti.who_action(token)
    assert doer_id_2 is not None
    assert entry.get_token_by_id(doc, doer_id_2).text == "amit"


def test_time_of_action():

    mitti = MittiPlugin()
    mitti.set_verbosity(5)
    entry = DocumentToSpacyPlugin()
    spacy_doc = entry.spacy_doc("Monday, Ram eats an apple at 12 PM. Sunday, Amit eats an orange around morning")
    mitti.truncate()
    mitti.index(spacy_doc)

    time = mitti.when_action(entry.get_token_by_text(spacy_doc,"eats", 1), entry.get_token_by_text(spacy_doc, "Ram", 1))
    print("Time is " , time)
    assert time == "Monday at 12 PM", time
        
    time = mitti.when_action(entry.get_token_by_text(spacy_doc,"eats", 2), entry.get_token_by_text(spacy_doc, "Amit", 1))
    print("Time is " , time)
    assert time == "Sunday around morning", time