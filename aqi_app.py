import streamlit as st
from aqi_project import calculate_overall_aqi
from api_integration import CITIES, get_city_aqi

st.set_page_config(page_title="Live AQI Dashboard", layout="centered")
st.title("🌿 Air Quality Index Dashboard")

tab1, tab2 = st.tabs(["🌐 Live City Data", "🎛️ Manual Calculator"])


@st.cache_data(ttl=600)
def cached_city_aqi(city):
    return get_city_aqi(city)


with tab1:
    st.subheader("Real-Time City Air Quality")
    city_list = sorted(CITIES.keys())
    selected_city = st.selectbox("Select the City:", city_list)

    if st.button("Fetch Live AQI", use_container_width=True):
        with st.spinner(f"{selected_city} ka data fetch ho raha hai..."):
            response = cached_city_aqi(selected_city)

        if "error" in response:
            st.error(f"Error: {response['error']}")
        else:
            result = response["result"]

            if result["status"] == "error":
                st.warning(result["message"])
            else:
                aqi_val = result["aqi"]
                category = result["category"]
                prominent = result["prominent_pollutant"]

                colors = {
                    "Good": "#28a745",
                    "Satisfactory": "#8bc34a",
                    "Moderate": "#ffc107",
                    "Poor": "#fd7e14",
                    "Very Poor": "#dc3545",
                    "Severe": "#721c24",
                }
                bg_color = colors.get(category, "#333333")

                st.divider()
                st.metric(label=f"Overall AQI ({selected_city})", value=aqi_val)
                st.markdown(
                    f"<div style='background-color:{bg_color}; padding:10px; border-radius:6px; text-align:center; color:white; font-size:18px; font-weight:bold;'>Category: {category}</div>",
                    unsafe_allow_html=True,
                )
                st.write(f"**Dominant / Prominent Pollutant:** `{prominent}`")

                st.subheader("Live Pollutant Readings")
                st.json({k: v for k, v in response["readings"].items() if v is not None})

                st.subheader("Sub-Index Breakdown")
                st.bar_chart(result["all_sub_indices"])

with tab2:
    st.subheader("Manual Concentration Inputs")
    col1, col2 = st.columns(2)

    with col1:
        pm25 = st.number_input("PM2.5 (µg/m³)", min_value=0.0, max_value=500.0, value=60.0, step=1.0)
        pm10 = st.number_input("PM10 (µg/m³)", min_value=0.0, max_value=500.0, value=100.0, step=1.0)
        no2 = st.number_input("NO2 (µg/m³)", min_value=0.0, max_value=400.0, value=40.0, step=1.0)
        o3 = st.number_input("O3 (µg/m³)", min_value=0.0, max_value=800.0, value=50.0, step=1.0)

    with col2:
        co = st.number_input("CO (mg/m³)", min_value=0.0, max_value=50.0, value=1.5, step=0.1)
        so2 = st.number_input("SO2 (µg/m³)", min_value=0.0, max_value=1600.0, value=35.0, step=1.0)
        nh3 = st.number_input("NH3 (µg/m³)", min_value=0.0, max_value=1800.0, value=150.0, step=1.0)
        pb = st.number_input("Pb (µg/m³)", min_value=0.0, max_value=5.0, value=0.5, step=0.1)

    if st.button("Calculate Manual AQI", use_container_width=True):
        manual_readings = {
            "PM2.5": pm25,
            "PM10": pm10,
            "NO2": no2,
            "O3": o3,
            "CO": co,
            "SO2": so2,
            "NH3": nh3,
            "Pb": pb,
        }
        result = calculate_overall_aqi(manual_readings)

        if result["status"] == "error":
            st.warning(result["message"])
        else:
            overall_aqi = result["aqi"]
            category = result["category"]
            prominent = result["prominent_pollutant"]

            colors = {
                "Good": "#28a745",
                "Satisfactory": "#8bc34a",
                "Moderate": "#ffc107",
                "Poor": "#fd7e14",
                "Very Poor": "#dc3545",
                "Severe": "#721c24",
            }
            color = colors.get(category, "#333333")

            st.divider()
            st.metric(label="Overall AQI", value=overall_aqi)
            st.markdown(
                f"<div style='background-color:{color}; padding:10px; border-radius:6px; text-align:center; color:white; font-size:18px; font-weight:bold;'>Category: {category}</div>",
                unsafe_allow_html=True,
            )
            st.write(f"**Dominant Pollutant:** `{prominent}`")
            st.subheader("Sub-Index Breakdown")
            st.bar_chart(result["all_sub_indices"])