Replication package: Machine-readable product disclosure on brand-owned websites
Audit of 80 running-shoe product pages from four official Italian online stores (New Balance, ASICS, On, Under Armour), collected on 15 October 2026 (Europe/Rome).

DATA (CSV)
audit_80_pages.csv           URL-level results: store_brand, url, gender_stratum, access_status, http_status, html_bytes, jsonld_blocks,
                             product_nodes_incl_variants, product_jsonld_found, f_<field> x8 (variant-aware indicators), score_variant_aware,
                             score_first_node, sha256_prefix, top_level_fields (8-character string, same field order), score_top_level_only,
                             has_productgroup, plain_client_access (request without cookies)
second_browser_80_pages.csv  the same 80 URLs re-collected in a second browser (variant-aware and top-level codes for both browsers)
recoding_16_pages.csv        independent re-coding of 16 pages (4 per brand) against the script output
frame_manifest.csv           every eligible/excluded record of the sampling frame (brand, stratum, code, URL, status, reason)
sample_manifest.csv          the 80 sampled URLs (seed 20261015)
summary.json                 summary statistics produced by analyze.py

SCRIPTS
draw_sample.py               reproduces sample_manifest.csv from frame_manifest.csv (seed 20261015)
analyze.py                   Wilson intervals, summary.json and all figures (python analyze.py, needs matplotlib and numpy)
browser_collector.js         in-browser collector used for the primary pass (robots.txt first, >= 2.5 s between requests); the second pass used the
                             same parsing with fetch(url, {credentials: 'omit'})
extraction_code/             Python extraction and summary code, unit tests and a URL template (python -m unittest in extraction_code/tests)
figures/, figure1.png        figures used in the manuscript

NOTES
Page HTML is not redistributed. Replication requires access to the live sites, whose content changes.
Check each site's terms of use and robots.txt before collecting data; do not collect from sites that prohibit automated access.
