

from email import header
from platform import node
from pyvis.network import Network

import networkx as nx
from zmq import has

from ..Document import Document
from ..VerbDoer import VerbDoer
from ..Verb import Verb


class KnowledgeGraph:

    def __init__(self):
        self.G = nx.MultiGraph()

        ## Add a node with name root
        self.G.add_node("root", type="root")

    def add_document(self, document: Document):

        for sentence in document.get_sentence_list():
            for c in sentence.get_clause_list():
                print(f"for clause {c.get_clause_str()}")
                verb = c.get_verb()
                self.add_doer_to_kb(verb)
                self.add_receiver_to_kb(verb)
                


    def add_doer_to_kb(self, verb : Verb):
        doers = verb.get_doer_list()
                
        ## Get list of doers and receivers and collect them in a list
        for doer in doers:
            print(doer.to_dict())
            doer_name = doer.doer["doer"].text
            # adjective = doer.doer["doer"]["adjective"]
            verb_name = verb.verb.lemma_
        
            ## Add doer to the kb if it does not exists
            if doer_name not in self.G.nodes:
                self.G.add_node(doer_name, type="doer", verb = [verb_name])
                
                ## connect the new doer node to the root node
                self.G.add_edge("root", doer_name , rel_name = "hierarchy")
                    
            ## add verb to the doer node if it does not exists already
            if verb_name not in self.G.nodes[doer_name]["verb"]:
                self.G.nodes[doer_name]["verb"].append(verb_name)
                    
            ## Now find all nodes in a graph G where verb is applied but there is not relationship between them
            ## do not create the self relationship with this node itself
            for node in self.G.nodes:

                ## Ignore the current doer node itself
                if node == doer_name:
                    continue

                ## Check is verb is present in a node and verb_name is present in that verb
                if "verb" in self.G.nodes[node] and verb_name in self.G.nodes[node]["verb"]:
                            
                    ## Now take edges between two nodes
                    edge_list = self.G.get_edge_data(doer_name, node) or {}
        
                    ## Now check if there is any edge between two nodes which has the same verb
                    has_same_verb_edge = any(edge.get("verb") == verb_name for edge in edge_list.values())
        
                    if not has_same_verb_edge:
                        print(f"1. creating edge between {doer_name} and {node} for verb {verb_name}")
                        self.G.add_edge(doer_name, node, verb = verb_name, dashes=True, arrows = "", rel_name = "similarity")


            
    def add_receiver_to_kb(self, verb : Verb):
        receivers = verb.get_receiver_list()
                
        ## Get list of receiver and receivers and collect them in a list
        for receiver in receivers:
            print(receiver.to_dict())
            receiver_name = receiver.receiver["receiver"].text
            # adjective = receiver.receiver["receiver"]["adjective"]
            verb_name = verb.verb.lemma_
        
            ## Add receiver to the kb if it does not exists
            if receiver_name not in self.G.nodes:
                self.G.add_node(receiver_name, type="receiver", verb = [verb_name])
                
                ## connect the new receiver node to the root node
                self.G.add_edge("root", receiver_name , rel_name = "hierarchy")
                    
            ## add verb to the receiver node if it does not exists already
            if verb_name not in self.G.nodes[receiver_name]["verb"]:
                self.G.nodes[receiver_name]["verb"].append(verb_name)
                    
            ## Now find all nodes in a graph G where verb is applied but there is not relationship between them
            ## do not create the self relationship with this node itself
            for node in self.G.nodes:

                ## Ignore the current doer node itself
                if node == receiver_name:
                    continue

                ## Check is verb is present in a node and verb_name is present in that verb
                if "verb" in self.G.nodes[node] and verb_name in self.G.nodes[node]["verb"]:
                            
                    ## Now take similarity edges between two nodes
                    edge_list = self.G.get_edge_data(receiver_name, node) or {}

                    ## Now check if there is any similarity edge between two nodes which has the same verb

                    has_same_verb_edge = any(edge.get("verb") == verb_name for edge in edge_list.values())
        
                    if not has_same_verb_edge:
                        print(f"1. creating edge between {receiver_name} and {node} for verb {verb_name}")
                        self.G.add_edge(receiver_name, node, verb = verb_name, dashes=True, arrows = "", rel_name = "similarity")
        



    def print(self):
        net = Network(
                notebook=False, 
                directed=True, 
                height="500px", 
                width="100%", 
                neighborhood_highlight = True
            )
        
        net.from_nx(self.G)
        skip_keys = {"from", "to", "arrows", "color", "label", "title", "width", "dashes"}
        
        for node in net.nodes:
            if node["id"] == "root":
                node["color"] = "blue"

            # Exclude internal PyVis layout/styling keys so only your custom data shows
            details = [f"{k}: {v}" for k, v in node.items() if k not in skip_keys]
        
            # Include the node ID at the top, followed by its properties
            header = f"Node: {node['id']}"
            node["title"] = "\n".join([header] + details) if details else header
        
        for edge in net.edges:
            if edge.get("rel_name") == "similarity":
                edge["color"] = "green"
            else:
                edge["color"] = "orange"

            details = [
                f"{k}: {v}" for k, v in edge.items()
                if k not in skip_keys
            ]

            edge["title"] = "\n".join(details)

        net.show_buttons(filter_=["physics"])
        net.write_html("story_graph.html")