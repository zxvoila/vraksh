from plugins.mitti.MittiPlugin import MittiPlugin
from plugins.mitti.Document import Document
from pyvis.network import Network
import warnings
warnings.filterwarnings('ignore', category=FutureWarning, module='torch.jit')
warnings.simplefilter('ignore', FutureWarning)


mitti = MittiPlugin()
# story = "Ram eats fruits. Ram drinks water, Shyam eats fruits. Sita drinks juice. Sita eats dinner"
story = "Ram eats. Shyam eats. Sita Drinks. Ram drinks. Ram runs. Sita runs"
document : Document = mitti.index(story)

