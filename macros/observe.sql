{# Measures each (company, date) row: sites, earlier openings, and what happened 6 months before and after. #}
{% macro observe(base) %}
with sites as (
    select b.siren, b.at_date,
        count(*) filter (s.opened_on <= b.at_date and (s.closed_on is null or s.closed_on > b.at_date)) as sites_now,
        count(*) filter (s.opened_on <= b.at_date - interval 6 month and (s.closed_on is null or s.closed_on > b.at_date - interval 6 month)) as sites_before,
        count(*) filter (s.opened_on <= b.at_date + interval 6 month and (s.closed_on is null or s.closed_on > b.at_date + interval 6 month)) as sites_after
    from {{ base }} b join {{ ref('stg_sites') }} s on s.siren = b.siren
    group by 1, 2
),
openings as (
    select b.siren, b.at_date,
        bool_or(o.opened_on > b.at_date) as opened_after,
        bool_or(o.opened_on <= b.at_date and o.opened_on > b.at_date - interval 6 month) as opened_before,
        bool_or(o.opened_on <= b.at_date) as opened_prior_12m
    from {{ base }} b
    join {{ ref('int_openings') }} o on o.siren = b.siren and o.opening_type = 'real_opening'
     and o.opened_on > b.at_date - interval 12 month and o.opened_on <= b.at_date + interval 6 month
    group by 1, 2
)
select b.*, date_trunc('month', b.at_date)::date as month,
    c.sector, c.size_code, coalesce(r.region, '?') as region, coalesce(h.department, '?') as department,
    case when s.sites_now <= 1 then '1' when s.sites_now <= 3 then '2-3' when s.sites_now <= 10 then '4-10' else '11+' end as sites_band,
    case when s.sites_before <= 1 then '1' when s.sites_before <= 3 then '2-3' when s.sites_before <= 10 then '4-10' else '11+' end as sites_band_before,
    s.sites_now, s.sites_before, s.sites_after,
    coalesce(o.opened_prior_12m, false) as opened_prior_12m,
    coalesce(o.opened_after, false) as opened_after,
    coalesce(o.opened_before, false) as opened_before,
    s.sites_after > s.sites_now as more_sites_after
from {{ base }} b
join sites s on s.siren = b.siren and s.at_date = b.at_date
join {{ ref('stg_companies') }} c on c.siren = b.siren
left join openings o on o.siren = b.siren and o.at_date = b.at_date
left join {{ ref('stg_sites') }} h on h.siret = c.head_office_siret
left join {{ ref('department_region') }} r on r.department = h.department
where s.sites_now >= 1
{% endmacro %}
