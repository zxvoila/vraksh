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

story = """
Ram reads books. Sita reads stories. Shyam writes letters. Priya writes poems. Amit plays cricket. Ravi plays football. Neha draws pictures. Arjun paints pictures. Ram eats apples. Sita eats mangoes. Shyam drinks water. Priya drinks milk. Amit reads poems. Ravi writes stories. Neha plants trees. Arjun waters plants. Ram is intelligent. Sita is kind. Shyam is intelligent. Priya is creative. Amit is brave. Ravi is kind. Neha is creative. Arjun is brave. Ram helps Sita. Sita helps Neha. Shyam visits Ram. Priya meets Amit. Ravi teaches Arjun. Neha gives flowers to Priya. Arjun sends a letter to Shyam.

"""
document : Document = mitti.index(story)

