from typing import Dict, Any, List, Optional
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from knowledge_service.knowledge_graph.graph import KnowledgeGraph

router = APIRouter(prefix="/api/graph", tags=["graph"])

# Pydantic Schemas
class ProductSpecCreate(BaseModel):
    key: str
    value: str

class ProductGraphCreate(BaseModel):
    id: str
    name: str
    brand: str
    category: str
    sku: Optional[str] = None
    specifications: Optional[List[ProductSpecCreate]] = None
    relationships: Optional[List[Dict[str, Any]]] = None

@router.post("/product", status_code=status.HTTP_201_CREATED)
def add_product_to_graph(data: ProductGraphCreate):
    """
    Adds a product node to the Knowledge Graph along with specifications and relationships.
    """
    try:
        kg = KnowledgeGraph()
        
        # 1. Add product node (auto-creates category and brand nodes + edges)
        kg.add_product(
            product_id=data.id,
            name=data.name,
            brand=data.brand,
            category=data.category,
            sku=data.sku
        )

        # 2. Add specifications
        if data.specifications:
            for spec in data.specifications:
                kg.add_specification(
                    product_id=data.id,
                    spec_key=spec.key,
                    spec_value=spec.value
                )

        # 3. Add other relationships (e.g. COMPATIBLE_WITH, RELATED_TO, etc.)
        if data.relationships:
            for rel in data.relationships:
                target_id = rel.get("target_id")
                relation_type = rel.get("relation")
                metadata = rel.get("metadata")
                
                # Verify that target node exists in the graph first
                if target_id and relation_type:
                    # If target node doesn't exist, we can add a placeholder node depending on its type
                    if not kg.G.has_node(target_id):
                        target_type = rel.get("target_type", "Product")
                        if target_type == "Product":
                            kg.G.add_node(target_id, id=target_id, name=rel.get("target_name") or target_id, node_type="Product")
                        elif target_type == "Category":
                            kg.add_category(rel.get("target_name") or target_id)
                        elif target_type == "Brand":
                            kg.add_brand(rel.get("target_name") or target_id)
                        else:
                            kg.G.add_node(target_id, id=target_id, node_type=target_type)
                            
                    kg.add_relationship(
                        source=data.id,
                        target=target_id,
                        relation=relation_type,
                        metadata=metadata
                    )

        # Retrieve the updated product representation from the graph
        product_node = kg.get_product(data.id)

        return {
            "success": True,
            "data": product_node,
            "message": f"Product '{data.id}' added to Knowledge Graph successfully"
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "success": False,
                "data": None,
                "message": f"Failed to add product to graph: {str(e)}"
            }
        )

@router.get("/product/{product_id}")
def get_graph_product(product_id: str):
    """
    Retrieves product details and immediate relationships from the Knowledge Graph.
    """
    kg = KnowledgeGraph()
    product = kg.get_product(product_id)
    if not product:
        return {
            "success": False,
            "data": None,
            "message": f"Product with ID '{product_id}' not found in Knowledge Graph"
        }
    return {
        "success": True,
        "data": product,
        "message": f"Product information retrieved for '{product_id}'"
    }

@router.get("/product/{product_id}/related")
def get_graph_product_related(product_id: str):
    """
    Retrieves all related products from the Knowledge Graph.
    """
    kg = KnowledgeGraph()
    related = kg.get_related_products(product_id)
    return {
        "success": True,
        "data": related,
        "message": f"Related products retrieved for '{product_id}'"
    }

@router.get("/product/{product_id}/compatible")
def get_graph_product_compatible(product_id: str):
    """
    Retrieves all compatible products from the Knowledge Graph using spec compatibility checking rules.
    """
    kg = KnowledgeGraph()
    result = kg.get_compatible_products(product_id)
    return {
        "success": True,
        "data": result,
        "message": f"Compatible products retrieved for '{product_id}'"
    }

@router.get("")
def get_full_graph():
    """
    Returns the entire Knowledge Graph serialized as JSON.
    """
    try:
        kg = KnowledgeGraph()
        import networkx as nx
        from networkx.readwrite import json_graph
        serialized_data = json_graph.node_link_data(kg.G)
        return {
            "success": True,
            "data": serialized_data,
            "message": "Full Knowledge Graph retrieved successfully"
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "success": False,
                "data": None,
                "message": f"Failed to retrieve Knowledge Graph: {str(e)}"
            }
        )
