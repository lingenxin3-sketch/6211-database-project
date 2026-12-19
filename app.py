from pathlib import Path

import streamlit as st

st.set_page_config(page_title="AI Procurement Advisor", layout="wide")

st.markdown(
    """
    <style>
    .block-container {max-width: 1120px; padding-top: 2.5rem;}
    .workspace-header {
        background: #122846;
        color: white;
        padding: 1.7rem 2rem;
        border-radius: 14px;
        margin-bottom: 1.5rem;
    }
    .workspace-header h1 {
        color: white;
        font-size: 2rem;
        margin: 0 0 .35rem 0;
    }
    .workspace-header p {color: #d4e2f3; margin: 0;}
    div[data-testid="stForm"] {border-color: #d5dfeb;}
    div[data-testid="stFileUploader"] section {background: #f1f5fa;}
    .stButton button[kind="primary"] {
        background: #17365e;
        border-color: #17365e;
        color: white;
    }
    </style>
    <div class="workspace-header">
        <h1>AI Procurement Advisor</h1>
        <p>Supplier quotation comparison for wholesale buyers</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.form("purchase_requirements"):
    st.subheader("Purchase requirements")
    product = st.text_input("Product", value="Industrial Bearings")
    quantity_column, deadline_column = st.columns(2)
    with quantity_column:
        quantity = st.number_input("Quantity", min_value=1, value=1000, step=1)
    with deadline_column:
        deadline = st.number_input("Delivery deadline (days)", min_value=1, value=14, step=1)
    priority = st.selectbox("Purchase priority", ["Lowest total cost", "Fastest delivery"])

    st.subheader("Supplier quotations")
    quotations = st.file_uploader(
        "Upload quotation files",
        type=["csv", "xlsx", "pdf"],
        accept_multiple_files=True,
    )
    submitted = st.form_submit_button("Review requirements", type="primary")

if submitted:
    if not product.strip():
        st.error("Please enter a product name.")
        st.stop()

    st.subheader("Requirement summary")
    st.write({
        "product": product.strip(),
        "quantity": quantity,
        "deadline_days": deadline,
        "priority": priority,
        "quotation_files": [file.name for file in quotations],
    })
    if not quotations:
        st.info("You can review requirements now. Upload quotations before comparing suppliers.")

sample_path = Path(__file__).parent / "sample_quotations.csv"
st.download_button(
    "Download sample quotations",
    data=sample_path.read_bytes(),
    file_name=sample_path.name,
    mime="text/csv",
)
