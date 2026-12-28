#!/usr/bin/env bash
# Downloads the public files (about 4.2 GB). No key needed. No names are requested from BODACC.
set -euo pipefail
mkdir -p data; B=https://www.data.gouv.fr/api/1/datasets/r
get(){ curl -fSL --retry 4 -o "data/$1.parquet" "$B/$2"; }
get decp 11cea8e8-df3e-4ed1-932b-781e2635e432
get etab a29c1297-1f92-4e2a-8f6b-8c902ce96c5f
get ul   350182c9-148a-46e0-8389-76c2ec1374a3
get hist 2b3a0c79-f97b-46b8-ac02-8be6c1f01a8c
get succ 6ea8c0d2-a4b9-4ea2-ba63-7ec89c2dd4f4
curl -fSL -G -o data/cap.csv "https://bodacc-datadila.opendatasoft.com/api/explore/v2.1/catalog/datasets/annonces-commerciales/exports/csv" \
  --data-urlencode "select=id,registre,dateparution,typeavis,modificationsgenerales" \
  --data-urlencode "where=familleavis=\"modification\" and dateparution>=\"2024-01-01\" and dateparution<\"2026-03-01\" and search(modificationsgenerales,\"capital\")" \
  --data-urlencode "delimiter=;"
curl -fSL -G -o data/mgmt.csv "https://bodacc-datadila.opendatasoft.com/api/explore/v2.1/catalog/datasets/annonces-commerciales/exports/csv" \
  --data-urlencode "select=id,registre,dateparution,typeavis,modificationsgenerales" \
  --data-urlencode "where=familleavis=\"modification\" and dateparution>=\"2024-01-01\" and dateparution<\"2026-03-01\" and search(modificationsgenerales,\"administration\")" \
  --data-urlencode "delimiter=;"
