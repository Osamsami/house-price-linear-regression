import streamlit as st
from app.prediction import REQUIRED, InvalidInput, estimate, parameters

st.set_page_config(
    page_title="House Price Predictor",
    layout="wide"
)

FEATURE_INFO = {
    "MSSubClass": {
        "label": "Building Class",
        "description": "Represents house building type.",
        "range": "20 - 190",
        "example": 60
    },
    "LotFrontage": {
        "label": "Lot Frontage",
        "description": "Linear feet connected to street.",
        "range": "20 - 200",
        "example": 80
    },
    "LotArea": {
        "label": "Lot Area",
        "description": "Total land area of property.",
        "range": "1000 - 100000 sq ft",
        "example": 8500
    },
    "OverallQual": {
        "label": "Overall Quality",
        "description": "Material and finish quality.",
        "range": "1 - 10",
        "example": 7
    },
    "OverallCond": {
        "label": "Overall Condition",
        "description": "Overall house condition.",
        "range": "1 - 10",
        "example": 5
    },
    "YearBuilt": {
        "label": "Year Built",
        "description": "Year property was constructed.",
        "range": "1900 - 2025",
        "example": 2005
    },
}

try:
    params = parameters()
except RuntimeError:
    st.error("Model unavailable")
    st.stop()

st.title("House Price Predictor")
st.write("Historical Ames data. Omitted fields use training medians.")
options = sorted(set(params["bounds"]).difference(REQUIRED, {"Id"}))
extra = st.multiselect("Optional measurements", options, default=["GrLivArea"])
input_data = {}
for name in [*REQUIRED, *extra]:
    info = FEATURE_INFO.get(name, {})
    low, high = params["bounds"][name]
    input_data[name] = st.number_input(
        info.get("label", name), min_value=int(low), max_value=int(high),
        value=round(params["defaults"][name]), step=1, help=info.get("description")
    )

if st.button("Predict House Price", use_container_width=True):
    try:
        price = estimate(input_data)
        st.metric("Estimated sale price", f"${price:,.2f}")
        st.caption("Educational estimate based on historical sales. No appraisal.")
    except InvalidInput as error:
        st.warning(str(error))
    except RuntimeError:
        st.error("Model unavailable")
