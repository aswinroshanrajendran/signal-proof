-- First signal in 12 months, inside the window, for a company at least 12 months old and still active.
with s as (
    select 'contract' as signal, siren, signal_on, published_on from {{ ref('stg_contracts') }}
    union all
    select 'capital_change', siren, signal_on, signal_on from {{ ref('stg_capital_changes') }}
    union all
    select 'management_change', siren, signal_on, signal_on from {{ ref('stg_management_changes') }}
),
g as (select *, lag(signal_on) over (partition by signal, siren order by signal_on) as previous_on from s)
select g.signal, g.siren, min(signal_on) as signal_on, arg_min(published_on, signal_on) as published_on
from g join {{ ref('stg_companies') }} c on c.siren = g.siren
where signal_on between date '{{ var("window_start") }}' and date '{{ var("window_end") }}'
  and (previous_on is null or previous_on < signal_on - interval 12 month)
  and c.created_on <= signal_on - interval 12 month
  and (c.closed_on is null or c.closed_on > signal_on)
group by 1, 2
