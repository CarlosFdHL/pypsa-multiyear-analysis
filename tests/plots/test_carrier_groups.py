from multiyear_analysis.plots.style import get_color_map, map_technology


def test_fixed_thesis_bugs():
    # previously all mapped to "relation" and dropped from the dispatch plots
    assert map_technology("H2 Fuel Cell") == "Fuel cell"
    assert map_technology("H2 turbine") == "H2 Turbine"
    assert map_technology("urban central H2 CHP") == "CHP"
    # previously "Natural gas"
    assert map_technology("biogas") == "Biogas"
    # previously matched by the substring "ac"
    assert map_technology("agriculture machinery electric") == "Agriculture Machinery Electric"


def test_unchanged_groups():
    expected = {
        "offwind-float": "Offshore wind", "onwind": "Onshore wind", "solar-hsat": "Solar PV",
        "urban central solar thermal": "Solar thermal", "urban central air heat pump": "Heat pump",
        "urban central gas CHP": "CHP", "OCGT": "OCGT", "H2 Electrolysis": "H2 electrolysis",
        "H2 Store": "H2 storage", "SMR CC": "SMR", "Sabatier": "Methanation", "DAC": "DAC",
        "co2 stored": "CCS", "AC": "El. distribution grid", "electricity distribution grid":
        "El. distribution grid", "gas for industry": "Natural gas", "battery charger": "Battery",
        "urban central water tanks charger": "Water tanks", "elec load": "Load shedding",
        "heat shed": "Heat shedding", "hydro": "Reservoir & Dam", "ror": "Run of river",
        "PHS": "Pumped hydro storage",
    }
    for raw, group in expected.items():
        assert map_technology(raw) == group, raw


def test_colors_from_config():
    colors = get_color_map()
    assert colors["Onshore wind"] == "#235ebc"          # first tech_colors entry mapped to the group
    assert colors["Load shedding"].startswith("#")
