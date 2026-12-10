from plugins.mitti.MittiPlugin import MittiPlugin
from plugins.mitti.Document import Document
from pyvis.network import Network


mitti = MittiPlugin()
story = "Ram eats fruits. Ram drinks water, Shyam eats fruits. Sita drinks juice"
document : Document = mitti.index(story)

## Add a root node here with which all other nodes will be connected
mitti.G.add_node("root", type="root", verb = [], adjective = [])

for sentence in document.get_sentence_list():
    for c in sentence.get_clause_list():
        verb = c.get_verb()
        doers = verb.get_doer_list()
        
        ## Get list of doers and receivers and collect them in a list
        for doer in doers:
            print(doer.to_dict())
            doer_name = doer.doers["doer"].text
            # adjective = doer.doers["doer"]["adjective"]
            verb_name = verb.verb.lemma_

            ## Add doer if it does not exists
            if doer_name not in mitti.G.nodes:
                mitti.G.add_node(doer_name, type="doer", verb = [verb_name], adjective = [])
                ## connect the new doer node to the root node
                mitti.G.add_edge("root", doer_name)
            
            ## add verb to the existing node if it does not exists
            if verb_name not in mitti.G.nodes[doer_name]["verb"]:
                mitti.G.nodes[doer_name]["verb"].append(verb_name)
            
            ## Now find all nodes in a graph G where verb is applied but there is not relationship between them
            ## do not create the self relationship with this node itself
            for node in mitti.G.nodes:
                if "verb" in mitti.G.nodes[node] and verb_name in mitti.G.nodes[node]["verb"]:
                    ## verb is there but edge is not there then create it 
                    if node != doer_name and not mitti.G.has_edge(doer_name, node):
                        print(f"creating edge between {doer_name} and {node} for verb {verb_name}")
                        mitti.G.add_edge(doer_name, node, verb = verb_name, dashes=True, arrows = "")

                    if node != doer_name and mitti.G[doer_name][node].get("verb") != verb_name:
                        print(f"creating edge between {doer_name} and {node} for verb {verb_name}")
                        mitti.G.add_edge(doer_name, node, verb = verb_name, dashes=True, arrows = "")

net = Network(notebook=False, directed=True, height="500px", width="100%")
net.from_nx(mitti.G)
net.write_html("story_graph.html")