-- Notices that also announce a closure are removed. Corrections of older notices are removed.
select distinct
    regexp_extract(replace(registre, ' ', ''), '([0-9]{9})', 1) as siren,
    dateparution::date as signal_on
from {{ source('raw_bodacc', 'cap') }}
where typeavis = 'annonce'
  and not regexp_matches(lower(modificationsgenerales), 'dissolution|cessation|liquidation')
