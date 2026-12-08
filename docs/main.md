# Documentation

## Meaning of relations

1. nsub
   1. nominal subject
   2. subject of the verb
   3. 
2. iobj
   1. indirect object
   2. indirect object of the verb
3. dobj
   1. direct object
   2. direct object of the verb
4. prep
   1. preposition
   2. preposition of the verb
5. pobj
   1. preposition object
   2. object of the preposition
6. det
   1. determiner
   2. determiner of the noun
7. advmod (adverb rel)
   1. adverb modifier 
   2. word that modifies the verb
8. advcl (adverb rel)
   1. adverb clause 
   2. a clause is present to modify (add details to ) the main verb clause
   3. Without advcl also, sentence is complete
      1. Examples
         1. I visit temple because I feel in peace 
         2. I eat fruits if they are sweet
9. relcl (noun modifer)
   1.  Relation clause modifier
   2.  Unlike advcl, which modifies verb i.e. explain more about action, relcl modifies noun
   3.  Examples
       1.  I am working on a project that (I love) (relcl)
       2.  
10. amod (adjective rel)
   1.  Adjective modifier
   2.  Sit next to noun
       1.  Examples
           1.  Amit is a good(amod) boy(noun)
11. acomp (adjective rel)
    1.  Adjective complement
    2.  Sit next to linking verb ( is , to be , become etc)
    3.  Examples
        1.  Amit is(verb) good(acomp)
12. ccomp (object rel)
    1.  clipped complement
    2.  When object is a clause with its own subject and verb
    3.  If you remove ccomp component then sentence become incomplete
    4.  Verb in the main clause is weak like says, knows, think, believe
    5. Examples
       1. The programmer says (main verb) that (he is written the script) (ccomp)
 13. xcomp (object rel)
     1.  open complement
         1.  When object is a clause with its verb and hire subject from main verb itself
         2.  If you remove ccomp component then sentence become incomplete
         3.  Verb in the main clause if weak and usually control verbs like try, like, start, want
         4. Examples
            1. Amit drinks water to run faster - It is advcl because "run faster" is modifying main verb drinks
            2. "Amit try to jump higher" is xcomp .. try is weak verb and jump higher hires subject Amit 
13. cc & conjuc (and , or , )
    1.  Cordinating Conjuction and Conjuction
    2.  Examples
        1.  Amit loves fruits and sweets. Here "and" is cc 
        2.  Fruits and Sweet are in conjuction relationship
14. npadvmod
    1.  noun phrase advmod
    2.  It provide additional details about the main verb
    3.  Entity which is providing additional details is "noun phrase"
    4.  Examples
        1.  yesterday, I played football
        2.  last night, I went to market
15. dative
   1. indirect object
   2. indirect object always bear the result of the main verb

## More clear differences between xcom, ccom, advcl 

I'll help you understand the spaCy clause relationships and whether "Amit drinks to run faster" is an xcomp. Let me first check your attached files to see what you're working on.

Read 
Completed with input: {
  "path": "/Users/aaggarwal/Library/Application Support/Code/agentSessionData/9996adc3-dc4d-4556-9c46-4466b3d551c7/attachments/03b347c9-0abc-4b80-820b-c0a78eb99598"
}

Read 
Completed with input: {
  "path": "/Users/aaggarwal/Library/Application Support/Code/agentSessionData/9996adc3-dc4d-4556-9c46-4466b3d551c7/attachments/2e6f95e3-b140-4e63-9569-77d11eabf322"
}

Let me view the actual content of these files:

Ran terminal command: cat "/Users/aaggarwal/Library/Application Support/Code/agentSessionData/9996adc3-dc4d-4556-9c46-4466b3d551c7/attachments/03b347c9-0abc-4b80-820b-c0a78eb99598/file_vraksh.ipynb"

Ran terminal command: cat "/Users/aaggarwal/Library/Application Support/Code/agentSessionData/9996adc3-dc4d-4556-9c46-4466b3d551c7/attachments/2e6f95e3-b140-4e63-9569-77d11eabf322/file_vraksh.ipynb output.json"

Perfect! Now I can see your analysis. Looking at spaCy's output for "Amit drinks to run faster", the dependency is **`advcl`** (adverbial clause), **not** `xcomp`.

Here's the distinction:

## spaCy Clause Relations (xcomp, ccomp, advcl, etc.)

**`xcomp` (open clausal complement)**
- Used when a subject is "inherited" from the main clause
- Example: "He wants **to leave**" - "He" is the implicit subject of "leave"
- Typically with control verbs: want, need, like, try, start, etc.
- **No explicit subject** in the subordinate clause

**`ccomp` (clausal complement)**
- When the subordinate clause has its **own explicit subject**
- Example: "He said **that she leaves**" - "she" is the subject of "leaves"
- Used with verbs like say, think, know, believe

**`advcl` (adverbial clause)**
- When the subordinate clause modifies the main verb as an adverbial
- Example: "Amit drinks **to run faster**" - this is WHY he drinks (purpose clause)
- Answers "why", "when", "where", "if", "as", "because", etc.

## Your Specific Example

In **"Amit drinks to run faster"**:
- Main clause: "Amit drinks" (nsubj: Amit, root: drinks)
- Subordinate clause: "run faster" 
- Relationship: **`advcl`** (purpose clause explaining WHY he drinks)
- "Amit" is implicitly the subject of "run" but it's a **purpose clause**, not a control structure

This is a good case study! Even though "Amit" is inherited as the subject of "run", spaCy labels it as `advcl` rather than `xcomp` because the grammatical relationship is about purpose/reason (adverbial modifying the main verb), not control.

**Key takeaway for your vraksh project**: When analyzing clause structures, check not just subject inheritance, but also the semantic relationship (purpose, condition, reason, etc.) to correctly classify clause types.


## Complete List of Part of Speech 

Complete POS Tag List:

Tag	Meaning	Examples
NOUN	Noun	amit, john, company, work
VERB	Verb	work, run, like, become
ADJ	Adjective	fresh, big, happy, quick
ADV	Adverb	quickly, very, here, tomorrow
PROPN	Proper Noun	Amit, Google, Freshworks
PRON	Pronoun	he, she, it, they, you
DET	Determiner	the, a, an, this, that
ADP	Adposition (preposition)	in, on, at, by, to
CCONJ	Coordinating Conjunction	and, or, but, nor, yet
SCONJ	Subordinating Conjunction	because, if, since, although
NUM	Number	1, 2, 100, first, second
AUX	Auxiliary verb	is, was, will, would, can
INTJ	Interjection	oh, ah, wow, hello
PUNCT	Punctuation	., , ! ? ; :
X	Other	(rare foreign words, etc.)
SYM	Symbol	@, #, +, -
SPACE	Whitespace	(usually ignored)



## Design of Canvas 

1. It contains subjects 
2. It contains actions
3. It contains objects
4. It contains information about position of objects 
5. It contains information about time of the actions 
6. It contains information about the order of the actions
7. other things as well. 


Basic Unit of canvas 

1. subject
   1. time 
   2. location 
   3. state 
2. verb
   1. time 
   2. location
3. object 
   1. time 
   2. location 
   3. state 

