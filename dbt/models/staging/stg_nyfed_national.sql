-- NY Fed quarterly report, national. Grain: quarter_end x measure x debt_type.
-- I drop the workbook's "Total" balance column (an Excel formula, mostly unreadable) and rebuild it in the mart.
select
    quarter_end::date            as quarter_end,
    measure,
    debt_type,
    value::double                as value,
    unit,
    release
from {{ latest_raw('nyfed_national') }}
where not (measure = 'balance' and debt_type = 'all')
