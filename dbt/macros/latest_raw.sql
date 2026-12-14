{#
  Read the newest snapshot of a raw source.
  Pull scripts write data/raw/<source>_<YYYYMMDD>.parquet and never overwrite older pulls,
  so this reads every snapshot and keeps only rows from the most recent pull date.
#}
{% macro latest_raw(source) %}
(
    select * exclude (pulled_on), pulled_on
    from read_parquet('{{ var("raw_dir") }}/{{ source }}_*.parquet')
    where pulled_on = (
        select max(pulled_on) from read_parquet('{{ var("raw_dir") }}/{{ source }}_*.parquet')
    )
)
{% endmacro %}
