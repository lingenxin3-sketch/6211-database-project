# AI Procurement & Replenishment Management System

PE6211 group project using a chemical manufacturer as the example. The prototype connects sales led production, raw material replenishment, an oil price scenario, purchase requests and supplier allocation.

## Run locally

Install Python 3.9 or newer and open a terminal in this folder.

macOS or Linux

~~~bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
~~~

Windows PowerShell

~~~powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m streamlit run app.py
~~~

Open the local URL shown in the terminal. Press Ctrl+C to stop the app.

## Demonstration

1. In the sidebar, adjust finished goods stock, committed production, raw stock, inbound quantities and the planning horizon.
2. Review Demand & stock for the forecast and replenishment calculation.
3. Open International oil forecast to see the seven day forecast, assumptions and advice on purchasing now or reviewing later.
4. In Purchase request, download the request or publish it within the demo session.
5. In Supplier decision, review eligible suppliers and confirm the allocation to feed the order back into inbound inventory. Clear session decisions to start again.

## Model and rules

- The sales forecast uses a bounded linear trend from the latest 14 daily observations. The displayed mean absolute error uses a rolling one day ahead backtest.
- Production is the larger of committed production and forecast sales less finished goods stock, with a minimum of zero. Raw demand applies the input usage rate.
- Base replenishment covers raw demand and safety stock after subtracting on hand stock and inbound within the horizon.
- The international oil forecast uses seven daily observations. A rise of at least 2% can add limited cover when assumed savings exceed holding cost and storage room is available. The sensitivity and price assumptions are adjustable.
- A fall of at least 2% can defer part of a regular order for later review. The check assumes uniform consumption and requires on hand stock to cover consumption until the delayed delivery plus safety stock. Undated inbound is excluded from this check. The delay is capped by the review period and the selected maximum delay.
- Emergency orders follow the base plan. Deferred quantities are excluded from the current purchase request and must be reviewed again before ordering.
- Suppliers must match material and grade and meet the delivery deadline. Regular mode uses the planning lead time as the deadline; emergency mode caps it at three days. Up to three suppliers receive target shares of 60%, 30% and 10%, subject to capacity. Remaining tonnes go to the cheapest available supplier.

## Data and limitations

The included CSV files are synthetic teaching data. Replace them in the sidebar using the same column names. Sales and oil data must be consecutive daily observations, with at least seven observations each and the same last date. Supplier quotes use one row per supplier.

The prototype covers one finished product and one raw material at a time. The oil forecast uses synthetic sample data, with no live market feed or validated chemical price model. Inventory checks use horizon totals and a conservative storage check. They do not model daily stock movements or arrival timing within the horizon.

Publishing and order confirmation are stored in Streamlit session memory. They do not contact suppliers or connect to an ERP. Confirmed orders are added to inbound for the same material and planning date. Manual inbound should exclude orders confirmed in the demo to avoid double counting.

## Project files

- `app.py` provides the Streamlit interface.
- `planning.py` contains forecast, replenishment and allocation logic.
- `sales_history.csv`, `oil_history.csv` and `sample_quotations.csv` contain synthetic inputs.
- `interface_fields.md` describes data fields.
- `product_backlog.md` contains the English backlog and user stories.
- `product_backlog_zh.md` contains the Chinese reference version.
