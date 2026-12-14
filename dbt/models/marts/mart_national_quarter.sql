-- National trend by debt type, 2003 to the latest NY Fed quarter.
-- Grain: quarter_end x debt_type. This feeds dashboard view 1 ("Is it getting worse?").
with pivoted as (
    select
        quarter_end,
        debt_type,
        max(value) filter (where measure = 'balance')                as balance_trillions,
        max(value) filter (where measure = 'pct_balance_90plus')     as pct_balance_90plus,
        max(value) filter (where measure = 'pct_new_serious_delinq') as pct_new_serious_delinq
    from {{ ref('stg_nyfed_national') }}
    where measure in ('balance', 'pct_balance_90plus', 'pct_new_serious_delinq')
    group by quarter_end, debt_type
),

-- Rebuild the "all debt" balance from its parts (the workbook's Total column is a formula).
totals as (
    select quarter_end, sum(balance_trillions) as total_balance
    from pivoted
    where debt_type <> 'all'
    group by quarter_end
)

select
    p.quarter_end,
    year(p.quarter_end)                                     as year,
    quarter(p.quarter_end)                                  as quarter,
    p.debt_type,
    d.debt_type_label,
    d.sort_order,
    round(case when p.debt_type = 'all' then t.total_balance else p.balance_trillions end, 4) as balance_trillions,
    p.pct_balance_90plus,
    p.pct_new_serious_delinq
from pivoted as p
left join totals as t using (quarter_end)
left join {{ ref('debt_type_ref') }} as d using (debt_type)
