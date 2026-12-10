from plugins.mitti.MittiPlugin import MittiPlugin
from plugins.mitti.Document import Document
from pyvis.network import Network


mitti = MittiPlugin()
# story = "Ram eats fruits. Ram drinks water, Shyam eats fruits. Sita drinks juice. Sita eats dinner"
story = "Yesterday evening in New York City, Tom ran from Central Park to Times Square. He stopped briefly at a street vendor near 42nd Street. Finally, he reached the train station at Grand Central Terminal."
document : Document = mitti.index(story)

## Add a root node here with which all other nodes will be connected
mitti.G.add_node("root", type="root", verb = [], adjective = [])

for sentence in document.get_sentence_list():
    for c in sentence.get_clause_list():
        print(f"for clause {c.get_clause_str()}")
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

                if node == doer_name:
                    continue

                if "verb" in mitti.G.nodes[node] and verb_name in mitti.G.nodes[node]["verb"]:
                    
                    ## Now take edges between two nodes
                    edge_list = mitti.G.get_edge_data(doer_name, node) or {}

                    ## Now check if there is any edge between two nodes which has the same verb
                    has_same_verb_edge = any(edge.get("verb") == verb_name for edge in edge_list.values())

                    if not has_same_verb_edge:
                        print(f"1. creating edge between {doer_name} and {node} for verb {verb_name}")
                        mitti.G.add_edge(doer_name, node, verb = verb_name, dashes=True, arrows = "")

net = Network(notebook=False, directed=True, height="500px", width="100%")
net.from_nx(mitti.G)
skip_keys = {"from", "to", "arrows", "color", "label", "title", "width", "dashes"}

for node in net.nodes:
  # Exclude internal PyVis layout/styling keys so only your custom data shows
  details = [f"{k}: {v}" for k, v in node.items() if k not in skip_keys]

  # Include the node ID at the top, followed by its properties
  header = f"Node: {node['id']}"
  node["title"] = "\n".join([header] + details) if details else header

for edge in net.edges:
  
  # Build a tooltip from the edge's custom properties
  # (Exclude internal PyVis keys so only your data appears)
  details = [f"{k}: {v}" for k, v in edge.items() if k not in skip_keys]

  # Join with newlines (\n) for multi-line hover tooltips
  edge["title"] = "\n".join(details)


net.write_html("story_graph.html")