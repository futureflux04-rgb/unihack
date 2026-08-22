/* ============================================================
   CatalogIQ — Expanded Mock Data (10 Categories, 10 Products)
   Realistic industrial extraction data across multiple sources
   ============================================================ */

const MOCK_PRODUCTS = [
  {
    id: 'prod-001',
    sku: 'SKU-4821',
    name: 'Industrial Motor Controller',
    category: 'Electrical',
    sourceType: 'pdf',
    sourceName: 'datasheet_mc4821.pdf',
    extractedAt: '2026-08-17T13:32:00Z',
    avgConfidence: 0.60,
    fields: [
      {
        id: 'f-001-01',
        name: 'Input Voltage Range',
        value: '380–480V AC',
        confidence: 0.42,
        status: 'pending',
        sources: [
          { doc: 'datasheet_mc4821.pdf', loc: 'Page 3, Table 2', snippet: 'Input voltage range: <mark>380–480V AC</mark> ±10% nominal', type: 'pdf' },
          { doc: 'product_specs.csv',    loc: 'Row 14, Col C',  snippet: 'InputVoltage: <mark>480VAC</mark>', type: 'csv' }
        ],
        conflict: true,
        conflictNote: 'PDF specifies a 380–480V range; CSV entry shows a single value of 480V. CSV may represent nominal only.',
        reasoning: 'Extracted from tabular data on page 3. The CSV source provides a single voltage value which may reflect nominal operating voltage rather than the full range.',
        aiSuggestion: 'accept'
      },
      {
        id: 'f-001-02',
        name: 'Rated Output Current',
        value: '25A',
        confidence: 0.91,
        status: 'pending',
        sources: [
          { doc: 'datasheet_mc4821.pdf', loc: 'Page 4, Section 3.1', snippet: 'Rated output current: <mark>25A</mark> continuous duty cycle', type: 'pdf' }
        ],
        conflict: false,
        reasoning: 'Clearly stated in the technical specifications section. Single authoritative source with unambiguous text. High confidence.',
        aiSuggestion: 'accept'
      },
      {
        id: 'f-001-03',
        name: 'Enclosure Protection',
        value: 'IP54',
        confidence: 0.53,
        status: 'pending',
        sources: [
          { doc: 'datasheet_mc4821.pdf',    loc: 'Page 1, Product Summary', snippet: 'Enclosure protection rating: <mark>IP54</mark> (dust and splash resistant)', type: 'pdf' },
          { doc: 'product_image_front.jpg', loc: 'Nameplate, bottom-right',  snippet: 'Physical label shows: <mark>IP65</mark> rating sticker', type: 'image' }
        ],
        conflict: true,
        conflictNote: 'PDF datasheet states IP54; product nameplate image shows IP65. Likely a product revision — physical label is more authoritative.',
        reasoning: 'Significant conflict between documentation and physical product. The nameplate reflects the actual manufactured unit. Recommend human verification.',
        aiSuggestion: 'review'
      },
      {
        id: 'f-001-04',
        name: 'Operating Temperature',
        value: '−10°C to +50°C',
        confidence: 0.79,
        status: 'pending',
        sources: [
          { doc: 'datasheet_mc4821.pdf', loc: 'Page 5, Environmental Specs', snippet: 'Operating temperature range: <mark>−10°C to +50°C</mark>', type: 'pdf' }
        ],
        conflict: false,
        reasoning: 'Clearly stated in dedicated environmental specifications section. Standard industrial range, consistent with product category.',
        aiSuggestion: 'accept'
      },
      {
        id: 'f-001-05',
        name: 'Communication Interface',
        value: 'Modbus RTU / CANopen',
        confidence: 0.31,
        status: 'pending',
        sources: [
          { doc: 'datasheet_mc4821.pdf', loc: 'Page 7, Options',     snippet: 'Communication interfaces available as <mark>optional add-on modules</mark>', type: 'pdf' },
          { doc: 'supplier-portal.com',  loc: 'Product page',        snippet: 'Supports <mark>Modbus RTU</mark> protocol for PLC integration', type: 'url' }
        ],
        conflict: true,
        conflictNote: 'PDF describes comms as optional modules. URL confirms Modbus RTU but makes no mention of CANopen. CANopen inclusion is unverified.',
        reasoning: 'Modbus RTU confirmed by two sources. CANopen appears to have been hallucinated or inferred from product family. Recommend editing to Modbus RTU only.',
        aiSuggestion: 'edit'
      }
    ]
  },
  {
    id: 'prod-002',
    sku: 'SKU-2934',
    name: 'High-Pressure Valve Assembly',
    category: 'Mechanical',
    sourceType: 'csv',
    sourceName: 'valve_catalog.csv',
    extractedAt: '2026-08-17T14:10:00Z',
    avgConfidence: 0.65,
    fields: [
      {
        id: 'f-002-01',
        name: 'Max Working Pressure',
        value: '2500 PSI',
        confidence: 0.94,
        status: 'pending',
        sources: [
          { doc: 'valve_catalog.csv',    loc: 'Row 67, MaxPressure', snippet: 'Max Working Pressure: <mark>2500 PSI</mark>', type: 'csv' },
          { doc: 'valve_datasheet.pdf',  loc: 'Page 2, Ratings',     snippet: 'Maximum working pressure: <mark>2500 PSI</mark> at 70°F', type: 'pdf' }
        ],
        conflict: false,
        reasoning: 'Consistent across catalog CSV and PDF datasheet. Values match exactly. Very high confidence.',
        aiSuggestion: 'accept'
      },
      {
        id: 'f-002-02',
        name: 'Body Material',
        value: '316L Stainless Steel',
        confidence: 0.58,
        status: 'pending',
        sources: [
          { doc: 'valve_catalog.csv',   loc: 'Row 67, Material', snippet: 'Body Material: <mark>316SS</mark>', type: 'csv' },
          { doc: 'valve_datasheet.pdf', loc: 'Page 1, Overview',  snippet: 'Valve body construction: <mark>316L SS</mark>', type: 'pdf' }
        ],
        conflict: false,
        reasoning: 'Both sources confirm 316L stainless steel using different abbreviations. Medium confidence because abbreviated form required interpretation.',
        aiSuggestion: 'accept'
      },
      {
        id: 'f-002-03',
        name: 'Flow Coefficient (Cv)',
        value: '4.2',
        confidence: 0.44,
        status: 'pending',
        sources: [
          { doc: 'valve_datasheet.pdf', loc: 'Page 4, Flow Data', snippet: 'Cv = <mark>4.2</mark> at full open position (water, 60°F)', type: 'pdf' }
        ],
        conflict: false,
        reasoning: 'Single source only — no cross-validation available. Confidence reduced due to sole source. Value appears physically reasonable for valve size.',
        aiSuggestion: 'review'
      }
    ]
  },
  {
    id: 'prod-003',
    sku: 'SKU-7156',
    name: 'LED Strip Lighting Module',
    category: 'Lighting',
    sourceType: 'url',
    sourceName: 'supplier-catalog.com/led7156',
    extractedAt: '2026-08-17T15:15:00Z',
    avgConfidence: 0.68,
    fields: [
      {
        id: 'f-003-01',
        name: 'Color Temperature',
        value: '4000K',
        confidence: 0.85,
        status: 'pending',
        sources: [
          { doc: 'supplier-catalog.com', loc: 'Product listing',  snippet: 'Neutral White <mark>4000K</mark> CCT, high-CRI output', type: 'url' },
          { doc: 'led_spec_sheet.pdf',   loc: 'Page 1, Photometric', snippet: 'Correlated Color Temp: <mark>4000K</mark> ±200K', type: 'pdf' }
        ],
        conflict: false,
        reasoning: 'Two independent sources confirm 4000K with matching tolerance. Strong agreement. High confidence.',
        aiSuggestion: 'accept'
      },
      {
        id: 'f-003-02',
        name: 'Luminous Flux',
        value: '1800 lm/m',
        confidence: 0.27,
        status: 'pending',
        sources: [
          { doc: 'supplier-catalog.com', loc: 'Marketing specs',    snippet: '<mark>1800lm</mark> per meter output (estimated typical)', type: 'url' },
          { doc: 'led_spec_sheet.pdf',   loc: 'Page 2, LM-80 Data', snippet: 'Luminous flux: <mark>1650 lm/m</mark> measured at 25°C per IES LM-80', type: 'pdf' }
        ],
        conflict: true,
        conflictNote: 'Supplier URL shows 1800 lm/m (marketing estimate). Certified test report shows 1650 lm/m measured. 9% discrepancy — test data is authoritative.',
        reasoning: 'Marketing copy often inflates lumen values. The LM-80 certified measurement at 25°C is the authoritative figure for catalog use. Strong edit recommendation.',
        aiSuggestion: 'edit'
      },
      {
        id: 'f-003-03',
        name: 'Ingress Protection',
        value: 'IP67',
        confidence: 0.96,
        status: 'pending',
        sources: [
          { doc: 'led_spec_sheet.pdf',   loc: 'Page 1, Ratings',  snippet: '<mark>IP67</mark> waterproof rating — dust-tight, submersible to 1m/30min', type: 'pdf' },
          { doc: 'supplier-catalog.com', loc: 'Feature highlights', snippet: 'Fully <mark>IP67</mark> waterproof — indoor/outdoor installation', type: 'url' }
        ],
        conflict: false,
        reasoning: 'Unambiguous agreement across all sources. Highest confidence field this session.',
        aiSuggestion: 'accept'
      }
    ]
  },
  {
    id: 'prod-004',
    sku: 'SKU-9023',
    name: 'Thermal Management Unit',
    category: 'Thermal',
    sourceType: 'image',
    sourceName: 'tmu9023_nameplate.jpg',
    extractedAt: '2026-08-17T16:05:00Z',
    avgConfidence: 0.52,
    fields: [
      {
        id: 'f-004-01',
        name: 'Cooling Capacity',
        value: '3.5 kW',
        confidence: 0.68,
        status: 'pending',
        sources: [
          { doc: 'tmu9023_nameplate.jpg', loc: 'Nameplate center panel', snippet: 'COOLING CAPACITY: <mark>3.5KW</mark>', type: 'image' }
        ],
        conflict: false,
        reasoning: 'Extracted via OCR from nameplate image. Text quality is good. Standard metric for this product class. No cross-source available.',
        aiSuggestion: 'accept'
      },
      {
        id: 'f-004-02',
        name: 'Refrigerant Type',
        value: 'R-410A',
        confidence: 0.35,
        status: 'pending',
        sources: [
          { doc: 'tmu9023_nameplate.jpg', loc: 'Nameplate lower section', snippet: 'REF: <mark>R41</mark>0A (partial occlusion — last chars unclear)', type: 'image' }
        ],
        conflict: false,
        reasoning: 'Text partially occluded by a sticker in the source image. OCR reads "R410A" with 65% character confidence. R-410A is the most common refrigerant in this class.',
        aiSuggestion: 'review'
      }
    ]
  },
  {
    id: 'prod-005',
    sku: 'SKU-6604',
    name: '6-Axis Collaborative Robot Arm (Cobot)',
    category: 'Robotics',
    sourceType: 'pdf',
    sourceName: 'cobot_cr6604_manual.pdf',
    extractedAt: '2026-08-17T16:45:00Z',
    avgConfidence: 0.62,
    fields: [
      {
        id: 'f-005-01',
        name: 'Payload Capacity',
        value: '5 kg',
        confidence: 0.45,
        status: 'pending',
        sources: [
          { doc: 'cobot_cr6604_manual.pdf', loc: 'Page 2, Summary', snippet: 'Rated nominal payload: <mark>5kg</mark> (7kg max with reduced speed)', type: 'pdf' },
          { doc: 'robotics_pricelist.csv',  loc: 'Row 88, Payload', snippet: 'Payload: <mark>7kg</mark>', type: 'csv' }
        ],
        conflict: true,
        conflictNote: 'Manual specifies 5kg nominal payload with 7kg peak; CSV lists 7kg without qualifiers.',
        reasoning: 'Standard industrial practice dictates listing nominal rated payload. Recommend canonical value of 5kg.',
        aiSuggestion: 'edit'
      },
      {
        id: 'f-005-02',
        name: 'Reach Radius',
        value: '900 mm',
        confidence: 0.93,
        status: 'pending',
        sources: [
          { doc: 'cobot_cr6604_manual.pdf', loc: 'Page 5, Kinematics', snippet: 'Working radius reach: <mark>900mm</mark> from base axis', type: 'pdf' }
        ],
        conflict: false,
        reasoning: 'Confirmed unambiguously in kinematic specifications diagram.',
        aiSuggestion: 'accept'
      },
      {
        id: 'f-005-03',
        name: 'Pose Repeatability',
        value: '±0.03 mm',
        confidence: 0.48,
        status: 'pending',
        sources: [
          { doc: 'cobot_cr6604_manual.pdf', loc: 'Page 6, ISO 9283 Test', snippet: 'Pose repeatability (ISO 9283): <mark>±0.03mm</mark>', type: 'pdf' },
          { doc: 'supplier_flyer.jpg',      loc: 'Infographic banner',     snippet: 'Ultra-precision accuracy: <mark>±0.01mm</mark>', type: 'image' }
        ],
        conflict: true,
        conflictNote: 'Official ISO test sheet reports ±0.03mm; marketing infographic claims ±0.01mm.',
        reasoning: 'ISO 9283 standardized laboratory report is the technical ground truth.',
        aiSuggestion: 'accept'
      }
    ]
  },
  {
    id: 'prod-006',
    sku: 'SKU-8319',
    name: 'Industrial Vibration & Ultrasound Sensor',
    category: 'Sensory',
    sourceType: 'url',
    sourceName: 'iot-sensors.io/spec/8319',
    extractedAt: '2026-08-17T17:10:00Z',
    avgConfidence: 0.74,
    fields: [
      {
        id: 'f-006-01',
        name: 'Sampling Frequency Range',
        value: '10 Hz – 10 kHz',
        confidence: 0.89,
        status: 'pending',
        sources: [
          { doc: 'iot-sensors.io/spec/8319', loc: 'Acoustic specs', snippet: 'Dynamic frequency range: <mark>10Hz to 10kHz</mark> 3-axis', type: 'url' }
        ],
        conflict: false,
        reasoning: 'Extracted directly from certified supplier specification portal.',
        aiSuggestion: 'accept'
      },
      {
        id: 'f-006-02',
        name: 'Wireless Connectivity',
        value: 'LoRaWAN + BLE 5.2',
        confidence: 0.59,
        status: 'pending',
        sources: [
          { doc: 'iot-sensors.io/spec/8319', loc: 'RF Specifications', snippet: 'Primary uplink: <mark>LoRaWAN</mark> US915/EU868. Local config via <mark>BLE 5.2</mark>', type: 'url' }
        ],
        conflict: false,
        reasoning: 'Dual protocol support verified in RF hardware section.',
        aiSuggestion: 'accept'
      }
    ]
  },
  {
    id: 'prod-007',
    sku: 'SKU-5120',
    name: 'Servo-Hydraulic Linear Actuator',
    category: 'Hydraulics',
    sourceType: 'pdf',
    sourceName: 'hydraulics_actuator_5120.pdf',
    extractedAt: '2026-08-17T17:35:00Z',
    avgConfidence: 0.58,
    fields: [
      {
        id: 'f-007-01',
        name: 'Peak Dynamic Force',
        value: '12.5 kN',
        confidence: 0.88,
        status: 'pending',
        sources: [
          { doc: 'hydraulics_actuator_5120.pdf', loc: 'Page 3, Cylinder Specs', snippet: 'Peak dynamic force output: <mark>12.5 kN</mark> at 210 bar', type: 'pdf' }
        ],
        conflict: false,
        reasoning: 'Clearly specified in hydraulic pressure tables.',
        aiSuggestion: 'accept'
      },
      {
        id: 'f-007-02',
        name: 'Seal Compound Material',
        value: 'FKM (Viton®)',
        confidence: 0.29,
        status: 'pending',
        sources: [
          { doc: 'hydraulics_actuator_5120.pdf', loc: 'Page 8, Material BOM', snippet: 'Standard seal kit: <mark>NBR</mark> (Optional: <mark>FKM</mark> for high temp)', type: 'pdf' },
          { doc: 'purchase_order_44.csv',       loc: 'Line Item 4',          snippet: 'Actuator 5120 w/ <mark>Viton Seal Kit</mark>', type: 'csv' }
        ],
        conflict: true,
        conflictNote: 'Base datasheet states NBR standard; purchase order confirms Viton/FKM custom build.',
        reasoning: 'Catalog entry must reflect ordered high-performance configuration. FKM Viton is accurate for this SKU variant.',
        aiSuggestion: 'accept'
      }
    ]
  },
  {
    id: 'prod-008',
    sku: 'SKU-1845',
    name: 'Explosion-Proof Optical Flame Detector',
    category: 'Safety',
    sourceType: 'image',
    sourceName: 'flame_detector_cert.jpg',
    extractedAt: '2026-08-17T18:00:00Z',
    avgConfidence: 0.67,
    fields: [
      {
        id: 'f-008-01',
        name: 'ATEX Hazardous Zone Rating',
        value: 'Zone 1 / 21 (Ex d IIC T4 Gb)',
        confidence: 0.47,
        status: 'pending',
        sources: [
          { doc: 'flame_detector_cert.jpg',  loc: 'Certificate stamp', snippet: 'ATEX Rating: <mark>Ex db IIC T4 Gb</mark> / Ex tb IIIC T130°C Db', type: 'image' },
          { doc: 'hazardous_catalog.csv',    loc: 'Row 119',           snippet: 'HazLoc: <mark>Zone 2</mark>', type: 'csv' }
        ],
        conflict: true,
        conflictNote: 'Certified test stamp indicates Zone 1/21; CSV incorrectly downgraded to Zone 2.',
        reasoning: 'Official ATEX certificate image is legally authoritative over spreadsheet.',
        aiSuggestion: 'accept'
      },
      {
        id: 'f-008-02',
        name: 'Detection Field of View',
        value: '90° Horizontal, 90° Vertical',
        confidence: 0.86,
        status: 'pending',
        sources: [
          { doc: 'flame_detector_cert.jpg', loc: 'Optical specs block', snippet: 'Cone of vision: <mark>90° horizontal x 90° vertical</mark>', type: 'image' }
        ],
        conflict: false,
        reasoning: 'Extracted with high optical character recognition accuracy.',
        aiSuggestion: 'accept'
      }
    ]
  },
  {
    id: 'prod-009',
    sku: 'SKU-3407',
    name: 'Bidirectional Solar Grid Inverter',
    category: 'Energy',
    sourceType: 'pdf',
    sourceName: 'solar_inverter_3407.pdf',
    extractedAt: '2026-08-17T18:20:00Z',
    avgConfidence: 0.71,
    fields: [
      {
        id: 'f-009-01',
        name: 'Max DC Input Voltage',
        value: '1100 V DC',
        confidence: 0.52,
        status: 'pending',
        sources: [
          { doc: 'solar_inverter_3407.pdf', loc: 'Page 3, Input ratings', snippet: 'Max string open-circuit voltage: <mark>1100V DC</mark>', type: 'pdf' },
          { doc: 'grid_inverters.csv',      loc: 'Row 32, MaxVDC',       snippet: 'MaxDC: <mark>1000V</mark>', type: 'csv' }
        ],
        conflict: true,
        conflictNote: 'PDF datasheet shows latest 1100V architecture; legacy CSV lists 1000V.',
        reasoning: 'Hardware revision bumped max voltage to 1100V. Datasheet reflects latest generation.',
        aiSuggestion: 'accept'
      },
      {
        id: 'f-009-02',
        name: 'Peak Conversion Efficiency',
        value: '98.8%',
        confidence: 0.90,
        status: 'pending',
        sources: [
          { doc: 'solar_inverter_3407.pdf', loc: 'Page 4, Efficiency curve', snippet: 'Max Euro efficiency: <mark>98.8%</mark> at 600VDC', type: 'pdf' }
        ],
        conflict: false,
        reasoning: 'Verified against Euro-efficiency test curve.',
        aiSuggestion: 'accept'
      }
    ]
  },
  {
    id: 'prod-010',
    sku: 'SKU-7782',
    name: 'Sanitary Membrane Filter Housing',
    category: 'Filtration',
    sourceType: 'csv',
    sourceName: 'filtration_products.csv',
    extractedAt: '2026-08-17T18:40:00Z',
    avgConfidence: 0.64,
    fields: [
      {
        id: 'f-010-01',
        name: 'Surface Finish Roughness',
        value: 'Ra ≤ 0.4 µm (Electropolished)',
        confidence: 0.38,
        status: 'pending',
        sources: [
          { doc: 'filtration_products.csv',    loc: 'Row 45, Finish',       snippet: 'Internal Finish: <mark>Ra 0.8um</mark>', type: 'csv' },
          { doc: 'sanitary_drawing_7782.pdf',  loc: 'Title Block, Note 3',  snippet: 'All product contact surfaces electropolished to <mark>Ra <= 0.4 um</mark> (15 uin)', type: 'pdf' }
        ],
        conflict: true,
        conflictNote: 'Engineering drawing specifies pharmaceutical grade Ra ≤ 0.4µm electropolish; CSV has general industrial Ra 0.8µm.',
        reasoning: 'Engineering drawing title block note is the binding manufacturing specification.',
        aiSuggestion: 'edit'
      },
      {
        id: 'f-010-02',
        name: 'Process Port Connection',
        value: '2.0" Tri-Clamp (BS 4825)',
        confidence: 0.91,
        status: 'pending',
        sources: [
          { doc: 'sanitary_drawing_7782.pdf', loc: 'Section A-A', snippet: 'Inlet/Outlet: <mark>2.0 inch Sanitary Tri-Clamp</mark> per BS 4825', type: 'pdf' }
        ],
        conflict: false,
        reasoning: 'Dimensioned callout on engineering drawing section.',
        aiSuggestion: 'accept'
      }
    ]
  }
];

/* ── Activity log seed data ────────────────────────────────── */
const SEED_ACTIVITY = [
  {
    id: 'act-seed-01',
    type: 'accept',
    icon: '✓',
    title: 'Accepted: Rated Voltage → 240V AC',
    detail: 'SKU-1102 · Power Distribution Module · Confidence: 88%',
    time: '2026-08-17T11:20:00Z',
    learnFlag: false
  },
  {
    id: 'act-seed-02',
    type: 'edit',
    icon: '✎',
    title: 'Corrected: Thread Size → M16 × 1.5',
    detail: 'SKU-3301 · Hydraulic Fitting · AI predicted "M14 × 2" — corrected to M16 × 1.5',
    time: '2026-08-17T12:05:00Z',
    learnFlag: true
  },
  {
    id: 'act-seed-03',
    type: 'reject',
    icon: '✕',
    title: 'Rejected: Certifications → CE, UL, CSA',
    detail: 'SKU-5544 · Safety Relay · CSA certification not found in any source document',
    time: '2026-08-17T12:47:00Z',
    learnFlag: false
  },
  {
    id: 'act-seed-04',
    type: 'publish',
    icon: '↑',
    title: 'Published: 6 fields auto-approved for SKU-6712',
    detail: 'Bearing Assembly — all fields ≥ 85% confidence, auto-published without review',
    time: '2026-08-17T13:15:00Z',
    learnFlag: false
  },
  {
    id: 'act-seed-05',
    type: 'learn',
    icon: '⚡',
    title: 'Active Learning: 3 corrections fed back',
    detail: 'Corrections from "Mechanical > Thread Size" category injected as few-shot examples',
    time: '2026-08-17T13:30:00Z',
    learnFlag: false
  }
];

/* ── Chat suggested questions ─────────────────────────────── */
const QA_SUGGESTIONS = [
  "🤖 What is the payload and reach radius of Cobot SKU-6604?",
  "⚡ What is the input voltage range of Motor Controller SKU-4821?",
  "💧 Which products in the catalog have IP67 or IP69K waterproof ratings?",
  "⚠️ Show me all fields with conflicts across multiple sources",
  "🛡️ What is the ATEX hazardous zone rating for the flame detector (SKU-1845)?",
  "🔋 What is the peak conversion efficiency of Solar Inverter SKU-3407?",
  "🧪 What is the internal surface finish of the Sanitary Filter Housing (SKU-7782)?",
  "⚙️ What is the peak dynamic force and seal material of Actuator SKU-5120?",
  "📡 What wireless protocols are supported by Sensor SKU-8319?",
  "🌡️ What is the cooling capacity and refrigerant for TMU-9023?",
  "🔧 What is the max working pressure and material for Valve SKU-2934?",
  "💡 What is the lumen output discrepancy on LED Module SKU-7156?",
  "📊 List the top 5 lowest-confidence fields across the catalog",
  "🏭 Which products support industrial communication protocols (Modbus, CANopen, LoRaWAN)?",
  "🔍 Compare all products in the catalog by extraction confidence score",
  "📄 Which products were extracted from image nameplates vs PDF datasheets?"
];

const REVIEWER_SUGGESTIONS = [
  "🎯 Why was the Cobot payload flagged for human review?",
  "⚡ Explain the conflict between PDF and CSV on Motor Controller voltage",
  "🧪 Should I accept or edit the Sanitary Filter surface finish roughness?",
  "🛡️ Explain the ATEX Zone 1/21 vs Zone 2 discrepancy for SKU-1845",
  "💡 Why does the LED Strip luminous flux have a 27% confidence score?",
  "⚙️ Should we approve NBR or FKM Viton seals for Actuator SKU-5120?",
  "🔧 Why is the Valve flow coefficient (Cv) marked as single-source?",
  "⚡ Explain the IP54 vs IP65 nameplate conflict on SKU-4821",
  "🔋 Why does the Solar Inverter have a 1000V vs 1100V DC conflict?",
  "📜 What did previous reviewers correct in similar mechanical/electrical fields?",
  "🪄 Which flagged fields can safely be auto-resolved with high confidence?",
  "🤖 What is the ISO 9283 pose repeatability standard used for the Cobot?",
  "📊 Summarize all human corrections logged this session for active learning",
  "👁️ Which fields have OCR character occlusion risks?"
];

/* ── RAG knowledge base (flat field index) ─────────────────── */
function buildKnowledgeBase() {
  const kb = [];
  MOCK_PRODUCTS.forEach(p => {
    p.fields.forEach(f => {
      kb.push({
        productId: p.id,
        sku: p.sku,
        productName: p.name,
        category: p.category,
        fieldId: f.id,
        fieldName: f.name,
        value: f.value,
        confidence: f.confidence,
        conflict: f.conflict,
        sources: f.sources,
        reasoning: f.reasoning
      });
    });
  });
  return kb;
}

const KNOWLEDGE_BASE = buildKnowledgeBase();
