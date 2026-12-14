-- One row per state and per county, with the same keys Project 8 uses (Census FIPS).
-- geo_key is unique across levels: 'S01' for Alabama, 'C01001' for Autauga County.
select
    'S' || s.state_fips      as geo_key,
    'state'                  as geo_level,
    s.state_fips             as fips,
    s.state_name             as geo_name,
    s.state_fips,
    s.state_abbr,
    s.state_name,
    s.census_region
from {{ ref('state_ref') }} as s

union all

select
    'C' || c.county_fips,
    'county',
    c.county_fips,
    c.county_name || ', ' || s.state_abbr,
    s.state_fips,
    s.state_abbr,
    s.state_name,
    s.census_region
from {{ ref('county_ref') }} as c
join {{ ref('state_ref') }} as s using (state_fips)
