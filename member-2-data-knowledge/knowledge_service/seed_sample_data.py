import os
from pathlib import Path
from sqlalchemy.orm import Session

from knowledge_service.database import engine, init_db, SessionLocal, Source, Product, ExtractedField, TraceabilityRecord
from knowledge_service.knowledge_graph.graph import KnowledgeGraph
from knowledge_service.ground_truth.annotation import save_ground_truth

def seed_data():
    print("Initializing Database...")
    init_db()
    
    db: Session = SessionLocal()
    
    try:
        # Clear existing data to allow fresh seed
        db.query(TraceabilityRecord).delete()
        db.query(ExtractedField).delete()
        db.query(Product).delete()
        db.query(Source).delete()
        db.commit()
        
        # 1. Create Sources
        print("Creating Sample Sources...")
        sources = [
            Source(id="SRC_PDF_01", file_name="hp_spectre_datasheet.pdf", source_type="pdf", page_count=5),
            Source(id="SRC_IMG_01", file_name="anker_charger_label.jpg", source_type="image"),
            Source(id="SRC_CSV_01", file_name="samsung_catalog.csv", source_type="csv"),
            Source(id="SRC_EXCEL_01", file_name="hp_printer_inventory.xlsx", source_type="excel"),
            Source(id="SRC_URL_01", file_name="hp_accessory_webpage.html", source_type="url", source_url="https://hp.com/accessories")
        ]
        for s in sources:
            db.add(s)
        db.commit()

        # 2. Create Products
        print("Creating Sample Products...")
        products = [
            Product(id="P001", product_name="Spectre x360", brand="HP", category="Laptop", sku="SPECTRE-13"),
            Product(id="P002", product_name="SmartCharger 65W", brand="Anker", category="Charger", sku="ANKER-C65"),
            Product(id="P003", product_name="Galaxy S24", brand="Samsung", category="Mobile", sku="GAL-S24"),
            Product(id="P004", product_name="LaserJet Pro M404", brand="HP", category="Printer", sku="HP-LJ-404"),
            Product(id="P005", product_name="LaserJet Black Ink 150A", brand="HP", category="Ink Cartridge", sku="HP-INK-150A")
        ]
        for p in products:
            db.add(p)
        db.commit()

        # 3. Create Extracted Fields (AI Extraction predictions)
        print("Creating Extracted Fields and Traceability records...")
        
        # Helper for adding extraction & traceability
        def add_field_and_trace(
            prod_id, name, val, conf, src_id, page=None, snip=None, bbox=None, loc=None, auto=False, rev=False, t_rev=1.0, t_man=5.0
        ):
            field = ExtractedField(
                product_id=prod_id,
                field_name=name,
                field_value=val,
                confidence=conf,
                source_id=src_id,
                auto_approved=auto,
                review_required=rev,
                review_time=t_rev,
                manual_time=t_man
            )
            db.add(field)
            db.commit()
            db.refresh(field)
            
            x1, y1, x2, y2 = bbox if bbox else (None, None, None, None)
            
            trace = TraceabilityRecord(
                product_id=prod_id,
                field_id=field.id,
                source_id=src_id,
                page_number=page,
                snippet=snip,
                bbox_x1=x1,
                bbox_y1=y1,
                bbox_x2=x2,
                bbox_y2=y2,
                source_location=loc
            )
            db.add(trace)
            db.commit()

        # P001 - Spectre x360
        add_field_and_trace("P001", "product_name", "Spectre x360", 0.98, "SRC_PDF_01", page=1, snip="Model: Spectre x360 Convertible", bbox=[0.1, 0.15, 0.45, 0.20], loc="page_1", auto=True, rev=False, t_rev=0.5, t_man=5.0)
        add_field_and_trace("P001", "brand", "HP", 0.99, "SRC_PDF_01", page=1, snip="HP Spectre x360 Laptop", bbox=[0.1, 0.10, 0.25, 0.14], loc="page_1", auto=True, rev=False, t_rev=0.5, t_man=5.0)
        add_field_and_trace("P001", "price", "89999", 0.92, "SRC_PDF_01", page=2, snip="MSRP: ₹89,999", bbox=[0.5, 0.45, 0.70, 0.49], loc="page_2", auto=True, rev=False, t_rev=0.8, t_man=6.0)
        # Add specifications for P001
        add_field_and_trace("P001", "connector", "USB-C", 0.95, "SRC_PDF_01", page=3, snip="Ports: 2x Thunderbolt 4 (USB-C)", bbox=[0.2, 0.60, 0.50, 0.64], loc="page_3", auto=True, rev=False, t_rev=0.5, t_man=5.0)
        add_field_and_trace("P001", "voltage", "20V", 0.90, "SRC_PDF_01", page=4, snip="Power requirements: 20V DC", bbox=[0.2, 0.80, 0.40, 0.84], loc="page_4", auto=True, rev=False, t_rev=0.6, t_man=5.0)
        
        # P002 - SmartCharger 65W
        add_field_and_trace("P002", "product_name", "SmartCharger 65W", 0.96, "SRC_IMG_01", snip="Anker SmartCharger 65W Wall Charger", bbox=[0.05, 0.10, 0.85, 0.25], loc="coordinates_[0.05,0.1,0.85,0.25]", auto=True, rev=False, t_rev=1.0, t_man=5.0)
        add_field_and_trace("P002", "brand", "Anker", 0.98, "SRC_IMG_01", snip="ANKER", bbox=[0.40, 0.02, 0.60, 0.08], loc="coordinates_[0.4,0.02,0.6,0.08]", auto=True, rev=False, t_rev=0.5, t_man=5.0)
        add_field_and_trace("P002", "connector", "USB-C", 0.95, "SRC_IMG_01", snip="Output: USB-C port", bbox=[0.10, 0.50, 0.35, 0.55], loc="coordinates_[0.1,0.5,0.35,0.55]", auto=True, rev=False, t_rev=0.7, t_man=5.0)
        add_field_and_trace("P002", "voltage", "20V", 0.91, "SRC_IMG_01", snip="Output voltage: 5V/9V/15V/20V", bbox=[0.10, 0.60, 0.55, 0.65], loc="coordinates_[0.1,0.6,0.55,0.65]", auto=True, rev=False, t_rev=1.0, t_man=5.0)

        # P003 - Galaxy S24
        add_field_and_trace("P003", "product_name", "Galaxy S24", 0.97, "SRC_CSV_01", snip="Galaxy S24,Samsung,Mobile,79999", loc="row_5_col_1", auto=True, rev=False, t_rev=0.8, t_man=5.0)
        add_field_and_trace("P003", "brand", "Samsung", 0.99, "SRC_CSV_01", snip="Samsung", loc="row_5_col_2", auto=True, rev=False, t_rev=0.5, t_man=5.0)
        # Mismatched/unreviewed price: GT price is 74999 (AI extracted 79999)
        add_field_and_trace("P003", "price", "79999", 0.85, "SRC_CSV_01", snip="79999", loc="row_5_col_4", auto=False, rev=True, t_rev=15.0, t_man=5.0)
        add_field_and_trace("P003", "connector", "USB-C", 0.94, "SRC_CSV_01", snip="USB Type-C", loc="row_5_col_5", auto=True, rev=False, t_rev=0.5, t_man=5.0)

        # P004 - LaserJet Pro M404
        add_field_and_trace("P004", "product_name", "LaserJet Pro M404", 0.95, "SRC_EXCEL_01", snip="LaserJet Pro M404 printer", loc="sheet_Inventory_cell_B12", auto=True, rev=False, t_rev=1.0, t_man=5.0)
        add_field_and_trace("P004", "brand", "HP", 0.97, "SRC_EXCEL_01", snip="HP", loc="sheet_Inventory_cell_C12", auto=True, rev=False, t_rev=0.5, t_man=5.0)
        add_field_and_trace("P004", "supported_cartridges", "150A", 0.88, "SRC_EXCEL_01", snip="Compatible Cartridge: HP 150A Black", loc="sheet_Inventory_cell_F12", auto=True, rev=False, t_rev=1.2, t_man=5.0)
        add_field_and_trace("P004", "printer_model", "HP LaserJet Pro", 0.92, "SRC_EXCEL_01", snip="HP LaserJet Pro series", loc="sheet_Inventory_cell_A12", auto=True, rev=False, t_rev=0.8, t_man=5.0)

        # P005 - LaserJet Black Ink 150A
        add_field_and_trace("P005", "product_name", "LaserJet Black Ink 150A", 0.93, "SRC_URL_01", snip="HP 150A Black LaserJet Toner Cartridge", loc="section_overview_para_2", auto=True, rev=False, t_rev=1.0, t_man=5.0)
        add_field_and_trace("P005", "brand", "HP", 0.98, "SRC_URL_01", snip="HP", loc="section_overview_para_1", auto=True, rev=False, t_rev=0.5, t_man=5.0)
        add_field_and_trace("P005", "cartridge_code", "150A", 0.95, "SRC_URL_01", snip="Toner Model Code: W1500A (150A)", loc="section_specs_para_4", auto=True, rev=False, t_rev=0.7, t_man=5.0)
        # GT compatibility matches but list in AI has slightly different format:
        add_field_and_trace("P005", "compatible_printers", "HP LaserJet Pro", 0.90, "SRC_URL_01", snip="Works with: HP LaserJet Pro M404, M404dn, M404dw", loc="section_compatibility_para_1", auto=True, rev=False, t_rev=1.0, t_man=5.0)

        print("Database seeded successfully.")

        # 4. Populate Knowledge Graph
        print("Populating Knowledge Graph...")
        
        # Clean up existing graph file
        graph_path = Path(__file__).resolve().parent.parent / "data" / "knowledge_graph.json"
        if graph_path.exists():
            os.remove(graph_path)

        kg = KnowledgeGraph(filepath=graph_path)
        
        # Add products (this automatically creates Category/Brand nodes and BELONGS_TO/MANUFACTURED_BY edges)
        kg.add_product("P001", "Spectre x360", "HP", "Laptop", "SPECTRE-13")
        kg.add_product("P002", "SmartCharger 65W", "Anker", "Charger", "ANKER-C65")
        kg.add_product("P003", "Galaxy S24", "Samsung", "Mobile", "GAL-S24")
        kg.add_product("P004", "LaserJet Pro M404", "HP", "Printer", "HP-LJ-404")
        kg.add_product("P005", "LaserJet Black Ink 150A", "HP", "Ink Cartridge", "HP-INK-150A")
        
        # Add specifications (to test compatibility)
        kg.add_specification("P001", "connector", "USB-C")
        kg.add_specification("P001", "voltage", "20V")
        
        kg.add_specification("P002", "connector", "USB-C")
        kg.add_specification("P002", "voltage", "20V")
        
        kg.add_specification("P003", "connector", "USB-C")
        
        kg.add_specification("P004", "printer_model", "HP LaserJet Pro")
        kg.add_specification("P004", "supported_cartridges", "150A")
        
        kg.add_specification("P005", "cartridge_code", "150A")
        kg.add_specification("P005", "compatible_printers", "HP LaserJet Pro")

        # Add relationships
        # Related-to references
        kg.add_relationship("P001", "P002", "RELATED_TO")
        kg.add_relationship("P004", "P005", "RELATED_TO")

        print("Knowledge Graph populated successfully.")

        # 5. Populate Ground Truth file
        print("Populating Ground Truth JSON...")
        gt_path = Path(__file__).resolve().parent / "ground_truth" / "ground_truth.json"
        
        gt_data = {
            "P001": {
                "product_id": "P001",
                "fields": {
                    "product_name": "Spectre x360",
                    "brand": "HP",
                    "price": "89999",
                    "connector": "USB-C",
                    "voltage": "20V"
                }
            },
            "P002": {
                "product_id": "P002",
                "fields": {
                    "product_name": "SmartCharger 65W",
                    "brand": "Anker",
                    "connector": "USB-C",
                    "voltage": "20V"
                }
            },
            "P003": {
                "product_id": "P003",
                "fields": {
                    "product_name": "Galaxy S24",
                    "brand": "Samsung",
                    # Ground truth has different price: 74999 (AI predicted 79999) - creates a false prediction for metrics demo!
                    "price": "74999",
                    "connector": "USB-C"
                }
            },
            "P004": {
                "product_id": "P004",
                "fields": {
                    "product_name": "LaserJet Pro M404",
                    "brand": "HP",
                    "printer_model": "HP LaserJet Pro",
                    "supported_cartridges": "150A"
                }
            },
            "P005": {
                "product_id": "P005",
                "fields": {
                    "product_name": "LaserJet Black Ink 150A",
                    "brand": "HP",
                    "cartridge_code": "150A",
                    "compatible_printers": "HP LaserJet Pro"
                }
            }
        }
        
        save_ground_truth(gt_data, gt_path)
        print("Ground Truth JSON written successfully.")
        
    finally:
        db.close()

if __name__ == "__main__":
    seed_data()
    print("All sample data initialized successfully.")
