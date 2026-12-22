#!/usr/bin/env bash
# Downloads the raw Eurostat data into raw/ and converts JSON-stat to CSV.
# Then run: python3 scripts/build_data.py raw data
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p raw
B="https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data"
get() { curl -sf -o "raw/$1.json" "$B/$1?format=JSON&lang=EN$2"; python3 scripts/jsonstat_to_csv.py "raw/$1.json" "raw/$1.csv"; }
get spr_exp_pens ""
get spr_pns_ben ""
get tps00198 ""
get ilc_pnp3 ""
get tespn100 ""
get demo_mlexpec "&geo=HU&geo=EU27_2020&age=Y65&age=Y0&unit=YR"
get lfsi_emp_a "&geo=HU&geo=EU27_2020&age=Y20-64&unit=THS_PER&indic_em=EMP_LFS"
get proj_23ndbi "&geo=HU&geo=EU27_2020&projection=BSL"
echo "Done. Now run: python3 scripts/build_data.py raw data"
