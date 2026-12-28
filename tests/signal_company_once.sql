select signal, siren from {{ ref('mart_signal_companies') }} group by 1, 2 having count(*) > 1
