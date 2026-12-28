-- Commercial companies only (legal form 5xxx): no sole traders, public bodies or associations.
select
    siren,
    coalesce(trancheEffectifsUniteLegale, 'NN') as size_code,
    dateCreationUniteLegale as created_on,
    coalesce(left(activitePrincipaleUniteLegale, 2), '??') as sector,
    siren || nicSiegeUniteLegale as head_office_siret,
    case when etatAdministratifUniteLegale = 'C' then dateDebut end as closed_on
from {{ source('raw', 'ul') }}
where categorieJuridiqueUniteLegale // 1000 = 5
  and dateCreationUniteLegale <= date '{{ var("window_end") }}' - interval 12 month
  and (etatAdministratifUniteLegale = 'A' or dateDebut > date '{{ var("window_start") }}')
