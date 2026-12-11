

from email import header
from itertools import chain
from platform import node
from pyvis.network import Network

import networkx as nx
from zmq import has

from ..Document import Document
from ..VerbDoer import VerbDoer
from ..Verb import Verb


class KnowledgeGraph:

    def __init__(self):
        self.G = nx.MultiDiGraph()

        ## Add a node with name root
        self.G.add_node("root", type="root")

    def add_document(self, document: Document):

        for sentence in document.get_sentence_list():
            for c in sentence.get_clause_list():
                print(f"for clause {c.get_clause_str()}")
                verb = c.get_verb()
                self.add_noun_to_kb(verb)
                

    def add_noun_to_kb(self, verb : Verb):

        is_verb_aux = verb.is_aux_verb()
        doers = verb.get_doer_list()
        receivers = verb.get_receiver_list()
        nouns = doers + receivers

                
        ## Get list of doers and receivers and collect them in a list
        for noun in nouns:
            print(noun.to_dict())

            ## Get the list of adjectives associated with this doer or receiver where type is acomp
            if hasattr(noun, "doer") and noun.doer is not None:
                noun_acomp_adjective_list = [adj for adj in noun.doer["adjective_list"] if adj["type"] == "acomp"]
                is_doer = True
            else:
                noun_acomp_adjective_list = [adj for adj in noun.receiver["adjective_list"] if adj["type"] == "acomp"]
                is_receiver = True

            ## Get the list of adjectives associated with this doer or receiver where type is amod
            if hasattr(noun, "doer") and noun.doer is not None:
                noun_amod_adjective_list = [adj for adj in noun.doer["adjective_list"] if adj["type"] == "amod"]
                is_doer = True
            else:
                noun_amod_adjective_list = [adj for adj in noun.receiver["adjective_list"] if adj["type"] == "amod"]
                is_receiver = True

            noun_name = noun.doer["doer"].text if hasattr(noun, "doer") and noun.doer is not None else noun.receiver["receiver"].text
            # adjective = doer.doer["doer"]["adjective"]
            verb_name = verb.verb.lemma_
        
            ## Add doer to the kb if it does not exists
            if noun_name not in self.G.nodes:
                self.G.add_node(noun_name, type="doer" if hasattr(noun, "doer") and noun.doer is not None else "receiver", verb = [verb_name] if not is_verb_aux else [])

            ## Check if verb is aux 
            if noun_acomp_adjective_list:

                ## Get adjective of this doer where type is acomp
                for adj in noun_acomp_adjective_list:
                    adj_name = adj["text"]
                    if adj_name not in self.G.nodes:
                        self.G.add_node(adj_name, type="group")

                    ## Add edge if it does not exists
                    if not self.G.has_edge(noun_name, adj_name):
                        self.G.add_edge(adj_name, noun_name, rel_name="hierarchy")

                    ## Add this adjective node to root node 
                    if not self.G.has_edge("root", adj_name):
                        self.G.add_edge("root", adj_name, rel_name="hierarchy")
                

                ## Remove any edge from noun_name to root Node 
                if self.G.has_edge("root", noun_name):

                    key = [
                        key for key, attributes in self.G["root"][noun_name].items()
                            if attributes.get("rel_name") == "hierarchy"
                    ]

                    for k in key:
                        self.G.remove_edge("root", noun_name, key = k)

            else:
                ## Check if this noun_name has any relationship with any node
                if not self.get_any_edge(noun_name):
                    self.G.add_edge("root", noun_name, rel_name="hierarchy")

            ## add verb to the doer node if it does not exists already
            if verb_name not in self.G.nodes[noun_name]["verb"] and not is_verb_aux:
                self.G.nodes[noun_name]["verb"].append(verb_name)


            if not is_verb_aux:
                ## Now find all nodes in a graph G where verb is applied but there is not relationship between them
                ## do not create the self relationship with this node itself
                for node in self.G.nodes:

                    ## Ignore the current doer node itself and any node of different type
                    if node == noun_name or self.G.nodes[node].get("type") != self.G.nodes[noun_name].get("type"):
                        continue

                    ## Check is verb is present in a node and verb_name is present in that verb
                    if "verb" in self.G.nodes[node] and verb_name in self.G.nodes[node]["verb"]:
                            
                        ## Now take edges between two nodes
                        edge_list = self.get_similarity_edges(noun_name, node)
        
                        ## Now check if there is any edge between two nodes which has the same verb
                        has_same_verb_edge = any(edge.get("verb") == verb_name for edge in edge_list.values())
        
                        if not has_same_verb_edge:
                            print(f"1. creating edge between {noun_name} and {node} for verb {verb_name}")
                            self.G.add_edge(noun_name, node, verb = verb_name, dashes=True, arrows = "", rel_name = "similarity")


    def get_similarity_edges(self, node1, node2):

        ## any edge between node1 and node2 or node 2 to node 1
        edge_list = self.G.get_edge_data(node1, node2) or {}
        edge_list.update(self.G.get_edge_data(node2, node1) or {})
        return edge_list

    def get_any_edge(self, node, type = "hierarchy"):
        
        matching_edges = []

        # Combine edges going out from `node` and edges coming into `node`
        all_edges = chain(
            self.G.out_edges(node, keys=True, data=True),
            self.G.in_edges(node, keys=True, data=True),
        )

        for u, v, key, attrs in all_edges:
            if attrs.get("rel_name") == type:
                matching_edges.append((u, v, key, attrs))
        
        return matching_edges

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