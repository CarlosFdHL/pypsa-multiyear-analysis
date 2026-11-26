"""Colours and hatches of the technology labels.

Colours come from tech_colors in config/plotting.default.yaml, mapped through map_technology (first raw
carrier of a group wins, in yaml order), completed with the hand-picked thesis colours.
"""

from functools import lru_cache

from multiyear_analysis.config import REPO_ROOT, load_yaml
from multiyear_analysis.plots.style.carrier_groups import map_technology

PLOTTING_CONFIG = REPO_ROOT / "config" / "plotting.default.yaml"

THESIS_COLORS = {
    "El. transmission lines": "#FB8C00", "El. distribution grid": "#FFB300",
    "Hydroelectricity": "#26C6DA", "Offshore wind": "#2A27F5", "Onshore wind": "#42A5F5",
    "Solar thermal": "#FF2A00", "Solar PV": "#FFEB3B",
    "Battery": "#43A047", "Battery charger": "#74c476", "Battery discharger": "#1a9850",
    "Heat pump": "#F4870B", "Heat vent": "#FFB300", "Resistive heater": "#FF7043",
    "Long-term thermal storage": "#6A079C", "Short-term thermal storage": "#D68FFA",
    "Pumped hydro storage": "#42A5F5", "Run of river": "#26C6DA", "PHS charger": "#2A27F5",
    "PHS discharger": "#2A27F5", "Reservoir & Dam": "#0D3B6E",
    "Biomass boiler": "#795548", "Gas boiler": "#E7FEF7", "CHP": "#27F5B4", "OCGT": "#BBFCE7",
    "Natural gas": "#09C88B", "Oil power plant": "#F4C10B", "Nuclear": "#FF5722", "Biomass": "#4E342E",
    "Fuel cell": "#FF4081", "H2 storage": "#27F5B4", "H2 network": "#FF5722",
    "H2 electrolysis": "#D500F9", "SMR": "#6A1B9A",
    "Methanation": "#034409", "Methanol": "#034409", "Helmeth": "#011803", "Fischer-Tropsch": "#388E3C",
    "CCS": "#37474F", "Load": "#9E9E9E", "Load shedding": "#d73027", "Heat shedding": "#FF1744",
}

# Colours that win over tech_colors (the yaml colours "Elec load" green etc. are not wanted)
FIXED_COLORS = {"Load shedding": "#d73027", "Heat shedding": "#FF1744"}

HATCHES = {
    "El. distribution grid": "//", "H2 network": "//", "Heat": "//", "Pumped hydro storage": "//",
    "Battery": "....", "H2 storage": "....",
    "Long-term thermal storage": "....", "Short-term thermal storage": "....",
}


@lru_cache(maxsize=None)
def _config_colors(path=PLOTTING_CONFIG):
    tech_colors = load_yaml(path).get("plotting", {}).get("tech_colors", {}) if path.exists() else {}
    colors = {}
    for raw, color in tech_colors.items():
        colors.setdefault(map_technology(raw), color)
    return colors


def get_color_map(use_config=True):
    """{technology label: colour}. use_config=False gives only the thesis colours."""
    colors = dict(_config_colors()) if use_config else {}
    for label, color in THESIS_COLORS.items():
        colors.setdefault(label, color)
    colors.update(FIXED_COLORS)
    return colors


def get_hatch_map():
    return dict(HATCHES)
