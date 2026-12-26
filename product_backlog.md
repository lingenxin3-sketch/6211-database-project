# AI Procurement & Replenishment Management System

Draft for group review · Chemical manufacturing case

## Product goal

Help a chemical manufacturer plan raw material purchases from sales and production needs, manage inventory investment and compare supplier offers. International oil price forecasts influence the timing and quantity of replenishment. All orders require human confirmation.

## Prioritized backlog

| Rank | Feature | Priority |
|---:|---|---|
| 1 | Sales history and demand forecast | Must |
| 2 | Production and raw material requirement calculation | Must |
| 3 | Inventory and replenishment planning | Must |
| 4 | Oil price forecasting and purchase timing advice | Must |
| 5 | Purchase request generation | Must |
| 6 | Supplier qualification and allocation | Must |
| 7 | Emergency and quality requirements | Must |
| 8 | Order feedback to inbound inventory | Must |
| 9 | CSV export of requests and allocations | Could |
| 10 | Forecast error and decision explanation | Could |

## Priority user stories

### 1. Demand forecast

As a planner, I want to forecast sales from daily history so that I can estimate production needs.

Acceptance criteria

- Accept at least seven consecutive daily sales observations.
- Show historical sales, forecast sales and rolling one day ahead mean absolute error.

### 2. Production and material requirements

As a production planner, I want to account for finished stock and committed production so that I can estimate raw material consumption.

Acceptance criteria

- Use the larger of net forecast sales and committed production, with a minimum of zero.
- Multiply production by the material usage rate.

### 3. Replenishment planning

As an inventory planner, I want to calculate an order quantity so that I can cover demand and safety stock.

Acceptance criteria

- Subtract on hand stock and inbound within the horizon from raw demand plus safety stock.
- Show a warning when the conservative storage check exceeds capacity.
- Show the oil scenario assumptions and any additional cover separately.

### 4. Oil price forecasting and purchase timing

As a purchasing planner, I want to see how the oil price forecast changes the replenishment recommendation so that I can assess early or delayed purchases.

Acceptance criteria

- Show the seven day oil forecast, estimated raw price change and assumptions.
- When the forecast rises at least 2%, suggest extra cover only if estimated savings exceed holding costs and storage permits.
- When the forecast falls at least 2%, suggest reviewing a nonurgent portion later only if stock covers estimated consumption until the delayed delivery and safety stock.
- Keep emergency orders on the base plan and show deferred volume and the review date separately.

### 5. Purchase request

As a buyer, I want a request with material, quantity, grade and deadline so that I can review it before publication.

Acceptance criteria

- Generate a request from the current recommendation.
- Allow CSV download and simulated publication after review.

### 6. Supplier allocation

As a buyer, I want to compare eligible suppliers so that I can allocate purchases within quality, time and capacity constraints.

Acceptance criteria

- Rank matching suppliers by price and target 60% / 30% / 10% for the top three.
- Respect supplier capacity and show any unallocated quantity.
- Support a three day emergency deadline and record confirmed orders as inbound in the demo session.

## Scope

The prototype uses one finished product and one raw material. Forecasts and oil scenarios use transparent linear trends. Deferred volume is a proposal for later review and requires a fresh inventory and lead time check. Sample data is synthetic. Publication and confirmation are simulated in session memory. Live market feeds, ERP integration and production scheduling remain future work.
