"""Draws the sample from frame_manifest.csv (eligible records only).

Draw procedure: one random.Random(20261015) stream, brands in the order of the original
six-brand design, men's then women's stratum, eligible URLs sorted alphabetically, 10 models
per stratum (all if fewer). Two brands of the original design were later excluded (see the
manuscript, Section 3.2); their draws are skipped by consuming the same random numbers, so the
four remaining brands receive exactly the sample that was drawn in the original run.
Usage: python draw_sample.py
"""
import csv, random
SEED = 20261015
ORDER = ["EXCLUDED_A", "EXCLUDED_B", "New Balance", "ASICS", "On", "Under Armour"]
EXCLUDED_STRATUM_SIZES = {"EXCLUDED_A": (20, 17), "EXCLUDED_B": (19, 19)}  # eligible models in men's and women's strata

frame = list(csv.DictReader(open("frame_manifest.csv", encoding="utf-8")))
rng = random.Random(SEED)
sample = []
for brand in ORDER:
    if brand in EXCLUDED_STRATUM_SIZES:
        for n in EXCLUDED_STRATUM_SIZES[brand]:
            rng.sample(range(n), min(10, n))
        continue
    for stratum in "MW":
        eligible = sorted((r for r in frame if r["brand"] == brand and r["stratum"] == stratum
                           and r["frame_status"] == "eligible"), key=lambda r: r["url"])
        for r in rng.sample(eligible, min(10, len(eligible))):
            sample.append(dict(brand=brand, url=r["url"], gender_stratum=stratum))
with open("sample_manifest_redrawn.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["brand", "url", "gender_stratum"])
    w.writeheader(); w.writerows(sample)
original = {(r["brand"], r["url"], r["gender_stratum"]) for r in csv.DictReader(open("sample_manifest.csv", encoding="utf-8"))}
print(len(sample), "sampled;", "identical to sample_manifest.csv:", original == {(s["brand"], s["url"], s["gender_stratum"]) for s in sample})
