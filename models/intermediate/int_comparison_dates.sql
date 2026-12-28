-- Every eligible company on the 15th of each month, with a flag when it had a signal in the 12 months before.
with m as (select unnest(generate_series(date '{{ var("window_start") }}' + 14, date '{{ var("window_end") }}', interval 1 month))::date as at_date),
f as (
    select 'contract' as signal, m.at_date, siren from m join {{ ref('stg_contracts') }} s on s.signal_on <= m.at_date and s.signal_on > m.at_date - interval 12 month
    union
    select 'capital_change', m.at_date, siren from m join {{ ref('stg_capital_changes') }} s on s.signal_on <= m.at_date and s.signal_on > m.at_date - interval 12 month
    union
    select 'management_change', m.at_date, siren from m join {{ ref('stg_management_changes') }} s on s.signal_on <= m.at_date and s.signal_on > m.at_date - interval 12 month
),
p as (select siren, at_date, bool_or(signal = 'contract') as c, bool_or(signal = 'capital_change') as k, bool_or(signal = 'management_change') as g from f group by 1, 2)
select c.siren, m.at_date, coalesce(p.c, false) as had_contract, coalesce(p.k, false) as had_capital_change, coalesce(p.g, false) as had_management_change
from {{ ref('stg_companies') }} c
join m on c.created_on <= m.at_date - interval 12 month and (c.closed_on is null or c.closed_on > m.at_date)
left join p on p.siren = c.siren and p.at_date = m.at_date
