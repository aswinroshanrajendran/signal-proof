-- 6 full months plus 3 months for late registration must fit before the Sirene file date (1 Dec 2026).
select 1 where date '{{ var("window_end") }}' + interval 9 month > date '2026-12-01'
