with w as (select distinct siren from {{ ref('stg_contracts') }} where signal_on between '2025-01-01' and '2026-04-30')
select 1 from w left join {{ source('raw', 'ul') }} u using (siren) having avg((u.siren is not null)::int) < 0.95
