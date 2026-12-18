from ClauseGenerator import ClauseGenerator
# On Tuesday evening, Alice and Bob packed their backpacks with supplies and left for the journey. 

from plugins.mitti.MittiPlugin import MittiPlugin
from plugins.mitti.Document import Document
from pyvis.network import Network
import warnings
warnings.filterwarnings('ignore', category=FutureWarning, module='torch.jit')
warnings.simplefilter('ignore', FutureWarning)


mitti = MittiPlugin()
# story = "Ram eats fruits. Ram drinks water, Shyam eats fruits. Sita drinks juice. Sita eats dinner"
# story = "Ram eats fruits. Shyam eats dinner. Sita Drinks juice. Ram drinks juice. Ram runs. Sita runs. Amit learns books. Ram learns"
# story = """Ram eats fruit. Shyam drinks water. Sita reads books. Amit plays cricket.
# Ram drinks milk. Sita eats fruit. Shyam reads books. Amit drinks water.
# Ram is intelligent. Sita is intelligent. Shyam is kind. Amit is kind.
# Priya sings songs. Ravi plays cricket. Neha reads books. Arjun drinks milk.
# Priya is cheerful. Ravi is brave. Neha is intelligent. Arjun is brave.
# Ram runs. Sita runs. Priya sings. Ravi runs."""

# story = """
# Ram reads books. Sita reads stories. Shyam writes letters. Priya writes poems. Amit plays cricket. Ravi plays football. Neha draws pictures. Arjun paints pictures. Ram eats apples. Sita eats mangoes. Shyam drinks water. Priya drinks milk. Amit reads poems. Ravi writes stories. Neha plants trees. Arjun waters plants. Ram is intelligent. Sita is kind. Shyam is intelligent. Priya is creative. Amit is brave. Ravi is kind. Neha is creative. Arjun is brave. Ram helps Sita. Sita helps Neha. Shyam visits Ram. Priya meets Amit. Ravi teaches Arjun. Neha gives flowers to Priya. Arjun sends a letter to Shyam.

# """

# story = """
# Narendra Damodardas Modi (born 17 September 1950) is an Indian politician who has served as the prime minister of India since 26 May 2014.
# """

# document : Document = mitti.parse(story)
# print(json.dumps(document.to_dict(), indent=4))

story = """
On a Monday morning in June, Alice walked through the library and discovered an ancient book. 
She carefully picked up the book and opened it with excitement. Inside the book, she found a mysterious map that showed a hidden treasure location.

Alice immediately called her friend Bob and told him about the discovery. 
Bob rushed to the library and met Alice near the entrance. 
Together, they studied the map and planned their adventure to the mountains.

On Tuesday evening, Alice and Bob packed their backpacks with supplies and left for the journey. 
They hiked through the forest and reached a river by sunset. 
Bob collected firewood while Alice prepared their camping site. 
They cooked dinner over the fire and discussed their strategy to find the treasure.
After that they cook the breakfast.

Wednesday morning arrived with heavy rain. 
Alice and Bob decided to continue their search despite the weather. 
They climbed the steep mountain path and encountered a cave entrance at noon. 
Bob marked the location with stones while Alice took photographs of the cave.
Location that bob marked was far away

Inside the cave, they discovered ancient artifacts and golden coins. 
Alice carefully placed the coins in her backpack and documented everything. 
Bob found a scroll that contained instructions to reach the treasure chamber. 
They followed the instructions and reached a hidden room containing a golden chest.

After opening the chest, Alice and Bob discovered jewels and precious stones inside. 
They packed the treasures and started their journey back to the city. 
On Thursday morning, they arrived at the museum and donated the artifacts to the director. 
The museum director praised their bravery and offered them a reward.

By Friday afternoon, Alice and Bob became famous explorers. 
Journalists interviewed them about their adventure at the museum. 
The museum held a special exhibition displaying all the artifacts they found. 
Thousands of visitors came to see the treasures and learned about the adventure.

Alice and Bob decided to write a book about their experience and published it next month. 
The book became a bestseller and inspired many people to explore and discover. 
They received invitations from universities to give lectures about archaeology and exploration. 
On many occasions, they traveled to different cities and shared their story with enthusiastic audiences.

"""

# story = "Amit at 10:00 AM"

suggestions = mitti.index_and_find(story, "followed")
print(suggestions)
clause_generator = ClauseGenerator()

print("## SUGGESTIONS ARE ")
for suggestion in suggestions:
    print(clause_generator.generate_sentence(suggestion))


# document = mitti.parse(story)
# s = json.dumps(document.to_dict(), indent=4)
# ## Write s to a file
# with open("output.json", "w") as f:
#     f.write(s)
