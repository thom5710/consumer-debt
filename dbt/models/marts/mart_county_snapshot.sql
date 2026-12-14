-- One row per county: the latest Urban snapshot (August 2026 credit records) plus the latest
-- Q4 debt-to-income range. Feeds the county map and the income-vs-stress scatter.
with latest_dti_year as (
    select max(year) as year from {{ ref('mart_dti_year') }} where geo_level = 'county'
),

dti as (
    select fips, year as dti_year, dti_range_label, dti_range_rank, dti_low, dti_high
    from {{ ref('mart_dti_year') }}
    where geo_level = 'county' and year = (select year from latest_dti_year)
)

select
    g.fips                                         as county_fips,
    g.geo_name                                     as county_name,
    c.county_name                                  as county,          -- name only, for Tableau's County role
    g.state_fips,
    g.state_abbr,
    g.state_name,
    g.census_region,
    u.urban_edition,
    u.pct_in_collections,
    u.pct_in_collections_coc,
    u.pct_in_collections_white,
    u.median_collections_usd,
    u.pct_medical_collections,
    u.pct_card_delinquent,
    u.pct_auto_delinquent,
    u.pct_student_delinquent,
    u.pct_with_student_debt,
    u.avg_household_income,
    -- National income quintile among counties (1 = lowest fifth), for coloring the scatter.
    case when u.avg_household_income is not null
         then ntile(5) over (partition by (u.avg_household_income is not null) order by u.avg_household_income)
    end                                            as income_quintile,
    u.pct_people_of_color,
    u.pct_uninsured,
    u.pct_rural,
    d.dti_year,
    d.dti_range_label,
    d.dti_range_rank,
    d.dti_low,
    d.dti_high
from {{ ref('dim_geography') }} as g
join {{ ref('county_ref') }} as c
    on c.county_fips = g.fips
left join {{ ref('int_urban_wide') }} as u
    on u.geo_level = 'county' and u.geo_code = g.fips
left join dti as d
    on d.fips = g.fips
where g.geo_level = 'county'
