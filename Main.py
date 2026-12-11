from plugins.mitti.MittiPlugin import MittiPlugin
from plugins.mitti.Document import Document
from pyvis.network import Network
import warnings
warnings.filterwarnings('ignore', category=FutureWarning, module='torch.jit')
warnings.simplefilter('ignore', FutureWarning)


mitti = MittiPlugin()
# story = "Ram eats fruits. Ram drinks water, Shyam eats fruits. Sita drinks juice. Sita eats dinner"
# story = "Ram eats fruits. Shyam eats dinner. Sita Drinks juice. Ram drinks juice. Ram runs. Sita runs. Amit learns books. Ram learns"
story = "Ram eats fruits. Shyam eats dinner. Ram is intelligent. Shyam is intelligent. Geeta is intelligent"
document : Document = mitti.index(story)

