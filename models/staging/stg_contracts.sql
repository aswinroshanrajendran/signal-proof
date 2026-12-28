-- Original awards only (modification_id = 0), one row per company and day.
select left(titulaire_id, 9) as siren, dateNotification as signal_on, min(datePublicationDonnees) as published_on
from {{ source('raw', 'decp') }}
where modification_id = 0 and titulaire_typeIdentifiant = 'SIRET'
  and dateNotification between date '2024-01-01' and date '2026-12-01'
group by 1, 2
