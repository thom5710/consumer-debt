-- Household debt-to-income range for each state and county at Q4 of each year (1999 on).
-- Grain: geo_level x fips x year. Q4 matches the NY Fed state file's timing.
select
    f.geo_level,
    f.geo_code                     as fips,
    g.geo_name,
    g.state_abbr,
    g.census_region,
    f.year,
    f.dti_low,
    f.dti_high,
    f.dti_range_label,
    f.dti_range_rank
from {{ ref('stg_fed_dti') }} as f
join {{ ref('dim_geography') }} as g
    on g.geo_level = f.geo_level and g.fips = f.geo_code
where f.qtr = 4
  and f.geo_level in ('state', 'county')
  and f.year >= 2003   -- match the NY Fed series start
