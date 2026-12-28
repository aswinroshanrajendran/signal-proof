select
    e.siren, e.siret,
    e.dateCreationEtablissement as opened_on,
    case when e.etatAdministratifEtablissement = 'F' then e.dateDebut end as closed_on,
    case when left(e.codeCommuneEtablissement, 2) in ('97', '98') then left(e.codeCommuneEtablissement, 3)
         else left(e.codeCommuneEtablissement, 2) end as department
from {{ source('raw', 'etab') }} e
where e.siren in (select siren from {{ ref('stg_companies') }})
  and e.dateCreationEtablissement is not null
