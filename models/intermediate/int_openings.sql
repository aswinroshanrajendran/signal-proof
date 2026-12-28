-- Every new site of an existing company, sorted into: move, takeover, possible move, real opening.
with candidates as (
    select s.*, coalesce(l.same_company, false) as same_company, coalesce(l.other_company, false) as other_company
    from {{ ref('stg_sites') }} s
    join {{ ref('stg_companies') }} c on c.siren = s.siren and s.opened_on > c.created_on
    left join {{ ref('stg_site_links') }} l on l.siret = s.siret
    where s.opened_on between date '2024-01-01' and date '2026-12-01'
),
near as (
    select distinct n.siret
    from candidates n
    join {{ ref('stg_site_closures') }} k
      on k.siren = n.siren and k.siret <> n.siret and k.department = n.department
     and abs(datediff('day', k.closed_on, n.opened_on)) <= 90
)
select c.siren, c.siret, c.opened_on, c.department,
    case when same_company then 'move'
         when other_company then 'takeover'
         when near.siret is not null then 'possible_move'
         else 'real_opening' end as opening_type
from candidates c left join near on near.siret = c.siret
