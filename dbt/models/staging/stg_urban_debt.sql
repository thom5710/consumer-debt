-- Urban Institute Debt in America (one snapshot). Grain: geo_level x geo_code x metric x community.
-- Urban publishes shares as fractions; I convert them to percent here so every rate in the
-- project is on the same 0-100 scale. Dollar amounts pass through unchanged.
-- 'NA' values (suppressed: fewer than 50 people, or no such communities) stay null.
select
    u.geo_level,
    case when u.geo_code = 'USA' then '00' else u.geo_code end   as geo_code,
    u.metric,
    u.community,
    round(case when m.unit = 'share' then u.value * 100 else u.value end, 3) as value,
    case when m.unit = 'share' then 'percent' else m.unit end     as unit,
    u.edition
from {{ latest_raw('urban_debt') }} as u
left join {{ ref('urban_metric_ref') }} as m using (metric)
