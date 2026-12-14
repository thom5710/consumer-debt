-- Urban metrics pivoted to one row per place (all residents), which is the shape the
-- county and state marts need. Community splits are kept as separate columns for collections only,
-- because that is the one gap the dashboard shows.
select
    geo_level,
    geo_code,
    max(edition)                                                                      as urban_edition,
    max(value) filter (where metric = 'totcoll'              and community = 'all')                  as pct_in_collections,
    max(value) filter (where metric = 'totcoll'              and community = 'communities_of_color') as pct_in_collections_coc,
    max(value) filter (where metric = 'totcoll'              and community = 'majority_white')       as pct_in_collections_white,
    max(value) filter (where metric = 'totcollpos_p50'       and community = 'all')                  as median_collections_usd,
    max(value) filter (where metric = 'medcoll'              and community = 'all')                  as pct_medical_collections,
    max(value) filter (where metric = 'carddelrate'          and community = 'all')                  as pct_card_delinquent,
    max(value) filter (where metric = 'autoretdelrate'       and community = 'all')                  as pct_auto_delinquent,
    max(value) filter (where metric = 'stddelderogofstdtot'  and community = 'all')                  as pct_student_delinquent,
    max(value) filter (where metric = 'stdtot'               and community = 'all')                  as pct_with_student_debt,
    max(value) filter (where metric = 'household_income_avg' and community = 'all')                  as avg_household_income,
    max(value) filter (where metric = 'poc'                  and community = 'all')                  as pct_people_of_color,
    max(value) filter (where metric = 'nohealthinsurance'    and community = 'all')                  as pct_uninsured,
    max(value) filter (where metric = 'poprural'             and community = 'all')                  as pct_rural
from {{ ref('stg_urban_debt') }}
group by geo_level, geo_code
