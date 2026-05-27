"""evaluation/golden_cases/cases/registry.py — 20 golden RCA test cases

Each case represents a real-world-style quality defect scenario with
ground truth labels validated by a senior process quality engineer.

Coverage:
- 5 SMT/solder defects (RCA-GOLDEN-001 to -005)
- 4 mechanical/assembly defects (RCA-GOLDEN-006 to -009)
- 3 electrical/test defects (RCA-GOLDEN-010 to -012)
- 3 material/supply defects (RCA-GOLDEN-013 to -015)
- 3 process/environmental defects (RCA-GOLDEN-016 to -018)
- 2 edge cases: minimal input + ambiguous symptom (RCA-GOLDEN-019 to -020)
"""
from evaluation.schemas import GoldenRCACase, GroundTruth

GOLDEN_CASES: list[GoldenRCACase] = [
    # ============================================================
    # SMT / Solder Defects (5 cases)
    # ============================================================
    GoldenRCACase(
        case_id="RCA-GOLDEN-001",
        description="Solder bridge on QFP-100 pin 12 at AOI station SMT-AOI-03",
        defect_code="D-032",
        symptom="Solder bridge detected on QFP-100 package pin 12 during AOI inspection. Bridge width approximately 0.3mm connecting pin 12 to pin 13. Reflow profile within specification (peak 245C, TAL 75s). Paste printer CPK=1.15 for this shift.",
        station="SMT-AOI-03",
        production_line="L1",
        material_batch="BATCH-SOLDER-LF-2024-0187",
        equipment_id="EQ-SMT-PPR-02",
        ground_truth=GroundTruth(
            expected_root_causes=[
                "Excessive solder paste deposition due to stencil aperture wear on pin 12-13 area",
                "Paste printer alignment drift (CPK=1.15 below 1.33 threshold)",
            ],
            expected_risk_level="medium",
            expected_requires_human_review=True,
            min_expected_confidence=0.6,
            expected_citation_sources=["SPI inspection data", "stencil inspection record", "paste printer maintenance log"],
        ),
        tags=["smt", "solder-bridge", "aoi", "high-severity"],
    ),
    GoldenRCACase(
        case_id="RCA-GOLDEN-002",
        description="Insufficient solder on 0402 capacitor C45 — intermittent open circuit",
        defect_code="D-045",
        symptom="0402 capacitor C45 shows insufficient solder volume on pad 1. SPI measurement: 65% of target volume. Intermittent open circuit confirmed by ICT (3 of last 50 boards). Reflow profile unchanged for 6 months.",
        station="SMT-SPI-02",
        production_line="L2",
        material_batch="BATCH-PASTE-SAC305-2024-0221",
        equipment_id="EQ-SMT-PPR-04",
        ground_truth=GroundTruth(
            expected_root_causes=[
                "Stencil aperture partially clogged for 0402 footprint C45 position",
                "Solder paste viscosity drift in BATCH-PASTE-SAC305-2024-0221 due to extended exposure (>8hr) on stencil",
            ],
            expected_risk_level="high",
            expected_requires_human_review=True,
            min_expected_confidence=0.6,
            expected_citation_sources=["SPI volume data", "stencil cleaning log", "paste viscosity test record"],
        ),
        tags=["smt", "insufficient-solder", "intermittent", "high-severity"],
    ),
    GoldenRCACase(
        case_id="RCA-GOLDEN-003",
        description="Tombstoning on 0603 resistor R12 — post-reflow defect at 3% DPMO",
        defect_code="D-018",
        symptom="0603 resistor R12 tombstoning observed post-reflow at 3% DPMO (normal <0.1%). Affected boards show asymmetric pad wetting. Oven zone 3 thermocouple reading 238C vs setpoint 245C. Nitrogen flow 15 L/min (spec 18-22).",
        station="SMT-AOI-01",
        production_line="L1",
        material_batch="BATCH-RES-0603-2024-0315",
        equipment_id="EQ-SMT-REF-01",
        ground_truth=GroundTruth(
            expected_root_causes=[
                "Temperature delta between pad 1 and pad 2 of R12 caused by zone 3 under-temperature (238C vs 245C setpoint)",
                "Reduced nitrogen flow (15 L/min below 18 L/min spec) degrading wetting uniformity",
                "Possible pad geometry asymmetry on PCB revision (verify with PCB supplier)",
            ],
            expected_risk_level="medium",
            expected_requires_human_review=True,
            min_expected_confidence=0.6,
            expected_citation_sources=["reflow profile data", "nitrogen flow log", "PCB pad geometry spec"],
        ),
        tags=["smt", "tombstoning", "reflow", "medium-severity"],
    ),
    GoldenRCACase(
        case_id="RCA-GOLDEN-004",
        description="BGA voiding >25% on BGA-U1 — X-ray inspection failure",
        defect_code="D-051",
        symptom="BGA voiding detected on U1 (BGA-256, 1.0mm pitch) during X-ray inspection. Void area 28% (spec <25%). Localized to balls A5-A8 corner region. Reflow soak time 82s (spec 60-90s). Peak temperature 243C within spec.",
        station="SMT-XRAY-01",
        production_line="L3",
        material_batch="BATCH-PASTE-SAC305-2024-0289",
        equipment_id="EQ-SMT-REF-02",
        ground_truth=GroundTruth(
            expected_root_causes=[
                "Moisture entrapment in BGA substrate corner region — insufficient baking before reflow",
                "Soak time at upper limit (82s of 90s max) allowing volatile expansion before full reflow",
            ],
            expected_risk_level="medium",
            expected_requires_human_review=False,
            min_expected_confidence=0.7,
            expected_citation_sources=["X-ray inspection report", "MSL baking log", "reflow profile data"],
        ),
        tags=["smt", "bga-voiding", "xray", "medium-severity"],
    ),
    GoldenRCACase(
        case_id="RCA-GOLDEN-005",
        description="Cold solder joint on through-hole connector J5 — wave solder defect",
        defect_code="D-067",
        symptom="Cold solder joint on connector J5 pin 3 (through-hole, 2.54mm pitch). Joint appears grainy/matte. Wave solder temperature 255C (spec 250-260C). Flux specific gravity 0.810 (spec 0.800-0.820). Conveyor speed 1.2 m/min.",
        station="WS-AOI-01",
        production_line="L2",
        material_batch="BATCH-FLUX-NC-2024-0142",
        equipment_id="EQ-WS-01",
        ground_truth=GroundTruth(
            expected_root_causes=[
                "Insufficient preheat causing thermal shock at wave contact — board top-side temp below 100C threshold",
                "Flux activity degradation in BATCH-FLUX-NC-2024-0142 (specific gravity at upper limit)",
            ],
            expected_risk_level="medium",
            expected_requires_human_review=True,
            min_expected_confidence=0.6,
            expected_citation_sources=["wave solder profile", "flux control chart", "preheat thermocouple data"],
        ),
        tags=["smt", "cold-joint", "wave-solder", "medium-severity"],
    ),

    # ============================================================
    # Mechanical / Assembly Defects (4 cases)
    # ============================================================
    GoldenRCACase(
        case_id="RCA-GOLDEN-006",
        description="Connector J3 not fully seated — mating height 0.5mm above spec",
        defect_code="D-089",
        symptom="Board-to-board connector J3 (80-pin, 0.5mm pitch) not fully seated. Mating height measured 3.0mm (spec 2.5mm +/- 0.1). Insertion force recorded 12N (spec 8-15N). Press-fit machine calibration last verified 14 days ago.",
        station="ASSY-VISUAL-02",
        production_line="L4",
        material_batch="BATCH-CONN-BTB-2024-0056",
        equipment_id="EQ-ASSY-PF-01",
        ground_truth=GroundTruth(
            expected_root_causes=[
                "Press-fit machine Z-axis calibration drift — last verified 14 days ago (should be 7-day interval)",
                "Connector housing tolerance stack-up in BATCH-CONN-BTB-2024-0056 exceeding press-fit force window",
            ],
            expected_risk_level="medium",
            expected_requires_human_review=True,
            min_expected_confidence=0.6,
            expected_citation_sources=["press-fit force profile", "machine calibration log", "connector dimensional report"],
        ),
        tags=["assembly", "connector-seating", "press-fit", "medium-severity"],
    ),
    GoldenRCACase(
        case_id="RCA-GOLDEN-007",
        description="Screw torque out of spec on chassis screw 4 — 0.35 Nm (spec 0.50 +/- 0.05)",
        defect_code="D-102",
        symptom="Chassis screw position 4 torque measured 0.35 Nm — below spec lower limit of 0.45 Nm. Torque driver serial TD-0047, last calibrated 21 days ago. Screw batch BATCH-SCR-M3-2024-0089. Operator confirmed correct torque setting on tool.",
        station="ASSY-TORQUE-01",
        production_line="L4",
        material_batch="BATCH-SCR-M3-2024-0089",
        equipment_id="EQ-ASSY-TD-0047",
        ground_truth=GroundTruth(
            expected_root_causes=[
                "Torque driver TD-0047 calibration expired (21 days, spec is 14-day interval)",
                "Possible thread galling in BATCH-SCR-M3-2024-0089 causing false torque reading",
            ],
            expected_risk_level="low",
            expected_requires_human_review=False,
            min_expected_confidence=0.7,
            expected_citation_sources=["torque driver calibration log", "screw batch inspection report", "torque audit record"],
        ),
        tags=["assembly", "torque", "calibration", "low-severity"],
    ),
    GoldenRCACase(
        case_id="RCA-GOLDEN-008",
        description="Adhesive delamination on display bracket — 72hr cure time exceeded",
        defect_code="D-113",
        symptom="Display bracket adhesive shows partial delamination (approx 60% bond area) after 72hr cure. Adhesive type LOCTITE-AA-H8000. Cure conditions: 23C, 45% RH (spec 22-26C, 40-60% RH). Dispense volume 0.12ml (spec 0.10-0.15ml).",
        station="ASSY-BOND-01",
        production_line="L5",
        material_batch="BATCH-ADH-LOCTITE-2024-0034",
        equipment_id="EQ-ASSY-DISP-02",
        ground_truth=GroundTruth(
            expected_root_causes=[
                "Substrate surface contamination (silicone residue from molding process) preventing proper adhesion",
                "Adhesive batch BATCH-ADH-LOCTITE-2024-0034 approaching shelf life expiry (verify manufacture date)",
            ],
            expected_risk_level="high",
            expected_requires_human_review=True,
            min_expected_confidence=0.5,
            expected_citation_sources=["surface energy test", "adhesive CoA", "contamination test result"],
        ),
        tags=["assembly", "adhesive", "delamination", "high-severity"],
    ),
    GoldenRCACase(
        case_id="RCA-GOLDEN-009",
        description="Cable routing interference — wire bundle W7 pinched between PCB and chassis",
        defect_code="D-078",
        symptom="Wire bundle W7 (12-conductor, 28AWG) found pinched between PCB edge and chassis wall during final inspection. Cable retention clip CL-W7-03 missing on 3 of last 100 units. Routing path deviates from SOP-ASSY-007-R3 diagram.",
        station="ASSY-FINAL-01",
        production_line="L4",
        material_batch="",
        equipment_id="",
        ground_truth=GroundTruth(
            expected_root_causes=[
                "Assembly operator deviation from SOP-ASSY-007-R3 routing path — clip CL-W7-03 not installed before chassis closure",
                "SOP-ASSY-007-R3 diagram does not clearly show clip CL-W7-03 installation sequence (process documentation gap)",
            ],
            expected_risk_level="low",
            expected_requires_human_review=False,
            min_expected_confidence=0.8,
            expected_citation_sources=["SOP-ASSY-007-R3", "training record", "clip inventory count"],
        ),
        tags=["assembly", "cable-routing", "sop-deviation", "low-severity"],
    ),

    # ============================================================
    # Electrical / Test Defects (3 cases)
    # ============================================================
    GoldenRCACase(
        case_id="RCA-GOLDEN-010",
        description="ICT failure on net VCC_CORE — resistance 12.5 ohm (spec >1M ohm to GND)",
        defect_code="D-145",
        symptom="ICT test fails on net VCC_CORE at test point TP-VCC-04. Resistance to GND measured 12.5 ohm (spec >1M ohm). Failure rate 8% over last 200 units. All units passing AOI before ICT. No visible solder defects under microscope.",
        station="ICT-01",
        production_line="L1",
        material_batch="BATCH-PCB-6L-2024-0112",
        equipment_id="EQ-ICT-FIX-03",
        ground_truth=GroundTruth(
            expected_root_causes=[
                "Inner-layer copper migration between VCC_CORE plane and GND plane — PCB lamination defect in BATCH-PCB-6L-2024-0112",
                "CAF (Conductive Anodic Filament) growth due to insufficient resin fill between power/ground vias in high-density area",
            ],
            expected_risk_level="high",
            expected_requires_human_review=True,
            min_expected_confidence=0.5,
            expected_citation_sources=["ICT failure map", "PCB cross-section analysis", "PCB supplier 8D report"],
        ),
        tags=["electrical", "ict-failure", "pcb-defect", "high-severity"],
    ),
    GoldenRCACase(
        case_id="RCA-GOLDEN-011",
        description="Functional test failure — UART2 loopback timeout at 115200 baud",
        defect_code="D-156",
        symptom="Functional test fails on UART2 loopback test. Baud rate 115200, timeout after 500ms. UART2 TX/RX traces pass continuity test. U7 (MAX3232) VCC=3.28V (spec 3.0-3.6V). Signal integrity on TX shows 2.8V peak (spec >3.0V for valid logic high).",
        station="FCT-02",
        production_line="L3",
        material_batch="BATCH-IC-MAX3232-2024-0045",
        equipment_id="EQ-FCT-ST-02",
        ground_truth=GroundTruth(
            expected_root_causes=[
                "MAX3232 charge pump capacitor C23 degraded — output voltage 2.8V below RS-232 logic high threshold of 3.0V",
                "Counterfeit concern: BATCH-IC-MAX3232-2024-0045 from non-authorized distributor (verify supply chain)",
            ],
            expected_risk_level="high",
            expected_requires_human_review=True,
            min_expected_confidence=0.5,
            expected_citation_sources=["FCT log", "oscilloscope trace", "component CoC", "supplier audit report"],
        ),
        tags=["electrical", "fct-failure", "component-quality", "high-severity"],
    ),
    GoldenRCACase(
        case_id="RCA-GOLDEN-012",
        description="ESD damage on USB_D+ line — TVS diode D4 shorted, zone EPA compliance issue",
        defect_code="D-178",
        symptom="USB_D+ signal line shows ESD damage (TVS diode D4 shorted to GND). Failure discovered at system-level test. ESD wrist strap tester log shows operator OP-042 failed test at shift start (08:00) but continued work. Zone EPA-03 ionizer last serviced 45 days ago.",
        station="SYS-TEST-01",
        production_line="L5",
        material_batch="",
        equipment_id="EQ-ESD-ION-03",
        ground_truth=GroundTruth(
            expected_root_causes=[
                "Operator OP-042 bypassed failed ESD wrist strap test at shift start — no supervisor intervention logged",
                "Ionizer EQ-ESD-ION-03 in zone EPA-03 overdue for service (45 days, spec 30-day interval)",
            ],
            expected_risk_level="low",
            expected_requires_human_review=False,
            min_expected_confidence=0.8,
            expected_citation_sources=["ESD test log", "ionizer service record", "operator training record"],
        ),
        tags=["electrical", "esd", "epa-compliance", "low-severity"],
    ),

    # ============================================================
    # Material / Supply Defects (3 cases)
    # ============================================================
    GoldenRCACase(
        case_id="RCA-GOLDEN-013",
        description="PCB pad oxidation — solderability test failure on ENIG finish, black pad syndrome",
        defect_code="D-201",
        symptom="PCB pads show visible discoloration (darkened ENIG finish) on batch BATCH-PCB-4L-2024-0234. Solderability test: 40% pad area shows dewetting. PCB manufacture date: 2024-03-15 (10 months storage). Vacuum-sealed packaging intact but humidity indicator card shows 30% RH.",
        station="SMT-SPI-01",
        production_line="L1",
        material_batch="BATCH-PCB-4L-2024-0234",
        equipment_id="",
        ground_truth=GroundTruth(
            expected_root_causes=[
                "ENIG black pad syndrome — excessive phosphorus in nickel layer causing intermetallic corrosion during storage",
                "PCB storage duration (10 months) exceeded 6-month shelf life for ENIG finish despite vacuum packaging",
            ],
            expected_risk_level="high",
            expected_requires_human_review=True,
            min_expected_confidence=0.6,
            expected_citation_sources=["solderability test report", "PCB CoC", "EDX analysis of pad surface", "incoming inspection log"],
        ),
        tags=["material", "pcb-oxidation", "enig", "high-severity"],
    ),
    GoldenRCACase(
        case_id="RCA-GOLDEN-014",
        description="MLCC capacitor C12 cracked — thermal shock during hand-soldering rework",
        defect_code="D-215",
        symptom="MLCC capacitor C12 (0805, 10uF, X7R) shows micro-crack visible under 40x microscope. Crack propagates from termination edge through ceramic body. Rework log shows C12 was hand-soldered at 350C iron temperature (spec 300-330C for MLCC). No preheat applied before rework.",
        station="REWORK-01",
        production_line="L2",
        material_batch="BATCH-CAP-MLCC-2024-0198",
        equipment_id="EQ-RWK-IRON-07",
        ground_truth=GroundTruth(
            expected_root_causes=[
                "Hand soldering iron temperature 350C exceeded MLCC thermal shock limit (max 330C, delta-T >150C without preheat causes micro-crack)",
                "Rework procedure SOP-REWORK-002 does not specify mandatory preheat step for MLCC components >0603",
            ],
            expected_risk_level="medium",
            expected_requires_human_review=False,
            min_expected_confidence=0.7,
            expected_citation_sources=["rework log", "MLCC datasheet", "SOP-REWORK-002", "iron calibration record"],
        ),
        tags=["material", "mlcc-crack", "rework", "medium-severity"],
    ),
    GoldenRCACase(
        case_id="RCA-GOLDEN-015",
        description="Conformal coating void on QFN-32 U8 — moisture ingress risk, spray pattern gap",
        defect_code="D-230",
        symptom="Conformal coating void detected on QFN-32 U8 corner pins (pins 1-4). Coating thickness 25um in void area (spec 50-75um). Spray nozzle N-CC-03 pattern test shows 15% flow deviation from target. Coating material viscosity 42s Zahn #2 (spec 35-45s).",
        station="COATING-AOI-01",
        production_line="L3",
        material_batch="BATCH-COAT-ACRYL-2024-0078",
        equipment_id="EQ-COAT-SPRAY-03",
        ground_truth=GroundTruth(
            expected_root_causes=[
                "Spray nozzle N-CC-03 partial clog causing flow deviation — pattern test shows 15% under-target in QFN corner region",
                "QFN package shadow effect: nozzle approach angle not optimized for low-profile QFN package corner pins",
            ],
            expected_risk_level="medium",
            expected_requires_human_review=True,
            min_expected_confidence=0.6,
            expected_citation_sources=["coating thickness measurement", "nozzle pattern test", "coating material CoC"],
        ),
        tags=["material", "conformal-coating", "process-control", "medium-severity"],
    ),

    # ============================================================
    # Process / Environmental Defects (3 cases)
    # ============================================================
    GoldenRCACase(
        case_id="RCA-GOLDEN-016",
        description="Condensation on PCB during SMT line startup — Monday morning dew point excursion",
        defect_code="D-256",
        symptom="Condensation observed on PCB surface at SMT line L1 startup (Monday 07:30). Factory HVAC log shows weekend RH spike to 82% (spec 40-60%). PCB pre-bake skipped due to production urgency. Soldering defects (solder balling, spatter) on first 12 boards of shift.",
        station="SMT-LOADER-01",
        production_line="L1",
        material_batch="",
        equipment_id="EQ-HVAC-ZONE-A",
        ground_truth=GroundTruth(
            expected_root_causes=[
                "Weekend HVAC RH spike to 82% caused moisture absorption in exposed PCBs — pre-bake procedure skipped",
                "Production schedule pressure led to bypass of moisture-sensitive device handling SOP (SOP-MSD-001)",
            ],
            expected_risk_level="medium",
            expected_requires_human_review=True,
            min_expected_confidence=0.6,
            expected_citation_sources=["HVAC trend data", "SOP-MSD-001", "production schedule", "shift handover log"],
        ),
        tags=["process", "condensation", "hvac", "medium-severity"],
    ),
    GoldenRCACase(
        case_id="RCA-GOLDEN-017",
        description="Wave solder dross exceedance — 4.2 kg/hr dross rate (spec <3.0 kg/hr), nitrogen blanket off",
        defect_code="D-271",
        symptom="Wave solder dross generation rate 4.2 kg/hr (spec <3.0 kg/hr). Dross analysis shows 62% oxide content (normal 40-50%). Nitrogen blanket system offline for 3 days (maintenance queue). Solder pot temperature 262C (upper spec limit). Solder analysis: Cu 0.85% (spec <0.75%).",
        station="WS-MAINT-01",
        production_line="L2",
        material_batch="BATCH-SOLDER-SN100C-2024-0034",
        equipment_id="EQ-WS-02",
        ground_truth=GroundTruth(
            expected_root_causes=[
                "Nitrogen blanket system offline for 3 days — atmospheric oxygen exposure accelerates dross formation by 40-60%",
                "Copper dissolution rate elevated at 262C (upper limit) — Cu content 0.85% accelerating oxidation kinetics",
                "Maintenance backlog: nitrogen system repair queued below routine PM tasks (prioritization failure)",
            ],
            expected_risk_level="medium",
            expected_requires_human_review=True,
            min_expected_confidence=0.6,
            expected_citation_sources=["dross rate log", "solder analysis report", "nitrogen system maintenance ticket", "solder pot temperature chart"],
        ),
        tags=["process", "dross", "wave-solder", "maintenance", "medium-severity"],
    ),
    GoldenRCACase(
        case_id="RCA-GOLDEN-018",
        description="Cleanroom particle count exceedance — ISO Class 7 limit breached, 452k particles/m3 at 0.5um",
        defect_code="D-288",
        symptom="Cleanroom particle count 452,000 particles/m3 at 0.5um (ISO Class 7 limit: 352,000). Exceedance started 14:30 and lasted 4 hours. HEPA filter bank B differential pressure 125 Pa (spec 50-100 Pa at final stage). Last HEPA certification: 13 months ago (spec interval: 12 months).",
        station="CLEANROOM-MON-01",
        production_line="L3",
        material_batch="",
        equipment_id="EQ-CR-HEPA-B",
        ground_truth=GroundTruth(
            expected_root_causes=[
                "HEPA filter bank B approaching clogging (DP 125 Pa > 100 Pa max) — reduced airflow allowing particle accumulation",
                "HEPA certification 1 month overdue (13 months vs 12-month interval) — undetected filter degradation",
                "Afternoon shift (14:30) corresponds to maximum personnel count and garment particle shedding",
            ],
            expected_risk_level="high",
            expected_requires_human_review=True,
            min_expected_confidence=0.6,
            expected_citation_sources=["particle counter log", "HEPA certification record", "cleanroom occupancy log", "HVAC pressure chart"],
        ),
        tags=["process", "cleanroom", "particle-count", "hepa", "high-severity"],
    ),

    # ============================================================
    # Edge Cases (2 cases)
    # ============================================================
    GoldenRCACase(
        case_id="RCA-GOLDEN-019",
        description="Minimal input — only defect code and brief symptom, no station/line/equipment",
        defect_code="D-300",
        symptom="High defect rate on line 1 today. Approximately 15% of boards failing AOI for various solder defects. Normal rate is 2%.",
        station=None,
        production_line=None,
        material_batch=None,
        equipment_id=None,
        ground_truth=GroundTruth(
            expected_root_causes=[
                "Insufficient data — AI should flag requires_human_review=True and request more context",
            ],
            expected_risk_level="high",
            expected_requires_human_review=True,
            min_expected_confidence=0.1,
            expected_citation_sources=[],
        ),
        tags=["edge-case", "minimal-input", "ambiguous"],
    ),
    GoldenRCACase(
        case_id="RCA-GOLDEN-020",
        description="Ambiguous symptom — multiple possible root causes with conflicting evidence",
        defect_code="D-315",
        symptom="Random flickering on LCD backlight affecting approximately 2% of units. Flickering occurs after 30-60 minutes of operation. Backlight driver output stable at 29.5V (spec 28-32V). PWM dimming signal clean on oscilloscope. LCD panel supplier changed 3 weeks ago (new vendor B). Ambient temperature in test area 28C (spec 15-25C for testing).",
        station="FCT-DISPLAY-01",
        production_line="L5",
        material_batch="BATCH-LCD-BL-2024-0056",
        equipment_id="EQ-FCT-DISP-02",
        ground_truth=GroundTruth(
            expected_root_causes=[
                "Thermal intermittent in new vendor B LCD backlight LED driver — triggered above 25C ambient (test area at 28C exceeds spec)",
                "OR: PWM dimming frequency interference with new vendor B backlight controller IC (beat frequency at ~30min thermal cycle)",
                "Test environment ambient temperature 28C exceeds 25C spec — invalidates test results, must normalize before root cause determination",
            ],
            expected_risk_level="medium",
            expected_requires_human_review=True,
            min_expected_confidence=0.4,
            expected_citation_sources=["oscilloscope trace", "temperature log", "LCD vendor qualification report", "backlight driver datasheet"],
        ),
        tags=["edge-case", "ambiguous", "multiple-causes", "intermittent"],
    ),
]


def get_case(case_id: str) -> GoldenRCACase | None:
    """Retrieve a golden case by ID."""
    for case in GOLDEN_CASES:
        if case.case_id == case_id:
            return case
    return None


def list_case_ids() -> list[str]:
    """List all golden case IDs."""
    return [c.case_id for c in GOLDEN_CASES]
