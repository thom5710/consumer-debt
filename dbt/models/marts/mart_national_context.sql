-- National context series, one row per quarter: how much of income goes to debt payments,
-- how much people are saving, and the share of consumers with a collection on their credit report.
with fred_q as (
    select
        date_trunc('quarter', obs_date)                                          as quarter_start,
        avg(value) filter (where series_id = 'TDSP')                             as debt_service_ratio,
        avg(value) filter (where series_id = 'PSAVERT')                          as personal_saving_rate,
        count(*) filter (where series_id = 'PSAVERT')                            as saving_months
    from {{ ref('stg_fred') }}
    group by 1
),

nyfed as (
    select
        quarter_end,
        max(value) filter (where measure = 'pct_consumers_in_collections') as pct_consumers_in_collections,
        max(value) filter (where measure = 'avg_collection_amount')        as avg_collection_amount_usd
    from {{ ref('stg_nyfed_national') }}
    group by quarter_end
)

select
    n.quarter_end,
    year(n.quarter_end)                                       as year,
    quarter(n.quarter_end)                                    as quarter,
    f.debt_service_ratio,
    -- Only report a quarterly saving rate when all three months are in.
    case when f.saving_months = 3 then f.personal_saving_rate end as personal_saving_rate,
    n.pct_consumers_in_collections,
    n.avg_collection_amount_usd
from nyfed as n
left join fred_q as f
    on f.quarter_start = date_trunc('quarter', n.quarter_end)
