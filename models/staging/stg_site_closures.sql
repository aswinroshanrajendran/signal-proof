select distinct h.siren, h.siret, h.dateDebut as closed_on, s.department
from {{ source('raw', 'hist') }} h
join {{ ref('stg_sites') }} s on s.siret = h.siret
where h.etatAdministratifEtablissement = 'F'
  and h.changementEtatAdministratifEtablissement
  and h.dateDebut >= date '2023-09-01'
