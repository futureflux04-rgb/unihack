"""
Review Queue — Priority-ranked queue of catalog products and flagged extraction fields
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
from .risk_detector import compute_product_risk, detect_field_risk

# Initial Seed Products across 10 Categories
INITIAL_CATALOG = [
    {
        "id": "prod-001",
        "sku": "SKU-4821",
        "name": "Industrial Motor Controller",
        "category": "Electrical",
        "sourceType": "pdf",
        "sourceName": "datasheet_mc4821.pdf",
        "extractedAt": "2026-08-17T13:32:00Z",
        "avgConfidence": 0.60,
        "fields": [
            {
                "id": "f-001-01",
                "name": "Input Voltage Range",
                "value": "380–480V AC",
                "confidence": 0.42,
                "status": "pending",
                "sources": [
                    {"doc": "datasheet_mc4821.pdf", "loc": "Page 3, Table 2", "snippet": "Input voltage range: <mark>380–480V AC</mark> ±10% nominal", "type": "pdf"},
                    {"doc": "product_specs.csv", "loc": "Row 14, Col C", "snippet": "InputVoltage: <mark>480VAC</mark>", "type": "csv"}
                ],
                "conflict": True,
                "conflictNote": "PDF specifies a 380–480V range; CSV entry shows a single value of 480V. CSV may represent nominal only.",
                "reasoning": "Extracted from tabular data on page 3. The CSV source provides a single voltage value which may reflect nominal operating voltage rather than the full range.",
                "aiSuggestion": "accept"
            },
            {
                "id": "f-001-02",
                "name": "Rated Output Current",
                "value": "25A",
                "confidence": 0.91,
                "status": "pending",
                "sources": [
                    {"doc": "datasheet_mc4821.pdf", "loc": "Page 4, Section 3.1", "snippet": "Rated output current: <mark>25A</mark> continuous duty cycle", "type": "pdf"}
                ],
                "conflict": False,
                "reasoning": "Clearly stated in the technical specifications section. Single authoritative source with unambiguous text. High confidence.",
                "aiSuggestion": "accept"
            },
            {
                "id": "f-001-03",
                "name": "Enclosure Protection",
                "value": "IP54",
                "confidence": 0.53,
                "status": "pending",
                "sources": [
                    {"doc": "datasheet_mc4821.pdf", "loc": "Page 1, Product Summary", "snippet": "Enclosure protection rating: <mark>IP54</mark> (dust and splash resistant)", "type": "pdf"},
                    {"doc": "product_image_front.jpg", "loc": "Nameplate, bottom-right", "snippet": "Physical label shows: <mark>IP65</mark> rating sticker", "type": "image"}
                ],
                "conflict": True,
                "conflictNote": "PDF datasheet states IP54; product nameplate image shows IP65. Likely a product revision — physical label is more authoritative.",
                "reasoning": "Significant conflict between documentation and physical product. The nameplate reflects the actual manufactured unit. Recommend human verification.",
                "aiSuggestion": "review"
            },
            {
                "id": "f-001-04",
                "name": "Operating Temperature",
                "value": "−10°C to +50°C",
                "confidence": 0.79,
                "status": "pending",
                "sources": [
                    {"doc": "datasheet_mc4821.pdf", "loc": "Page 5, Environmental Specs", "snippet": "Operating temperature range: <mark>−10°C to +50°C</mark>", "type": "pdf"}
                ],
                "conflict": False,
                "reasoning": "Clearly stated in dedicated environmental specifications section. Standard industrial range, consistent with product category.",
                "aiSuggestion": "accept"
            },
            {
                "id": "f-001-05",
                "name": "Communication Interface",
                "value": "Modbus RTU / CANopen",
                "confidence": 0.31,
                "status": "pending",
                "sources": [
                    {"doc": "datasheet_mc4821.pdf", "loc": "Page 7, Options", "snippet": "Communication interfaces available as <mark>optional add-on modules</mark>", "type": "pdf"},
                    {"doc": "supplier-portal.com", "loc": "Product page", "snippet": "Supports <mark>Modbus RTU</mark> protocol for PLC integration", "type": "url"}
                ],
                "conflict": True,
                "conflictNote": "PDF describes comms as optional modules. URL confirms Modbus RTU but makes no mention of CANopen. CANopen inclusion is unverified.",
                "reasoning": "Modbus RTU confirmed by two sources. CANopen appears to have been hallucinated or inferred from product family. Recommend editing to Modbus RTU only.",
                "aiSuggestion": "edit"
            }
        ]
    },
    {
        "id": "prod-002",
        "sku": "SKU-2934",
        "name": "High-Pressure Valve Assembly",
        "category": "Mechanical",
        "sourceType": "csv",
        "sourceName": "valve_catalog.csv",
        "extractedAt": "2026-08-17T14:10:00Z",
        "avgConfidence": 0.65,
        "fields": [
            {
                "id": "f-002-01",
                "name": "Max Working Pressure",
                "value": "2500 PSI",
                "confidence": 0.94,
                "status": "pending",
                "sources": [
                    {"doc": "valve_catalog.csv", "loc": "Row 67, MaxPressure", "snippet": "Max Working Pressure: <mark>2500 PSI</mark>", "type": "csv"},
                    {"doc": "valve_datasheet.pdf", "loc": "Page 2, Ratings", "snippet": "Maximum working pressure: <mark>2500 PSI</mark> at 70°F", "type": "pdf"}
                ],
                "conflict": False,
                "reasoning": "Consistent across catalog CSV and PDF datasheet. Values match exactly. Very high confidence.",
                "aiSuggestion": "accept"
            },
            {
                "id": "f-002-02",
                "name": "Body Material",
                "value": "316L Stainless Steel",
                "confidence": 0.58,
                "status": "pending",
                "sources": [
                    {"doc": "valve_catalog.csv", "loc": "Row 67, Material", "snippet": "Body Material: <mark>316SS</mark>", "type": "csv"},
                    {"doc": "valve_datasheet.pdf", "loc": "Page 1, Overview", "snippet": "Valve body construction: <mark>316L SS</mark>", "type": "pdf"}
                ],
                "conflict": False,
                "reasoning": "Both sources confirm 316L stainless steel using different abbreviations. Medium confidence because abbreviated form required interpretation.",
                "aiSuggestion": "accept"
            },
            {
                "id": "f-002-03",
                "name": "Flow Coefficient (Cv)",
                "value": "4.2",
                "confidence": 0.44,
                "status": "pending",
                "sources": [
                    {"doc": "valve_datasheet.pdf", "loc": "Page 4, Flow Data", "snippet": "Cv = <mark>4.2</mark> at full open position (water, 60°F)", "type": "pdf"}
                ],
                "conflict": False,
                "reasoning": "Single source only — no cross-validation available. Confidence reduced due to sole source. Value appears physically reasonable for valve size.",
                "aiSuggestion": "review"
            }
        ]
    },
    {
        "id": "prod-005",
        "sku": "SKU-6604",
        "name": "6-Axis Collaborative Robot Arm (Cobot)",
        "category": "Robotics",
        "sourceType": "pdf",
        "sourceName": "cobot_cr6604_manual.pdf",
        "extractedAt": "2026-08-17T16:45:00Z",
        "avgConfidence": 0.62,
        "fields": [
            {
                "id": "f-005-01",
                "name": "Payload Capacity",
                "value": "5 kg",
                "confidence": 0.45,
                "status": "pending",
                "sources": [
                    {"doc": "cobot_cr6604_manual.pdf", "loc": "Page 2, Summary", "snippet": "Rated nominal payload: <mark>5kg</mark> (7kg max with reduced speed)", "type": "pdf"},
                    {"doc": "robotics_pricelist.csv", "loc": "Row 88, Payload", "snippet": "Payload: <mark>7kg</mark>", "type": "csv"}
                ],
                "conflict": True,
                "conflictNote": "Manual specifies 5kg nominal payload with 7kg peak; CSV lists 7kg without qualifiers.",
                "reasoning": "Standard industrial practice dictates listing nominal rated payload. Recommend canonical value of 5kg.",
                "aiSuggestion": "edit"
            },
            {
                "id": "f-005-02",
                "name": "Reach Radius",
                "value": "900 mm",
                "confidence": 0.93,
                "status": "pending",
                "sources": [
                    {"doc": "cobot_cr6604_manual.pdf", "loc": "Page 5, Kinematics", "snippet": "Working radius reach: <mark>900mm</mark> from base axis", "type": "pdf"}
                ],
                "conflict": False,
                "reasoning": "Confirmed unambiguously in kinematic specifications diagram.",
                "aiSuggestion": "accept"
            },
            {
                "id": "f-005-03",
                "name": "Pose Repeatability",
                "value": "±0.03 mm",
                "confidence": 0.48,
                "status": "pending",
                "sources": [
                    {"doc": "cobot_cr6604_manual.pdf", "loc": "Page 6, ISO 9283 Test", "snippet": "Pose repeatability (ISO 9283): <mark>±0.03mm</mark>", "type": "pdf"},
                    {"doc": "supplier_flyer.jpg", "loc": "Infographic banner", "snippet": "Ultra-precision accuracy: <mark>±0.01mm</mark>", "type": "image"}
                ],
                "conflict": True,
                "conflictNote": "Official ISO test sheet reports ±0.03mm; marketing infographic claims ±0.01mm.",
                "reasoning": "ISO 9283 standardized laboratory report is the technical ground truth.",
                "aiSuggestion": "accept"
            }
        ]
    },
    {
        "id": "prod-008",
        "sku": "SKU-1845",
        "name": "Explosion-Proof Optical Flame Detector",
        "category": "Safety",
        "sourceType": "image",
        "sourceName": "flame_detector_cert.jpg",
        "extractedAt": "2026-08-17T18:00:00Z",
        "avgConfidence": 0.67,
        "fields": [
            {
                "id": "f-008-01",
                "name": "ATEX Hazardous Zone Rating",
                "value": "Zone 1 / 21 (Ex d IIC T4 Gb)",
                "confidence": 0.47,
                "status": "pending",
                "sources": [
                    {"doc": "flame_detector_cert.jpg", "loc": "Certificate stamp", "snippet": "ATEX Rating: <mark>Ex db IIC T4 Gb</mark> / Ex tb IIIC T130°C Db", "type": "image"},
                    {"doc": "hazardous_catalog.csv", "loc": "Row 119", "snippet": "HazLoc: <mark>Zone 2</mark>", "type": "csv"}
                ],
                "conflict": True,
                "conflictNote": "Certified test stamp indicates Zone 1/21; CSV incorrectly downgraded to Zone 2.",
                "reasoning": "Official ATEX certificate image is legally authoritative over spreadsheet.",
                "aiSuggestion": "accept"
            },
            {
                "id": "f-008-02",
                "name": "Detection Field of View",
                "value": "90° Horizontal, 90° Vertical",
                "confidence": 0.86,
                "status": "pending",
                "sources": [
                    {"doc": "flame_detector_cert.jpg", "loc": "Optical specs block", "snippet": "Cone of vision: <mark>90° horizontal x 90° vertical</mark>", "type": "image"}
                ],
                "conflict": False,
                "reasoning": "Extracted with high optical character recognition accuracy.",
                "aiSuggestion": "accept"
            }
        ]
    },
    {
        "id": "prod-010",
        "sku": "SKU-7782",
        "name": "Sanitary Membrane Filter Housing",
        "category": "Filtration",
        "sourceType": "csv",
        "sourceName": "filtration_products.csv",
        "extractedAt": "2026-08-17T18:40:00Z",
        "avgConfidence": 0.64,
        "fields": [
            {
                "id": "f-010-01",
                "name": "Surface Finish Roughness",
                "value": "Ra ≤ 0.4 µm (Electropolished)",
                "confidence": 0.38,
                "status": "pending",
                "sources": [
                    {"doc": "filtration_products.csv", "loc": "Row 45, Finish", "snippet": "Internal Finish: <mark>Ra 0.8um</mark>", "type": "csv"},
                    {"doc": "sanitary_drawing_7782.pdf", "loc": "Title Block, Note 3", "snippet": "All product contact surfaces electropolished to <mark>Ra <= 0.4 um</mark> (15 uin)", "type": "pdf"}
                ],
                "conflict": True,
                "conflictNote": "Engineering drawing specifies pharmaceutical grade Ra ≤ 0.4µm electropolish; CSV has general industrial Ra 0.8µm.",
                "reasoning": "Engineering drawing title block note is the binding manufacturing specification.",
                "aiSuggestion": "edit"
            },
            {
                "id": "f-010-02",
                "name": "Process Port Connection",
                "value": "2.0\" Tri-Clamp (BS 4825)",
                "confidence": 0.91,
                "status": "pending",
                "sources": [
                    {"doc": "sanitary_drawing_7782.pdf", "loc": "Section A-A", "snippet": "Inlet/Outlet: <mark>2.0 inch Sanitary Tri-Clamp</mark> per BS 4825", "type": "pdf"}
                ],
                "conflict": False,
                "reasoning": "Dimensioned callout on engineering drawing section.",
                "aiSuggestion": "accept"
            }
        ]
    }
]

class ReviewQueueManager:
    def __init__(self):
        self.catalog = {p["id"]: p for p in INITIAL_CATALOG}
        self.decisions: Dict[str, Dict[str, Any]] = {}

    def get_all_products(self, filter_type: str = "all", search: str = "") -> List[Dict[str, Any]]:
        results = []
        search_lower = search.lower().strip()

        for p in self.catalog.values():
            risk_info = compute_product_risk(p)
            
            pending_count = sum(1 for f in p["fields"] if f["id"] not in self.decisions)
            total_fields = len(p["fields"])
            is_done = pending_count == 0

            # Match search
            if search_lower:
                match = (
                    search_lower in p["name"].lower() or
                    search_lower in p["sku"].lower() or
                    search_lower in p["category"].lower()
                )
                if not match:
                    continue

            # Match filter
            if filter_type == "critical" and risk_info["high_risk_fields"] == 0:
                continue
            elif filter_type == "conflicts" and risk_info["conflicted_fields"] == 0:
                continue
            elif filter_type == "done" and not is_done:
                continue

            results.append({
                **p,
                "risk": risk_info,
                "pendingCount": pending_count,
                "totalFields": total_fields,
                "isDone": is_done
            })

        # Sort priority: high risk first, then lowest confidence
        results.sort(key=lambda x: (not x["isDone"], x["risk"]["high_risk_fields"], -x["avgConfidence"]), reverse=True)
        return results

    def get_product(self, product_id: str) -> Optional[Dict[str, Any]]:
        product = self.catalog.get(product_id)
        if not product:
            return None
        
        # Attach dynamic decision states to fields
        fields_with_state = []
        for f in product["fields"]:
            dec = self.decisions.get(f["id"])
            fields_with_state.append({
                **f,
                "decision": dec,
                "risk": detect_field_risk(f, product.get("category", ""))
            })
        
        return {
            **product,
            "fields": fields_with_state,
            "risk": compute_product_risk(product)
        }

    def find_product_by_field_id(self, field_id: str) -> Optional[Dict[str, Any]]:
        for p in self.catalog.values():
            if any(f["id"] == field_id for f in p["fields"]):
                return p
        return None

review_queue = ReviewQueueManager()
