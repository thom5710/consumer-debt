-- Fed household debt-to-income ranges. Grain: geo_level x geo_code x year x qtr.
-- The Fed publishes a range, not a value. I add a readable label and an order so Tableau sorts the
-- legend correctly. The top range has no upper bound (null dti_high).
select
    geo_level,
    geo_code,
    year::integer                                   as year,
    qtr::integer                                    as qtr,
    dti_low::double                                 as dti_low,
    dti_high::double                                as dti_high,
    case
        when dti_high is null then printf('%.2f and up', dti_low)
        else printf('%.2f to %.2f', dti_low, dti_high)
    end                                             as dti_range_label,
    dense_rank() over (partition by geo_level, year, qtr order by dti_low)   as dti_range_rank
from {{ latest_raw('fed_dti') }}
