

from email import header
from platform import node
from pyvis.network import Network

import networkx as nx

from plugins.mitti import Verb
from ..Document import Document
from ..VerbDoer import VerbDoer
from ..Verb import Verb


class KnowledgeGraph:

    def __init__(self):
        self.G = nx.DiGraph()

    def add_document(self, document: Document):

        for sentence in document.get_sentence_list():
            for c in sentence.get_clause_list():
                print(f"for clause {c.get_clause_str()}")
                verb = c.get_verb()
                self.add_doer_to_kb(verb)
                


    def add_doer_to_kb(self, verb : Verb):
        doers = verb.get_doer_list()
                
        ## Get list of doers and receivers and collect them in a list
        for doer in doers:
            print(doer.to_dict())
            doer_name = doer.doers["doer"].text
            # adjective = doer.doers["doer"]["adjective"]
            verb_name = verb.verb.lemma_
        
            ## Add doer if it does not exists
            if doer_name not in self.G.nodes:
                self.G.add_node(doer_name, type="doer", verb = [verb_name], adjective = [])
                ## connect the new doer node to the root node
                self.G.add_edge("root", doer_name)
                    
            ## add verb to the existing node if it does not exists
            if verb_name not in self.G.nodes[doer_name]["verb"]:
                self.G.nodes[doer_name]["verb"].append(verb_name)
                    
            ## Now find all nodes in a graph G where verb is applied but there is not relationship between them
            ## do not create the self relationship with this node itself
            for node in self.G.nodes:
        
                if node == doer_name:
                    continue
        
                if "verb" in self.G.nodes[node] and verb_name in self.G.nodes[node]["verb"]:
                            
                    ## Now take edges between two nodes
                    edge_list = self.G.get_edge_data(doer_name, node) or {}
        
                    ## Now check if there is any edge between two nodes which has the same verb
                    has_same_verb_edge = any(edge.get("verb") == verb_name for edge in edge_list.values())
        
                    if not has_same_verb_edge:
                        print(f"1. creating edge between {doer_name} and {node} for verb {verb_name}")
                        self.G.add_edge(doer_name, node, verb = verb_name, dashes=True, arrows = "")
        



    def print(self):
        net = Network(notebook=False, directed=True, height="500px", width="100%")
        net.from_nx(self.G)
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