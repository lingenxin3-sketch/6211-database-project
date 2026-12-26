from hashlib import sha256
from pathlib import Path

import pandas as pd
import streamlit as st

from planning import allocate, make_plan

ROOT = Path(__file__).parent
st.set_page_config(page_title="AI Chemical Procurement", layout="wide")
st.markdown("""
<style>
.block-container {max-width: 1180px; padding-top: 2rem;}
.hero {background:#12314b; color:white; padding:1.6rem 2rem; border-radius:14px; margin-bottom:1rem}
.hero h1 {color:white; margin:0; font-size:2rem}
.hero p {color:#d4e7f2; margin:.4rem 0 0}
</style>
<div class="hero"><h1>AI Procurement &amp; Replenishment</h1>
<p>Chemical manufacturing · Sales led production and supplier decisions</p></div>
""", unsafe_allow_html=True)
st.caption("PE6211 prototype · Synthetic data by default · Recommendations require human approval")


def load_table(upload, filename, columns, numeric, date_column=None):
    frame = pd.read_csv(upload if upload is not None else ROOT / filename)
    missing = set(columns) - set(frame.columns)
    if missing:
        raise ValueError(f"{filename}: missing columns {', '.join(sorted(missing))}")
    frame = frame[columns].copy()
    if frame.isna().any().any():
        raise ValueError(f"{filename}: missing values are not allowed.")
    for column in numeric:
        frame[column] = pd.to_numeric(frame[column], errors="raise")
        if not frame[column].map(lambda v: float("-inf") < v < float("inf") and v >= 0).all():
            raise ValueError(f"{filename}: {column} must contain finite nonnegative values.")
    if date_column:
        frame[date_column] = pd.to_datetime(frame[date_column], errors="raise").dt.normalize()
        frame = frame.sort_values(date_column)
        if frame[date_column].duplicated().any():
            raise ValueError(f"{filename}: duplicate dates.")
    return frame


with st.sidebar:
    st.header("Planning inputs")
    material = st.text_input("Raw material", "Naphtha")
    grade = st.selectbox("Required quality grade", ["Standard", "High purity"])
    mode = st.radio("Procurement mode", ["Regular", "Emergency"])
    lead = st.number_input("Planning lead time (days)", 1, 30, 7)
    review = st.number_input("Review period (days)", 1, 30, 7)
    st.caption("Emergency mode requires delivery within 3 days.")
    finished_stock = st.number_input("Finished goods stock (t)", 0.0, value=150.0)
    committed = st.number_input("Committed production in horizon (t)", 0.0, value=500.0)
    raw_stock = st.number_input("Raw material on hand (t)", 0.0, value=300.0)
    inbound = st.number_input("Existing inbound within horizon (t)", 0.0, value=100.0)
    safety = st.number_input("Raw safety stock (t)", 0.0, value=100.0)
    usage = st.number_input("Raw material per tonne of finished goods", 0.01, value=1.05, step=0.05)
    capacity = st.number_input("Raw storage capacity (t)", 1.0, value=2000.0)
    with st.expander("International oil forecast assumptions"):
        raw_price = st.number_input("Reference raw price (SGD/t)", 1.0, value=600.0)
        sensitivity = st.slider("Raw price sensitivity to oil", 0.0, 1.5, 0.5, 0.1)
        holding = st.number_input("Holding cost (SGD/t/day)", 0.0, value=0.5)
        extra_days = st.number_input("Maximum extra cover (days)", 1, 7, 3)
        delay_limit = st.number_input("Maximum review delay (days)", 1, 7, 3)
    with st.expander("Replace sample data"):
        sales_file = st.file_uploader("Daily sales CSV", type="csv")
        oil_file = st.file_uploader("Daily oil prices CSV", type="csv")
        quote_file = st.file_uploader("Supplier quotes CSV", type="csv")
        st.caption("Use the column names in the downloadable examples.")
        for filename in ["sales_history.csv", "oil_history.csv", "sample_quotations.csv"]:
            st.download_button(filename, (ROOT / filename).read_bytes(), filename, key=filename)

try:
    sales = load_table(sales_file, "sales_history.csv", ["date", "sales_t"], ["sales_t"], "date")
    oil = load_table(oil_file, "oil_history.csv", ["date", "oil_usd_bbl"], ["oil_usd_bbl"], "date")
    quotes = load_table(quote_file, "sample_quotations.csv",
                        ["supplier", "material", "grade", "price_sgd_t", "lead_days", "capacity_t"],
                        ["price_sgd_t", "lead_days", "capacity_t"])
    if len(sales) < 7 or len(oil) < 7 or (oil["oil_usd_bbl"] <= 0).any():
        raise ValueError("Provide at least 7 sales and oil observations, with positive oil prices.")
    if not sales["date"].diff().dropna().eq(pd.Timedelta(days=1)).all():
        raise ValueError("Sales history must contain consecutive daily observations.")
    oil = oil[oil["date"] <= sales["date"].iloc[-1]].tail(7)
    if len(oil) < 7 or oil["date"].iloc[-1] != sales["date"].iloc[-1] or not oil["date"].diff().dropna().eq(pd.Timedelta(days=1)).all():
        raise ValueError("Provide 7 consecutive daily oil prices up to the last sales date.")
    if (quotes["lead_days"] < 1).any() or (quotes["price_sgd_t"] <= 0).any():
        raise ValueError("Supplier lead times and prices must be positive.")
    if not quotes["lead_days"].map(lambda v: float(v).is_integer()).all():
        raise ValueError("Supplier lead times must be whole days.")
    if quotes["supplier"].duplicated().any():
        raise ValueError("Use one quotation per supplier in the prototype.")
except (ValueError, OSError, TypeError, pd.errors.ParserError) as exc:
    st.error(str(exc))
    st.stop()

as_of = sales["date"].iloc[-1]
scope = f"{material.strip()}|{as_of.date()}"
if "orders" not in st.session_state:
    st.session_state.orders = {}
    st.session_state.requests = {}
deadline = min(lead, 3) if mode == "Emergency" else lead
horizon = lead + review
confirmed = [o for o in st.session_state.orders.values()
             if o["scope"] == scope and o["lead_days"] <= horizon]
feedback = sum(o["quantity_t"] for o in confirmed)
plan = make_plan(sales["sales_t"].tolist(), oil["oil_usd_bbl"].tolist(),
                 lead=lead, review=review, finished_stock=finished_stock,
                 committed_production=committed, raw_stock=raw_stock,
                 inbound=inbound + feedback, safety=safety, usage=usage,
                 capacity=capacity, raw_price=raw_price, holding_cost=holding,
                 sensitivity=sensitivity, extra_days=extra_days, emergency=mode == "Emergency",
                 delay_limit=delay_limit)
available_quotes = quotes.copy()
for order in confirmed:
    mask = available_quotes["supplier"] == order["supplier"]
    available_quotes.loc[mask, "capacity_t"] = (
        available_quotes.loc[mask, "capacity_t"] - order["quantity_t"]
    ).clip(lower=0)
orders, shortfall = allocate(available_quotes.to_dict("records"), material.strip(), grade, deadline, plan["quantity"])
st.caption(f"Planning date {as_of.date()} · Horizon {horizon} days · Confirmed session inbound {feedback:,.0f} t")
overview, oil_tab, request_tab, supplier_tab = st.tabs(
    ["Demand & stock", "International oil forecast", "Purchase request", "Supplier decision"])

with overview:
    a, b, c, d = st.columns(4)
    a.metric("Forecast sales", f'{plan["sales_total"]:,.0f} t')
    b.metric("Production required", f'{plan["production"]:,.0f} t')
    c.metric("Base replenishment", f'{plan["base"]:,.0f} t')
    d.metric("Suggested order", f'{plan["quantity"]:,.0f} t')
    history = sales.tail(14).set_index("date")[["sales_t"]].rename(columns={"sales_t": "Actual sales"})
    future = pd.DataFrame({"Forecast sales": plan["daily"]},
                          index=pd.date_range(as_of + pd.Timedelta(days=1), periods=horizon))
    st.line_chart(pd.concat([history, future]))
    st.caption("Sales forecast uses a bounded linear trend over the latest 14 days. "
               f'One day ahead backtest MAE: {plan["mae"]:.1f} t.')
    st.write(f'Raw material demand {plan["raw_need"]:,.1f} t · Safety stock {safety:,.1f} t '
             f'· Available and inbound {raw_stock + inbound + feedback:,.1f} t')
    st.caption("Production is the larger of forecast sales less finished stock and committed production. "
               "Raw demand equals production × usage. Base order covers raw demand plus safety stock less available and inbound stock.")
    st.write(f'Order now {plan["quantity"]:,.0f} t · Review later {plan["deferred"]:,.0f} t '
             f'· Early cover {plan["extra"]:,.0f} t')
    if plan["capacity_warning"]:
        st.warning("Conservative storage check exceeds capacity. Adjust the plan before issuing a request.")

with oil_tab:
    st.metric("7 day oil trend estimate", f'{plan["oil_change"]:+.1%}')
    chart = pd.DataFrame({"Estimated USD/bbl": plan["oil_forecast"]},
                         index=pd.date_range(as_of + pd.Timedelta(days=1), periods=7))
    st.line_chart(chart)
    st.write(f'Estimated raw price change S${plan["estimated_gain"]:+.2f}/t · '
             f'Extra holding cost S${plan["estimated_holding"]:.2f}/t')
    if plan["deferred"]:
        review_date = (as_of + pd.Timedelta(days=plan["delay_days"])).date()
        st.info(f'Review {plan["deferred"]:,.0f} t again on {review_date}. '
                "Confirm stock and supplier lead times before ordering.")
    elif plan["extra"]:
        st.success(f'Consider buying {plan["extra"]:,.0f} t of additional cover now.')
    elif plan["oil_change"] <= -0.02 and mode == "Regular":
        st.info("Oil is forecast to fall. Current stock coverage does not support delaying the base order.")
    elif mode == "Emergency":
        st.info("Emergency procurement follows the base plan regardless of the oil forecast.")
    else:
        st.info("Follow the base replenishment plan.")
    st.caption("A bounded trend on seven daily oil observations provides a scenario. "
               "A rise of at least 2% can add cover when estimated savings exceed holding cost. "
               "A fall of at least 2% can defer nonurgent volume up to the selected delay limit and review period. "
               "The delay check assumes uniform consumption and excludes undated inbound. "
               "Emergency orders follow the base plan. Oil is a proxy and sensitivity is an assumption.")

request = pd.DataFrame([{
    "material": material.strip(), "grade": grade, "quantity_t": plan["quantity"],
    "delivery_days": deadline, "mode": mode, "planning_date": str(as_of.date()),
    "deferred_t": plan["deferred"], "review_after_days": plan["delay_days"]
}])
request_id = sha256((request.to_csv(index=False) + str(plan["base"]) + str(plan["extra"])).encode()).hexdigest()
with request_tab:
    st.subheader("Purchase request")
    st.dataframe(request, hide_index=True, use_container_width=True)
    st.download_button("Download request CSV", request.to_csv(index=False), "purchase_request.csv", "text/csv")
    if st.button("Publish request in demo", disabled=plan["quantity"] == 0 or plan["capacity_warning"]):
        st.session_state.requests[request_id] = request.iloc[0].to_dict()
    if request_id in st.session_state.requests:
        st.success("Request published in this session.")
    st.caption("Demo publishing stores the request in this browser session. No supplier notification is sent.")

with supplier_tab:
    st.subheader("Supplier allocation")
    st.caption("Filter by material, quality and delivery deadline. Target split is 60% / 30% / 10% "
               "across the three lowest prices, subject to capacity. Remaining volume goes to the cheapest available supplier.")
    if orders:
        order_frame = pd.DataFrame(orders)
        st.dataframe(order_frame, hide_index=True, use_container_width=True)
        st.metric("Quoted order cost", f'S${order_frame["cost_sgd"].sum():,.2f}')
        st.download_button("Download allocation CSV", order_frame.to_csv(index=False), "supplier_allocation.csv", "text/csv")
    if shortfall:
        st.warning(f"{shortfall:,.0f} t cannot be allocated under the current constraints.")
    if st.button("Confirm allocation and update inbound",
                 disabled=not orders or request_id not in st.session_state.requests
                 or any(key.startswith(request_id + ":") for key in st.session_state.orders)
                 or plan["capacity_warning"]):
        for i, order in enumerate(orders):
            st.session_state.orders[f"{request_id}:{i}"] = {**order, "scope": scope}
        st.rerun()
    if confirmed:
        st.write("Confirmed inbound in this planning horizon")
        st.dataframe(pd.DataFrame(confirmed), hide_index=True, use_container_width=True)
    if st.button("Clear session decisions"):
        st.session_state.orders = {}
        st.session_state.requests = {}
        st.rerun()
