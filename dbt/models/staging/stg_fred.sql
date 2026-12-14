-- FRED national series. Grain: series_id x obs_date.
select
    series_id,
    obs_date::date   as obs_date,
    value::double    as value
from {{ latest_raw('fred') }}
