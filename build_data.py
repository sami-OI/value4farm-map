"""Builds the truth map's data from the provided files only, nothing invented.

- v4f_dummy_records.json: the 500 dummy audits (results only), used as given.
- example_input.json + example_output.json: one full example audit (Netherlands) with the
  farmer's answers, explanations, SWOT and recommendations, as given.
- "test parameters.docx": the 3 test audits, with the answers and expected colours written
  there (🟠 = moderate, 🔴 = challenging). That document gives no date, language, settings
  version, SWOT or scores, so none are stored.

The only additions are for display: a farm size band and farm type worked out from the
answers, and for each example sentence a short label, the result area it is about and the
answer it relates to (TAGS below). The full sentences are shown unchanged.

Usage: python3 -I build_data.py <folder with the unzipped V4F files> <out dir>
"""
import json, sys
from pathlib import Path

src, out = Path(sys.argv[1]), Path(sys.argv[2])
base = json.load(open(src / "v4f_dummy_records.json"))["records"]
ex_in = json.load(open(src / "example_input.json"))
ex_out = json.load(open(src / "example_output.json"))
AREAS = ["technical", "economic", "social", "environmental", "agronomic"]
M, C = "moderate", "challenging"

recs = [dict(r, region="Europe") for r in base]
answers = {}

# --- the 3 test audits, as written in "test parameters.docx"
TESTS = [
    ({"id": "test-1-ES", "country_code": "ES", "country": "Spain", "technology": "agrivoltaics",
      "farm_type": "arable", "farm_size_band": "20-50 ha", "livestock": [],
      "featured": "test", "title": "Solar only (Agrivoltaics): Spain",
      "levels": {"overall": M, "technical": M, "economic": M, "social": C, "environmental": C, "agronomic": M}},
     {"auditFocus": "Agrivoltaics", "location": "Spain", "currency": "EUR", "activities": ["Arable field crops"],
      "ownership": "Own", "continuity": "A successor has already confirmed", "totalSize": 50, "arable": 45,
      "resources": {"fertilizer": None, "water": [20000, "m³", 8000], "electricity": [150000, "kWh", 30000], "gas": None},
      "agrivoltaics": {"hasPanels": "No", "landSpace": 10, "plotLandUse": "Arable land", "terrain": "Flat",
                       "slopeDirection": "South-facing", "currentCrops": "Cereals", "maxWidth": 3, "maxHeight": 2,
                       "turningRadius": 6}}),
    ({"id": "test-2-DK", "country_code": "DK", "country": "Denmark", "technology": "biogas",
      "farm_type": "mixed", "farm_size_band": "20-50 ha", "livestock": ["Bovine"],
      "featured": "test", "title": "Biogas only: Denmark",
      "levels": {k: M for k in ["overall"] + AREAS}},
     {"auditFocus": "Biogas", "location": "Denmark", "currency": "DKK", "activities": ["Arable crops", "Livestock"],
      "ownership": "Rent", "continuity": "Not sure yet", "totalSize": 48.56, "arable": 20.23, "grassland": 24.28,
      "resources": {"fertilizer": [30, "t", 60000], "water": None, "electricity": [200000, "kWh", 300000], "gas": None},
      "biogas": {"livestock": [{"type": "Cattle", "subtype": "Dairy cows", "count": 150, "monthsInside": 12,
                                "manure": "Slurry (slatted floors)"}],
                 "crops": [["Maize grain", 200], ["Maize stover", 100]], "heat": 50000, "gasGrid": "Yes",
                 "collaboration": 4}}),
    ({"id": "test-3-IS", "country_code": "IS", "country": "Iceland", "technology": "both",
      "farm_type": "mixed", "farm_size_band": "5-20 ha", "livestock": ["Sheep & Goats"],
      "featured": "test", "title": "Both: Iceland",
      "levels": {"overall": M, "technical": C, "economic": M, "social": M, "environmental": M, "agronomic": C}},
     {"auditFocus": "Both", "location": "Iceland", "currency": "ISK", "activities": ["Arable crops", "Livestock"],
      "ownership": "Leasehold", "continuity": "Not applicable", "totalSize": 5, "arable": 3, "grassland": 2,
      "resources": {"fertilizer": [2, "t", 300000], "water": [500, "m³", 50000], "electricity": [3000, "kWh", 60000], "gas": None},
      "agrivoltaics": {"hasPanels": "No", "landSpace": 0.5, "plotLandUse": "Arable land", "terrain": "Hilly",
                       "slopeDirection": "North-facing", "currentCrops": "Pulses/Legumes", "maxWidth": 3, "maxHeight": 4,
                       "turningRadius": 6},
      "biogas": {"livestock": [{"type": "Sheep & Goats", "subtype": None, "count": 10, "monthsInside": 12,
                                "manure": "Solid straw bedding (farmyard manure)"}],
                 "crops": [["Pulses/Legumes", 5]], "heat": 1000, "gasGrid": "No", "collaboration": 3}}),
]
for rec, a in TESTS:
    recs.append(dict(rec, region="Europe"))
    answers[rec["id"]] = a


# --- the example audit, from example_input.json and example_output.json
def res(x, unit):
    if x["dontKnow"]:
        return [None, unit, x["cost"]] if x["cost"] else None
    return [x["value"], unit, x["cost"]]


bi, ag = ex_in["biogas"], ex_in["agrivoltaics"]
short = lambda s: s.split(" (")[0]
answers["example-NL"] = {
    "auditFocus": ex_in["auditFocus"], "location": ex_in["location"], "currency": ex_in["currency"],
    "activities": ["Arable field crops" if "arable" in a else "Livestock" for a in ex_in["activities"]],
    "ownership": ex_in["ownership"], "continuity": "A successor has already confirmed",
    "totalSize": ex_in["totalSize"], "arable": ex_in["arable"], "grassland": ex_in["grassland"],
    "perennial": ex_in["perennial"], "greenhouses": ex_in["greenhouses"],
    "resources": {"electricity": res(ex_in["resources"]["electricity"], "kWh"),
                  "water": res(ex_in["resources"]["water"], "m³"),
                  "gas": res(ex_in["resources"]["gas"], "kWh"),
                  "fertilizer": res(ex_in["resources"]["fertilizer"], "t")},
    "agrivoltaics": {k: ag[k] for k in ["hasPanels", "landSpace", "plotLandUse", "terrain", "slopeDirection",
                                        "maxWidth", "maxHeight", "turningRadius"]} | {"currentCrops": short(ag["currentCrops"][0])},
    "biogas": {"livestock": [{"type": t, "subtype": d["subtype"], "count": d["count"], "monthsInside": d["monthsInside"],
                              "manure": "Solid straw bedding (farmyard manure)"} for t, d in bi["herdDetails"].items()],
               "crops": [[short(c), t] for c, t in bi["cropTonnes"].items()],
               "heat": bi["energy"]["heat"], "gasGrid": bi["infrastructure"]["gasGrid"]},
}
LIGHT = {"🟢": "strong", "🟡": M, "🟠": M, "🔴": C}
recs.append({"id": "example-NL", "country_code": ex_out["country"]["code"], "country": ex_out["country"]["name"],
             "region": "Europe", "technology": "both", "language": ex_in["language"], "farm_type": "mixed",
             "farm_size_band": "20-50 ha", "livestock": bi["selectedLivestock"],
             "settings_version": ex_out["settingsVersion"], "featured": "example",
             "title": "Example audit: Netherlands",
             "levels": {k: LIGHT[v] for k, v in ex_out["lights"].items()}})

# short label, result area, the answer it relates to
TAGS = [
    ("succession plan secures", "Succession secured", "social", "continuity"),
    ("South-facing orientation", "South-facing slope", "technical", "slope"),
    ("Greenfield site", "No panels yet: free design", "technical", "panels"),
    ("Capturing manure methane", "Net-negative carbon", "environmental", "herd"),
    ("Tenancy or leasehold", "Tenure risk", "social", "ownership"),
    ("Steep terrain", "Sloped terrain", "technical", "terrain"),
    ("High-clearance tractors", "Large machinery", "agronomic", "machinery"),
    ("Limited on-site electricity demand", "Low power demand", "economic", "electricity"),
    ("Light interception", "Crop shading", "agronomic", "crop"),
    ("Low on-farm electricity offset", "Small emission cut", "environmental", "electricity"),
    ("Limited on-farm substrate", "Little feedstock", "technical", "herd"),
    ("straw bedding content", "Straw bedding", "technical", "manure"),
    ("High capital expenditure", "High upfront cost", "economic", "result"),
    ("Fibrous crop residues", "Fibrous residues", "technical", "residues"),
    ("support for agrivoltaics deployment", "Solar policy support", "economic", "country"),
    ("Grid export frameworks", "Grid export income", "economic", "solar"),
    ("CAP eco-scheme", "EU subsidies (CAP)", "economic", "country"),
    ("Microclimate sheltering", "Drought shelter", "agronomic", "solar"),
    ("Proximity to the gas grid", "Biomethane injection", "economic", "gasGrid"),
    ("renewable gas targets", "Gas policy support", "economic", "country"),
    ("Remuneration frameworks", "Predictable gas income", "economic", "biogas"),
    ("permitting standards", "Clear permitting", "social", "country"),
    ("reduce raw manure odor", "Less manure odour", "social", "herd"),
    ("SDE++ subsidy also supports", "SDE++ for green gas", "economic", "country"),
    ("blending obligation", "Green gas obligation", "economic", "country"),
    ("zonneladder", "Zonneladder rule", "social", "country"),
    ("Grid congestion", "Dutch grid congestion", "technical", "country"),
    ("proceed to Step 3", "Go to Step 3: Transition", "overall", "result"),
    ("check with your municipality", "Check municipality and grid", "social", "country"),
    ("qualifies for the SDE++ subsidy", "Check SDE++ eligibility", "economic", "country"),
    ("SDE++ support for manure digestion", "SDE++ for digestion", "economic", "country"),
    ("Moderate energy generation", "Fair energy output", "technical", "result"),
    ("Moderate payback", "Fair payback", "economic", "result"),
    ("Moderate community footprint", "Fair community fit", "social", "result"),
    ("Moderate agronomic fit", "Fair crop fit", "agronomic", "result"),
    ("Balanced environmental footprint", "Fair carbon savings", "environmental", "result"),
    ("Promising potential overall", "Promising overall", "overall", "result"),
]
phr, idx = [], {}


def P(s):
    if s not in idx:
        hits = [t for t in TAGS if t[0] in s]
        assert len(hits) == 1, (s, hits)
        idx[s] = len(phr)
        phr.append({"t": s, "s": hits[0][1], "a": hits[0][2], "d": hits[0][3]})
    return idx[s]


details = {k: {"answers": v} for k, v in answers.items()}
sw = ex_out["swot"]
details["example-NL"].update({
    "x": {k: P(v) for k, v in ex_out["explanations"].items()},
    "s": [[P(s) for s in sw[k]] for k in ("strengths", "weaknesses", "opportunities", "threats")],
    "r": [P(s) for s in ex_out["recommendations"]],
})

out.mkdir(parents=True, exist_ok=True)
with open(out / "records.json", "w") as f:
    f.write("[\n" + ",\n".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in recs) + "\n]\n")
with open(out / "audits.json", "w") as f:
    json.dump({"phrases": phr, "audits": details}, f, ensure_ascii=False, separators=(",", ":"))
print(len(recs), "records (500 dummy, 3 test, 1 example);", len(phr), "sentences from the example output")
