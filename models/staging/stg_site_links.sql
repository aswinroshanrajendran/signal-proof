-- One row per new site that is linked to an older one.
select
    siretEtablissementSuccesseur as siret,
    bool_or(left(siretEtablissementPredecesseur, 9) = left(siretEtablissementSuccesseur, 9)) as same_company,
    bool_or(left(siretEtablissementPredecesseur, 9) <> left(siretEtablissementSuccesseur, 9)) as other_company
from {{ source('raw', 'succ') }}
group by 1
