-- No column that could hold a person's name may exist in any table.
-- depends_on: {{ ref('mart_signal_companies') }}
-- depends_on: {{ ref('mart_comparison_companies') }}
select table_name, column_name from information_schema.columns
where regexp_matches(lower(column_name), 'nom|prenom|name|personne|administration|address|adresse')
  and table_schema = '{{ target.schema }}'
