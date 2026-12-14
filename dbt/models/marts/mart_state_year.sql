-- State trends by debt type, Q4 of each year, 2003 on. Grain: state_fips x year x debt_type.
-- Includes a national row (state_abbr 'US', state_fips '00') so Tableau can draw a reference line.
with pivoted as (
    select
        state_abbr,
        year,
        debt_type,
        max(value) filter (where measure = 'balance_per_capita') as balance_per_capita_usd,
        max(value) filter (where measure = 'pct_balance_90plus') as pct_balance_90plus
    from {{ ref('stg_nyfed_state') }}
    where measure in ('balance_per_capita', 'pct_balance_90plus')
    group by state_abbr, year, debt_type
)

select
    coalesce(g.state_fips, '00')                 as state_fips,
    p.state_abbr,
    coalesce(g.state_name, 'United States')      as state_name,
    coalesce(g.census_region, 'National')        as census_region,
    p.year,
    p.debt_type,
    d.debt_type_label,
    p.balance_per_capita_usd,
    p.pct_balance_90plus
from pivoted as p
left join {{ ref('dim_geography') }} as g
    on g.geo_level = 'state' and g.state_abbr = p.state_abbr
left join {{ ref('debt_type_ref') }} as d using (debt_type)
