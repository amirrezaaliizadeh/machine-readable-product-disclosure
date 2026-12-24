"""Summary statistics, Wilson intervals and figures for the four-brand audit.
Reads: audit_80_pages.csv, second_browser_80_pages.csv, recoding_16_pages.csv, frame_manifest.csv
Writes: summary.json and the PNG figures in figures/
Usage: python analyze.py
"""
import csv, json, math, statistics as st, collections
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np

FIELDS = ["name", "brand", "description", "image", "price", "priceCurrency", "availability", "identifier"]
BR = ["New Balance", "ASICS", "On", "Under Armour"]
rd = lambda p: list(csv.DictReader(open(p, encoding="utf-8")))
rows, second, recode, frame = rd("audit_80_pages.csv"), rd("second_browser_80_pages.csv"), rd("recoding_16_pages.csv"), rd("frame_manifest.csv")

def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0, c - h), min(1, c + h))

S = {}
for b in BR + ["All"]:
    rs = [r for r in rows if b == "All" or r["store_brand"] == b]; n = len(rs)
    ok = [r for r in rs if r["access_status"] == "ok"]
    det = [r for r in ok if r["product_jsonld_found"] == "1"]
    va = [float(r["score_variant_aware"]) for r in det]; tl = [float(r["score_top_level_only"]) for r in det]
    plain = sum(r["plain_client_access"] == "ok" for r in rs)
    nodes = sorted(int(r["product_nodes_incl_variants"]) for r in det); size = sorted(int(r["html_bytes"]) for r in rs)
    S[b] = dict(n=n, retrieved=len(ok), detected=len(det), detected_ci=wilson(len(det), len(ok)),
                mean_variant_aware=sum(va) / len(va), mean_top_level=sum(tl) / len(tl),
                complete_top_level=sum(x == 1.0 for x in tl), without_cookies=plain, without_cookies_ci=wilson(plain, n),
                productgroup=sum(r["has_productgroup"] == "1" for r in det),
                men=sum(r["gender_stratum"] == "M" for r in rs), women=sum(r["gender_stratum"] == "W" for r in rs),
                first_node_equal=sum(r["score_first_node"] == r["score_variant_aware"] for r in det),
                nodes_median=st.median(nodes), nodes_min=nodes[0], nodes_max=nodes[-1],
                html_mb_median=st.median(size) / 1e6, html_mb_min=size[0] / 1e6, html_mb_max=size[-1] / 1e6,
                top_level_prevalence={f: sum(int(r["top_level_fields"][i]) for r in det) / len(det) for i, f in enumerate(FIELDS)})
S["All"]["complete_top_level_ci"] = wilson(S["All"]["complete_top_level"], S["All"]["n"])

second_same_va = sum(r["primary_variant_aware"] == r["chrome_variant_aware"] for r in second)
second_same_tl = sum(r["primary_top_level"] == r["chrome_top_level"] for r in second)
second_found = sum(r["chrome_product_jsonld_found"] == "1" for r in second)
second_challenge = sum(r["chrome_challenge_page"] == "1" for r in second)
rec = dict(pages=len(recode), decisions=8 * len(recode),
           agree_va=sum(r["manual_variant_aware"] == r["auto_variant_aware"] for r in recode) * 8,
           agree_tl=sum(r["manual_top_level"] == r["auto_top_level"] for r in recode) * 8,
           top_level_present=sum(int(c) for r in recode for c in r["manual_top_level"]),
           group_id_pages=sum(r["productGroupID_only_identifier_note"] == "1" for r in recode))
rec["ci_full_agreement"] = wilson(rec["decisions"], rec["decisions"])
fr = {f"{b}|{s}": sum(1 for r in frame if r["brand"] == b and r["stratum"] == s and r["frame_status"] == "eligible") for b in BR for s in "MW"}
fexcl = dict(collections.Counter(f'{r["brand"]}|{r["reason"]}' for r in frame if r["frame_status"] == "excluded"))
json.dump(dict(S=S, second_browser=dict(pages=len(second), same_variant_aware=second_same_va, same_top_level=second_same_tl,
           product_jsonld_found=second_found, challenge_pages=second_challenge), recoding=rec, frame=fr, frame_excluded=fexcl),
          open("summary.json", "w"), indent=1)
for b, v in S.items():
    print(b, v["n"], v["detected"], round(v["mean_variant_aware"], 3), round(v["mean_top_level"], 3), v["complete_top_level"], v["without_cookies"])
print("second browser:", second_same_va, second_same_tl, second_found, second_challenge, "| recoding:", rec)

# ---- figures -------------------------------------------------------------
plt.rcParams.update({"font.family": "serif", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
BLUE, ORANGE, GREEN, RED = "#3b6ea5", "#e08e45", "#59a06b", "#c0392b"
rng = np.random.default_rng(7)
page = {b: [r for r in rows if r["store_brand"] == b] for b in BR}

# Figure 1
fig, ax = plt.subplots(1, 2, figsize=(11, 3.9), gridspec_kw={"width_ratios": [1.5, 1]})
M = np.array([[S[b]["top_level_prevalence"][f] for f in FIELDS] for b in BR])
ax[0].imshow(M, cmap="Blues", vmin=0, vmax=1, aspect="auto")
ax[0].set_xticks(range(8)); ax[0].set_xticklabels(FIELDS, rotation=35, ha="right"); ax[0].set_yticks(range(4)); ax[0].set_yticklabels(BR, fontsize=10)
for i in range(4):
    for j in range(8):
        ax[0].text(j, i, f"{M[i, j] * 100:.0f}", ha="center", va="center", color="white" if M[i, j] > 0.6 else "black")
ax[0].set_title("(a) Fields present in the top-level Product/ProductGroup node (%)", fontsize=10)
x = np.arange(4)
ax[1].bar(x - 0.2, [100] * 4, 0.4, label="Browser session", color=BLUE)
ax[1].bar(x + 0.2, [S[b]["without_cookies"] / S[b]["n"] * 100 for b in BR], 0.4, label="No-cookie request", color=ORANGE)
ax[1].set_xticks(x); ax[1].set_xticklabels(BR, rotation=25, ha="right"); ax[1].set_ylabel("Pages returning product HTML (%)")
ax[1].set_ylim(0, 112); ax[1].legend(fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.32), ncol=2, frameon=False); ax[1].set_title("(b) Access to product HTML", fontsize=10)
plt.tight_layout(); plt.savefig("figure1.png", dpi=200); plt.close()

# Figure 2: markup architectures
from matplotlib.patches import FancyBboxPatch
fig, ax = plt.subplots(figsize=(10.5, 5.4)); ax.set_xlim(0, 3 * 4.4 - 0.3); ax.set_ylim(0, 6.2); ax.axis("off")
cols = [("A. Facts in variants", "ProductGroup\nname, brand, description", "hasVariant → Product\nimage, identifier, Offer\n(price, currency, availability)", "New Balance, On", "40 pages · top-level 3/8"),
        ("B. Product + group", "Standalone Product\nall 8 fields", "ProductGroup + hasVariant\n(repeats facts per variant)", "ASICS", "20 pages · top-level 8/8"),
        ("C. Facts on both levels", "ProductGroup\nname, brand, description,\nimage, identifier, Offer", "hasVariant → Product\nsize, colour, identifier, Offer", "Under Armour", "20 pages · top-level 8/8")]
for i, (t, top, low, who, n) in enumerate(cols):
    x0 = 0.2 + i * 4.4
    ax.text(x0 + 1.95, 5.85, t, ha="center", fontsize=11, fontweight="bold")
    ax.add_patch(FancyBboxPatch((x0, 3.45), 3.9, 1.85, boxstyle="round,pad=0.02,rounding_size=0.08", fc="#dce8f5", ec=BLUE, lw=1.6))
    ax.text(x0 + 1.95, 4.38, top, ha="center", va="center", fontsize=9.5)
    ax.annotate("", xy=(x0 + 1.95, 2.95), xytext=(x0 + 1.95, 3.4), arrowprops=dict(arrowstyle="->", lw=1.6))
    ax.add_patch(FancyBboxPatch((x0, 1.05), 3.9, 1.8, boxstyle="round,pad=0.02,rounding_size=0.08", fc="#f6e5d3", ec=ORANGE, lw=1.6))
    ax.text(x0 + 1.95, 1.95, low, ha="center", va="center", fontsize=9.5)
    ax.text(x0 + 1.95, 0.6, who, ha="center", fontsize=10); ax.text(x0 + 1.95, 0.15, n, ha="center", fontsize=9, style="italic")
plt.savefig("figures/figure_markup_architectures.png", dpi=200, bbox_inches="tight"); plt.close()

# Figure 3: top-level score per page
fig, ax = plt.subplots(figsize=(6.4, 3.6))
for i, b in enumerate(BR):
    y = [float(r["score_top_level_only"]) for r in page[b]]
    ax.scatter(i + rng.uniform(-0.18, 0.18, len(y)), y, s=12, color=BLUE, alpha=0.55, edgecolor="none")
    ax.hlines(np.mean(y), i - 0.35, i + 0.35, color=RED, lw=2)
ax.axhline(1.0, color="grey", lw=0.8, ls="--"); ax.text(3.45, 1.015, "variant-aware score = 1.0 for every page", ha="right", fontsize=7.5, color="grey")
ax.set_xticks(range(4)); ax.set_xticklabels(BR); ax.set_ylim(0.3, 1.08); ax.set_ylabel("Top-level score (fields present / 8)")
ax.set_title("Top-level score of each page (dots) and brand mean (red line)", fontsize=9.5)
plt.tight_layout(); plt.savefig("figures/figure_top_level_score_by_page.png", dpi=200); plt.close()

def boxplot(key, scale, ylabel, fname, log=False):
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    data = [[int(r[key]) / scale for r in page[b]] for b in BR]
    ax.boxplot(data, widths=0.45, showfliers=False, medianprops=dict(color=RED), tick_labels=BR)
    for i, d in enumerate(data):
        ax.scatter(i + 1 + rng.uniform(-0.15, 0.15, len(d)), d, s=10, color=BLUE, alpha=0.5, edgecolor="none")
    if log: ax.set_yscale("log")
    ax.set_ylabel(ylabel); plt.tight_layout(); plt.savefig(fname, dpi=200); plt.close()
boxplot("product_nodes_incl_variants", 1, "Product/ProductGroup nodes per page (incl. variants)", "figures/figure_nodes_per_page.png", log=True)
boxplot("html_bytes", 1e6, "Server-returned HTML size (MB)", "figures/figure_html_size.png")

# Figure 6: three outcomes with Wilson intervals
fig, ax = plt.subplots(figsize=(6.4, 3.8))
series = [("JSON-LD found (browser session)", BLUE, lambda b: S[b]["detected"]),
          ("Product HTML without cookies", ORANGE, lambda b: S[b]["without_cookies"]),
          ("Complete at top level", GREEN, lambda b: S[b]["complete_top_level"])]
for i, b in enumerate(BR):
    for j, (lab, col, f) in enumerate(series):
        k = f(b); lo, hi = wilson(k, 20); y = i + (j - 1) * 0.22
        ax.hlines(y, lo, hi, color=col, lw=2.2); ax.scatter([k / 20], [y], color=col, s=22, zorder=3, label=lab if i == 0 else None)
ax.set_yticks(range(4)); ax.set_yticklabels(BR); ax.invert_yaxis(); ax.set_xlim(-0.02, 1.03)
ax.set_xlabel("Proportion of 20 pages (95% Wilson interval)"); ax.legend(fontsize=7.5, loc="center left", bbox_to_anchor=(0.0, 0.5), frameon=False)
ax.set_title("Three outcomes by brand", fontsize=9.5); plt.tight_layout(); plt.savefig("figures/figure_three_outcomes_wilson.png", dpi=200); plt.close()
