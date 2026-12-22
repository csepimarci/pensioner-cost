# How much does a pensioner cost? Hungary and the EU

**Work in progress.** A data story on what a pension recipient costs in Hungary, per month, per year and over a retirement, how Hungary's pension spending compares with the rest of the EU, who pays for it, and whether pensions are adequate.

## First findings (Eurostat, 2024)

- Hungary spent **HUF 5,736 billion** on pensions for **2.10 million** recipients: about **HUF 228,000 per recipient a month**, or **HUF 2.74 million a year**.
- Over an average retirement from 65 (16.9 years), that is roughly **HUF 46 million**: about HUF 51 million for women and HUF 40 million for men, because women live longer.
- Yet Hungary spends **7.0% of GDP** on pensions, the **third-lowest** share in the EU (EU average: 12.6%). Per recipient, in purchasing power, it pays about 10,000 PPS a year against 18,600 in the EU.
- After inflation the cost per recipient has risen far less than in forints: the 2022–2023 price surge explains most of the increase.
- There are **2.17 employed people per pension recipient**. The number of people aged 65+ per 100 aged 15–64 is projected to rise from 32 today to 46 by 2050.
- A typical pension is **49%** of typical late-career pay (EU: 60%).

## Structure

- `index.html`: the page (D3.js charts, runs as a static site)
- `data/`: data files built by `scripts/build_data.py`; each records the code and inputs that made it
- `scripts/download.sh`: fetches the raw Eurostat data
- `vendor/`: D3.js and a small runtime stand-in (`dash-shim.js`)
- `scripts/_*.html`: page parts; `page.html` is the version published as an interactive Claude artifact

Run locally: `python -m http.server 8000`, then open <http://localhost:8000>.

*Author: Márton Csepregi, International Business Economics, ELTE GTK, Budapest.*
