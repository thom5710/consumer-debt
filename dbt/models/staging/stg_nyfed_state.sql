-- NY Fed state-level annual file (Q4 of each year). Grain: state_abbr x year x measure x debt_type.
-- Keeps the 50 states + DC and the national row ('US'). Puerto Rico is dropped: it has a broken series
-- in this file and the other sources don't cover it.
select
    state_abbr,
    year::integer                as year,
    measure,
    debt_type,
    value::double                as value,
    unit
from {{ latest_raw('nyfed_state') }}
where state_abbr <> 'PR'
