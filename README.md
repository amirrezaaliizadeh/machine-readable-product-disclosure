# Machine-Readable Product Disclosure: replication package

**Author:** Amirreza Alizadeh (امیررضا علیزاده), University of Milano-Bicocca, Milan, Italy
**ORCID:** https://orcid.org/0009-0006-1258-8958

Code and data for an audit of machine-readable product disclosure (schema.org / JSON-LD markup) on product pages of four Italian running-shoe brand websites (New Balance, ASICS, On, Under Armour), collected on 15 October 2026 (Europe/Rome).

Related manuscript: "Machine-Readable Product Disclosure on Brand-Owned Websites: An Audit of Running-Shoe Product Pages from Four Brands in Italy" (امیررضا علیزاده، ممیزی افشای ماشین‌خوان اطلاعات محصول در وب‌سایت برندهای کفش دویدن ایتالیا).

- `code/`: robots-aware collector, markup extraction, audit summary and unit tests.
- `data-and-replication/`: sampling frame, audit results for 80 pages, reliability and cross-browser checks, analysis scripts and figures. See its README for the run order.

The collector identifies itself with a user agent and a contact address you supply at run time (`--contact`); no personal contact details are stored in this repository. Page HTML is not redistributed. Check each site's terms of use and robots.txt before collecting data.
