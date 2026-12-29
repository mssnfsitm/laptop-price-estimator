import requests
import streamlit as st

from settings import get_settings

URL = f"{get_settings().api_url}/predict"

st.title("Laptop price estimator")

age_years = st.number_input("Laptop age", min_value=0, max_value=15, value=2)
ram_gb = st.number_input("Ram GB", min_value=4, max_value=128, value=16)
storage_gb = st.number_input("Storage GB", min_value=64, max_value=4096, value=512)
brand = st.selectbox("Brand", ["Lenovo", "Dell", "Asus", "HP", "Acer"])
condition = st.selectbox("Condition", ["good", "worn", "excellent"])

if st.button("Estimate price"):
    laptop = {
        "age_years": age_years,
        "ram_gb": ram_gb,
        "storage_gb": storage_gb,
        "brand": brand,
        "condition": condition,
    }
    try:
        response = requests.post(URL, json=laptop, timeout=5)
    except requests.exceptions.ConnectionError:
        st.error("The pricing service is not available. Try again later.")
        st.stop()
    except requests.exceptions.Timeout:
        st.error("The system is taking too long to respond")
        st.stop()

    if response.status_code == 200:
        price = response.json()["price_pln"]
        if price <= 0:
            st.warning("The model cannot price a laptop like this.")
        else:
            st.write("Estimated price:", price, "PLN")
    else:
        st.error(f"Error {response.status_code}: {response.json()['detail']}")
