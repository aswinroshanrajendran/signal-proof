select siren, at_date from {{ ref('mart_comparison_companies') }} group by 1, 2 having count(*) > 1
