import json
import os
from pathlib import Path
from typing import Dict, Any, List, Optional
import networkx as nx
from networkx.readwrite import json_graph

from knowledge_service.config import KNOWLEDGE_GRAPH_FILE
from knowledge_service.knowledge_graph.product_nodes import build_product_node_attrs
from knowledge_service.knowledge_graph.category_nodes import build_category_node_attrs
from knowledge_service.knowledge_graph.relationships import build_relationship_attrs
from knowledge_service.knowledge_graph.compatibility import calculate_compatibility, get_product_specs_from_graph

class KnowledgeGraph:
    def __init__(self, filepath: Optional[str | Path] = None):
        self.filepath = Path(filepath) if filepath else KNOWLEDGE_GRAPH_FILE
        self.G = nx.DiGraph()
        self.load()

    def save(self) -> None:
        """
        Serializes the NetworkX graph to a JSON file.
        """
        try:
            self.filepath.parent.mkdir(parents=True, exist_ok=True)
            data = json_graph.node_link_data(self.G)
            with open(self.filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            # Safe logging/print instead of crash
            print(f"Error saving knowledge graph: {e}")

    def load(self) -> None:
        """
        Loads the NetworkX graph from a JSON file.
        """
        if self.filepath.exists():
            try:
                with open(self.filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                self.G = json_graph.node_link_graph(data)
            except Exception as e:
                print(f"Error loading knowledge graph: {e}. Starting with an empty graph.")
                self.G = nx.DiGraph()
        else:
            self.G = nx.DiGraph()

    def add_product(self, product_id: str, name: str, brand: str, category: str, sku: Optional[str] = None) -> None:
        """
        Adds a Product node to the graph and automatically sets up BELONGS_TO category and MANUFACTURED_BY brand edges.
        """
        # Build product attributes
        attrs = build_product_node_attrs(product_id, name, brand, category, sku)
        self.G.add_node(product_id, **attrs)

        # Set up Category node and BELONGS_TO relationship
        cat_attrs = build_category_node_attrs(category)
        cat_id = cat_attrs["id"]
        if not self.G.has_node(cat_id):
            self.G.add_node(cat_id, **cat_attrs)
        self.add_relationship(product_id, cat_id, "BELONGS_TO")

        # Set up Brand node and MANUFACTURED_BY relationship
        brand_clean = brand.strip()
        brand_id = f"brand_{brand_clean.lower().replace(' ', '_')}"
        if not self.G.has_node(brand_id):
            self.G.add_node(brand_id, id=brand_id, name=brand_clean, node_type="Brand")
        self.add_relationship(product_id, brand_id, "MANUFACTURED_BY")

        self.save()

    def add_category(self, category_name: str) -> str:
        """
        Manually adds a category node. Returns the node ID.
        """
        attrs = build_category_node_attrs(category_name)
        cat_id = attrs["id"]
        if not self.G.has_node(cat_id):
            self.G.add_node(cat_id, **attrs)
            self.save()
        return cat_id

    def add_brand(self, brand_name: str) -> str:
        """
        Manually adds a brand node. Returns the node ID.
        """
        brand_clean = brand_name.strip()
        brand_id = f"brand_{brand_clean.lower().replace(' ', '_')}"
        if not self.G.has_node(brand_id):
            self.G.add_node(brand_id, id=brand_id, name=brand_clean, node_type="Brand")
            self.save()
        return brand_id

    def add_specification(self, product_id: str, spec_key: str, spec_value: str) -> str:
        """
        Adds a specification node and hooks it to the product via HAS_SPECIFICATION.
        Returns the specification node ID.
        """
        if not self.G.has_node(product_id):
            raise ValueError(f"Product '{product_id}' does not exist in the graph.")

        key_clean = spec_key.strip().lower()
        val_clean = spec_value.strip().lower()
        spec_id = f"spec_{key_clean}_{val_clean.replace(' ', '_')}"

        if not self.G.has_node(spec_id):
            self.G.add_node(
                spec_id, 
                id=spec_id, 
                key=spec_key.strip(), 
                value=spec_value.strip(), 
                node_type="Specification"
            )

        self.add_relationship(product_id, spec_id, "HAS_SPECIFICATION")
        self.save()
        return spec_id

    def add_relationship(self, source: str, target: str, relation: str, metadata: Optional[Dict[str, Any]] = None) -> None:
        """
        Adds a directed edge between source and target representing a validated relationship.
        """
        if not self.G.has_node(source):
            raise ValueError(f"Source node '{source}' does not exist in the graph.")
        if not self.G.has_node(target):
            raise ValueError(f"Target node '{target}' does not exist in the graph.")

        attrs = build_relationship_attrs(relation, metadata)
        self.G.add_edge(source, target, **attrs)
        self.save()

    def remove_product(self, product_id: str) -> None:
        """
        Removes a product node and all its incoming/outgoing edges.
        """
        if self.G.has_node(product_id):
            # We can also clean up specifications if they are orphaned, but keeping them is fine.
            self.G.remove_node(product_id)
            self.save()

    def get_product(self, product_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieves a product node's attributes and neighbors.
        """
        if not self.G.has_node(product_id):
            return None
            
        node_data = self.G.nodes[product_id]
        if node_data.get("node_type") != "Product":
            return None

        # Gather specifications and relationships
        specs = {}
        relationships = []
        for neighbor in self.G.neighbors(product_id):
            edge_data = self.G.get_edge_data(product_id, neighbor)
            relation = edge_data.get("relation")
            neighbor_data = self.G.nodes[neighbor]
            
            relationships.append({
                "target_id": neighbor,
                "target_type": neighbor_data.get("node_type"),
                "target_name": neighbor_data.get("name") or neighbor_data.get("value"),
                "relation": relation
            })

            if relation == "HAS_SPECIFICATION":
                if "key" in neighbor_data and "value" in neighbor_data:
                    specs[neighbor_data["key"]] = neighbor_data["value"]

        return {
            "id": product_id,
            "name": node_data.get("name"),
            "brand": node_data.get("brand"),
            "category": node_data.get("category"),
            "sku": node_data.get("sku"),
            "specifications": specs,
            "relationships": relationships
        }

    def get_related_products(self, product_id: str) -> List[Dict[str, Any]]:
        """
        Finds related products based on:
        - Same category
        - Same brand
        - Direct RELATED_TO relationships
        """
        related = []
        if not self.G.has_node(product_id):
            return related

        p_data = self.G.nodes[product_id]
        p_cat = p_data.get("category")
        p_brand = p_data.get("brand")

        for node, attrs in self.G.nodes(data=True):
            if node == product_id or attrs.get("node_type") != "Product":
                continue

            reasons = []
            # Check same category
            if p_cat and attrs.get("category") == p_cat:
                reasons.append("Same Category")
            # Check same brand
            if p_brand and attrs.get("brand") == p_brand:
                reasons.append("Same Brand")
            # Check direct RELATED_TO edge
            if self.G.has_edge(product_id, node):
                edge_data = self.G.get_edge_data(product_id, node)
                if edge_data.get("relation") == "RELATED_TO":
                    reasons.append("Directly Related")
            elif self.G.has_edge(node, product_id):
                edge_data = self.G.get_edge_data(node, product_id)
                if edge_data.get("relation") == "RELATED_TO":
                    reasons.append("Directly Related")

            if reasons:
                related.append({
                    "product_id": node,
                    "name": attrs.get("name"),
                    "brand": attrs.get("brand"),
                    "category": attrs.get("category"),
                    "reasons": reasons
                })
        return related

    def get_compatible_products(self, product_id: str) -> Dict[str, Any]:
        """
        Finds compatible products in the graph based on specifications and rule sets.
        """
        results = []
        if not self.G.has_node(product_id):
            return {"product_id": product_id, "compatible_products": []}

        p_data = self.G.nodes[product_id]
        p_cat = p_data.get("category")
        p_specs = get_product_specs_from_graph(self.G, product_id)

        for node, attrs in self.G.nodes(data=True):
            if node == product_id or attrs.get("node_type") != "Product":
                continue

            other_cat = attrs.get("category")
            other_specs = get_product_specs_from_graph(self.G, node)

            comp = calculate_compatibility(
                product_id, p_cat, p_specs,
                node, other_cat, other_specs
            )

            if comp.get("compatible") is True:
                results.append({
                    "product_id": node,
                    "name": attrs.get("name"),
                    "category": other_cat,
                    "score": comp["score"],
                    "reason": comp["reason"]
                })

        # Sort compatibility results by score descending
        results.sort(key=lambda x: x["score"], reverse=True)
        return {
            "product_id": product_id,
            "compatible_products": results
        }
