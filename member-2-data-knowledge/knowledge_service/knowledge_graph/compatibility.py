from typing import Dict, Any, List

def get_product_specs_from_graph(G, product_id: str) -> Dict[str, str]:
    """
    Helper to extract specifications for a product from the NetworkX graph.
    Looks for neighbors with HAS_SPECIFICATION relationship.
    """
    specs = {}
    if not G.has_node(product_id):
        return specs
        
    for neighbor in G.neighbors(product_id):
        edge_data = G.get_edge_data(product_id, neighbor)
        if edge_data and edge_data.get("relation") == "HAS_SPECIFICATION":
            node_data = G.nodes[neighbor]
            if "key" in node_data and "value" in node_data:
                specs[node_data["key"].lower().strip()] = node_data["value"].lower().strip()
    return specs

def calculate_compatibility(
    p1_id: str, p1_cat: str, p1_specs: Dict[str, str],
    p2_id: str, p2_cat: str, p2_specs: Dict[str, str]
) -> Dict[str, Any]:
    """
    Compares two products and evaluates compatibility using rules for categories:
    - Laptop + Charger
    - Phone + Charger
    - Printer + Ink Cartridge
    - Camera + Lens
    
    Returns a dict with compatibility score (0.0 to 1.0) and a reason string.
    """
    c1, c2 = p1_cat.lower().strip(), p2_cat.lower().strip()
    
    # 1. Laptop + Charger rule
    if (c1 == "laptop" and c2 == "charger") or (c1 == "charger" and c2 == "laptop"):
        laptop_specs = p1_specs if c1 == "laptop" else p2_specs
        charger_specs = p2_specs if c1 == "laptop" else p1_specs
        
        # Check required specs
        connector_l = laptop_specs.get("connector") or laptop_specs.get("connector_type")
        connector_c = charger_specs.get("connector") or charger_specs.get("connector_type")
        voltage_l = laptop_specs.get("voltage") or laptop_specs.get("required_voltage")
        voltage_c = charger_specs.get("voltage") or charger_specs.get("output_voltage")
        
        if not connector_l or not connector_c or not voltage_l or not voltage_c:
            return {
                "compatible": False,
                "score": 0.0,
                "reason": f"Required specifications (connector and voltage) are missing to evaluate Laptop/Charger compatibility. "
                          f"Laptop: connector={connector_l}, voltage={voltage_l}. "
                          f"Charger: connector={connector_c}, voltage={voltage_c}."
            }
            
        if connector_l == connector_c:
            if voltage_l == voltage_c:
                return {
                    "compatible": True,
                    "score": 1.0,
                    "reason": f"Matching connector ({connector_l}) and voltage ({voltage_l})"
                }
            else:
                # Voltage mismatch but matching connector
                return {
                    "compatible": False,
                    "score": 0.2,
                    "reason": f"Matching connector ({connector_l}) but voltage mismatch (Laptop needs {voltage_l}, Charger provides {voltage_c})"
                }
        else:
            return {
                "compatible": False,
                "score": 0.0,
                "reason": f"Connector mismatch (Laptop connector: {connector_l}, Charger connector: {connector_c})"
            }

    # 2. Phone + Charger rule
    if (c1 == "mobile" and c2 == "charger") or (c1 == "charger" and c2 == "mobile"):
        phone_specs = p1_specs if c1 == "mobile" else p2_specs
        charger_specs = p2_specs if c1 == "mobile" else p1_specs
        
        connector_p = phone_specs.get("connector") or phone_specs.get("connector_type")
        connector_c = charger_specs.get("connector") or charger_specs.get("connector_type")
        
        if not connector_p or not connector_c:
            return {
                "compatible": False,
                "score": 0.0,
                "reason": f"Required specifications (connector) are missing to evaluate Mobile/Charger compatibility. "
                          f"Mobile: connector={connector_p}. Charger: connector={connector_c}."
            }
            
        if connector_p == connector_c:
            return {
                "compatible": True,
                "score": 0.95,
                "reason": f"Matching connector type ({connector_p})"
            }
        else:
            return {
                "compatible": False,
                "score": 0.0,
                "reason": f"Connector mismatch (Mobile connector: {connector_p}, Charger connector: {connector_c})"
            }

    # 3. Printer + Ink Cartridge rule
    if (c1 == "printer" and c2 == "ink cartridge") or (c1 == "ink cartridge" and c2 == "printer"):
        printer_specs = p1_specs if c1 == "printer" else p2_specs
        cartridge_specs = p2_specs if c1 == "printer" else p1_specs
        
        # Check compatible models list or cartridge code
        compatible_printers = cartridge_specs.get("compatible_printers") or cartridge_specs.get("compatibility") or ""
        cartridge_code = cartridge_specs.get("cartridge_code") or cartridge_specs.get("model") or ""
        supported_cartridges = printer_specs.get("supported_cartridges") or printer_specs.get("cartridge_type") or ""
        printer_model = printer_specs.get("model") or printer_specs.get("printer_model") or ""
        
        if not (compatible_printers or cartridge_code or supported_cartridges or printer_model):
            return {
                "compatible": False,
                "score": 0.0,
                "reason": "Required printer model or cartridge compatibility specifications are missing."
            }
            
        # Match checks
        match_by_cartridge = cartridge_code and cartridge_code in supported_cartridges
        match_by_printer = printer_model and printer_model in compatible_printers
        
        if match_by_cartridge or match_by_printer:
            return {
                "compatible": True,
                "score": 1.0,
                "reason": f"Confirmed compatibility: cartridge {cartridge_code} matches printer supported list."
            }
        else:
            return {
                "compatible": False,
                "score": 0.0,
                "reason": f"Mismatched cartridge specifications. Printer model: {printer_model}, Cartridge compatibility: {compatible_printers}"
            }

    # 4. Camera + Lens rule
    if (c1 == "camera" and c2 == "lens") or (c1 == "lens" and c2 == "camera"):
        camera_specs = p1_specs if c1 == "camera" else p2_specs
        lens_specs = p2_specs if c1 == "camera" else p1_specs
        
        mount_cam = camera_specs.get("lens_mount") or camera_specs.get("mount")
        mount_lens = lens_specs.get("lens_mount") or lens_specs.get("mount")
        
        if not mount_cam or not mount_lens:
            return {
                "compatible": False,
                "score": 0.0,
                "reason": f"Required lens mount specifications are missing. "
                          f"Camera mount: {mount_cam}, Lens mount: {mount_lens}"
            }
            
        if mount_cam == mount_lens:
            return {
                "compatible": True,
                "score": 1.0,
                "reason": f"Matching lens mount ({mount_cam})"
            }
        else:
            return {
                "compatible": False,
                "score": 0.0,
                "reason": f"Mismatched lens mount. Camera mount: {mount_cam}, Lens mount: {mount_lens}"
            }

    # Default fallback: No explicit compatibility rule for these categories
    return {
        "compatible": False,
        "score": 0.0,
        "reason": f"No compatibility rule defined between category '{p1_cat}' and category '{p2_cat}'"
    }
