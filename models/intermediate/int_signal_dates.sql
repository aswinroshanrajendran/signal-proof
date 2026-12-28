-- Third row type: the same contracts, dated on the day they became public (what a sales team could really see).
select signal, siren, signal_on as at_date from {{ ref('int_signals') }}
union all
select 'contract_published', siren, published_on
from {{ ref('int_signals') }}
where signal = 'contract' and published_on between signal_on and signal_on + interval 6 month
  and published_on <= date '{{ var("window_end") }}'
