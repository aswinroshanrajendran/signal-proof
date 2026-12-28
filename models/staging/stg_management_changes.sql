-- Used as a check: another ordinary legal notice. Notices that also mention the capital or a closure are removed.
select distinct
    regexp_extract(replace(registre, ' ', ''), '([0-9]{9})', 1) as siren,
    dateparution::date as signal_on
from {{ source('raw_bodacc', 'mgmt') }}
where typeavis = 'annonce'
  and not regexp_matches(lower(modificationsgenerales), 'capital|dissolution|cessation|liquidation')
