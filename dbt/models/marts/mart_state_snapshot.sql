-- One row per state plus the nation ('00'): the latest Urban snapshot. Used for state labels,
-- tooltips and national reference lines on the county views.
select
    coalesce(g.state_fips, '00')               as state_fips,
    coalesce(g.state_abbr, 'US')               as state_abbr,
    coalesce(g.state_name, 'United States')    as state_name,
    coalesce(g.census_region, 'National')      as census_region,
    u.urban_edition,
    u.pct_in_collections,
    u.pct_in_collections_coc,
    u.pct_in_collections_white,
    u.median_collections_usd,
    u.pct_medical_collections,
    u.pct_card_delinquent,
    u.pct_auto_delinquent,
    u.pct_student_delinquent,
    u.avg_household_income,
    u.pct_uninsured
from {{ ref('int_urban_wide') }} as u
left join {{ ref('dim_geography') }} as g
    on g.geo_level = 'state' and g.fips = u.geo_code
where u.geo_level = 'state'
