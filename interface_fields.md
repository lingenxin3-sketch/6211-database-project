# Chemical procurement data fields

## Sales history

| Field | Type | Example |
|---|---|---|
| date | ISO date | 2026-12-10 |
| sales_t | nonnegative tonnes | 96 |

## Oil history

| Field | Type | Example |
|---|---|---|
| date | ISO date | 2026-12-10 |
| oil_usd_bbl | positive number | 80.2 |

Both histories require at least seven consecutive daily observations and the same final date. Sales are for one finished product.

## Supplier quotations

| Field | Type | Example |
|---|---|---|
| supplier | unique string | Supplier A |
| material | string | Naphtha |
| grade | string | Standard |
| price_sgd_t | positive number | 598 |
| lead_days | positive integer | 7 |
| capacity_t | nonnegative tonnes | 400 |

## Planning inputs

The sidebar accepts finished goods stock, committed production, raw stock, existing inbound, safety stock, usage per tonne of finished goods, storage capacity, lead time and review period. Quantities use tonnes. Existing inbound includes only arrivals within the planning horizon.

## Outputs and feedback

The purchase request contains material, grade, quantity in tonnes, delivery days, mode and planning date. It also records deferred tonnes and the number of days until review. Supplier allocation adds supplier, unit price, quantity and total cost in SGD.

The seven day oil forecast can increase the current order or defer a nonurgent portion. The delay check uses on hand stock, estimated uniform consumption and safety stock. Deferred quantities require a new review before ordering.

Confirmed demo allocations become inbound for the same material and planning date. Exclude these orders from the manually entered inbound quantity.
