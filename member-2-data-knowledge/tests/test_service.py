import pytest
import os
import tempfile
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from knowledge_service.database import Base, Product, Source, ExtractedField, TraceabilityRecord
from knowledge_service.traceability.source_mapper import map_source
from knowledge_service.traceability.snippet_extractor import extract_snippet
from knowledge_service.traceability.bounding_box import validate_bbox, create_bbox, normalize_bbox
from knowledge_service.traceability.location_mapper import format_pdf_location, format_csv_location
from knowledge_service.knowledge_graph.graph import KnowledgeGraph
from knowledge_service.ground_truth.annotation import load_ground_truth, save_ground_truth, add_ground_truth_product, update_ground_truth_product
from knowledge_service.ground_truth.comparison import compare_product_fields, compare_multiple_products
from knowledge_service.benchmark.accuracy import calculate_accuracy
from knowledge_service.benchmark.precision import calculate_precision
from knowledge_service.benchmark.recall import calculate_recall
from knowledge_service.benchmark.auto_approval import calculate_auto_approval_rate
from knowledge_service.benchmark.time_saved import calculate_time_saved

# Database fixtures
@pytest.fixture
def db_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    try:
        yield session
    finally:
        session.close()

# ----------------- TRACEABILITY TESTS -----------------

def test_source_mapping(db_session):
    # Test without database
    meta = map_source("price", "59999", "SRC001")
    assert meta["field_name"] == "price"
    assert meta["value"] == "59999"
    assert meta["source_id"] == "SRC001"
    assert "file_name" not in meta

    # Test with database
    src = Source(id="SRC001", file_name="catalog.pdf", source_type="pdf")
    db_session.add(src)
    db_session.commit()

    meta_db = map_source("price", "59999", "SRC001", db_session)
    assert meta_db["file_name"] == "catalog.pdf"
    assert meta_db["source_type"] == "pdf"


def test_snippet_extraction():
    text = "Product Name: ABC Laptop\nPrice: ₹59,999\nWeight: 1.5 kg"
    
    # Exact line match
    snippet = extract_snippet(text, "₹59,999")
    assert snippet == "Price: ₹59,999"

    # Fallback when not found
    fallback = extract_snippet(text, "notfound", context_chars=10)
    assert fallback == text[:10]


def test_bbox_validation():
    # Valid normalized bbox
    assert validate_bbox(0.1, 0.2, 0.4, 0.5, check_normalized=True) is True
    # Mismatched coordinates (x1 > x2)
    assert validate_bbox(0.5, 0.2, 0.4, 0.5) is False
    # Non-normalized coordinates check
    assert validate_bbox(100, 200, 450, 250, check_normalized=True) is False
    # Normalization helper
    normalized = normalize_bbox(10, 20, 30, 40, 100, 100)
    assert normalized["x1"] == 0.1
    assert normalized["y1"] == 0.2
    assert normalized["x2"] == 0.3
    assert normalized["y2"] == 0.4


# ----------------- KNOWLEDGE GRAPH TESTS -----------------

@pytest.fixture
def temp_graph_file():
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tmp:
        tmp_path = tmp.name
    yield Path(tmp_path)
    if os.path.exists(tmp_path):
        os.remove(tmp_path)

def test_add_product(temp_graph_file):
    kg = KnowledgeGraph(filepath=temp_graph_file)
    kg.add_product("P001", "MacBook Pro", "Apple", "Laptop", "MBP-123")
    
    # Verify nodes
    assert kg.G.has_node("P001")
    assert kg.G.has_node("category_laptop")
    assert kg.G.has_node("brand_apple")
    
    # Verify auto-edges
    assert kg.G.has_edge("P001", "category_laptop")
    assert kg.G.get_edge_data("P001", "category_laptop")["relation"] == "BELONGS_TO"


def test_add_relationship(temp_graph_file):
    kg = KnowledgeGraph(filepath=temp_graph_file)
    kg.add_product("P001", "MacBook Pro", "Apple", "Laptop")
    kg.add_product("P002", "USB-C Charger", "Anker", "Charger")
    
    kg.add_relationship("P001", "P002", "RELATED_TO")
    assert kg.G.has_edge("P001", "P002")
    assert kg.G.get_edge_data("P001", "P002")["relation"] == "RELATED_TO"


def test_related_products(temp_graph_file):
    kg = KnowledgeGraph(filepath=temp_graph_file)
    kg.add_product("P001", "MacBook Pro", "Apple", "Laptop")
    kg.add_product("P002", "MacBook Air", "Apple", "Laptop")
    kg.add_product("P003", "Dell XPS", "Dell", "Laptop")

    related = kg.get_related_products("P001")
    # P002 is same category and brand, P003 is same category
    related_ids = [r["product_id"] for r in related]
    assert "P002" in related_ids
    assert "P003" in related_ids


def test_compatible_products(temp_graph_file):
    kg = KnowledgeGraph(filepath=temp_graph_file)
    
    # Setup Laptop
    kg.add_product("P001", "ThinkPad T14", "Lenovo", "Laptop")
    kg.add_specification("P001", "connector", "USB-C")
    kg.add_specification("P001", "voltage", "20V")
    
    # Setup Compatible Charger
    kg.add_product("P002", "Lenovo 65W Charger", "Lenovo", "Charger")
    kg.add_specification("P002", "connector", "USB-C")
    kg.add_specification("P002", "voltage", "20V")
    
    # Setup Incompatible Charger (Voltage mismatch)
    kg.add_product("P003", "Anker Nano Phone Charger", "Anker", "Charger")
    kg.add_specification("P003", "connector", "USB-C")
    kg.add_specification("P003", "voltage", "5V")

    comp_results = kg.get_compatible_products("P001")
    compatibles = comp_results["compatible_products"]
    
    assert len(compatibles) == 1
    assert compatibles[0]["product_id"] == "P002"
    assert compatibles[0]["score"] == 1.0


# ----------------- GROUND TRUTH TESTS -----------------

@pytest.fixture
def temp_gt_file():
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tmp:
        tmp_path = tmp.name
    # Pre-seed with empty json object
    with open(tmp_path, 'w') as f:
        f.write("{}")
    yield Path(tmp_path)
    if os.path.exists(tmp_path):
        os.remove(tmp_path)

def test_ground_truth_loading(temp_gt_file):
    # Initial empty load
    data = load_ground_truth(temp_gt_file)
    assert data == {}

    # Add product
    fields = {"product_name": "ABC Product", "brand": "XYZ Brand", "price": "100"}
    add_ground_truth_product("P001", fields, temp_gt_file)

    loaded = load_ground_truth(temp_gt_file)
    assert "P001" in loaded
    assert loaded["P001"]["fields"]["product_name"] == "ABC Product"


def test_field_comparison():
    gt_fields = {"product_name": "ABC Laptop", "price": "59999", "weight": "1.5 kg"}
    ext_fields = {"product_name": "abc laptop", "price": "60000"}  # weight is missing, price mismatched, name lowercase

    results = compare_product_fields(gt_fields, ext_fields)
    
    # Check lowercase matches (normalized compare)
    name_comp = next(r for r in results if r["field"] == "product_name")
    assert name_comp["correct"] is True

    # Check mismatched price
    price_comp = next(r for r in results if r["field"] == "price")
    assert price_comp["correct"] is False

    # Check missing weight
    weight_comp = next(r for r in results if r["field"] == "weight")
    assert weight_comp["correct"] is False
    assert weight_comp["predicted"] == "[MISSING]"


# ----------------- BENCHMARK TESTS -----------------

def test_accuracy():
    assert calculate_accuracy(9, 10) == 90.0
    assert calculate_accuracy(0, 0) == 0.0


def test_precision():
    assert calculate_precision(8, 2) == 80.0
    assert calculate_precision(0, 0) == 0.0


def test_recall():
    assert calculate_recall(7, 3) == 70.0
    assert calculate_recall(0, 0) == 0.0


def test_auto_approval():
    assert calculate_auto_approval_rate(85, 100) == 85.0
    assert calculate_auto_approval_rate(0, 0) == 0.0


def test_time_saved():
    assert calculate_time_saved(100.0, 30.0) == 70.0
    assert calculate_time_saved(0.0, 10.0) == 0.0
