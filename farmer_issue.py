import streamlit as st
from PIL import Image
import requests
import json
import os
from datetime import datetime, timedelta
import pandas as pd

# ------------------ CONFIG ------------------
st.set_page_config(page_title="NutriAI - Farmer Advisory", layout="centered")
st.title("🌾 NutriAI - AI Precision Nutrient Advisor")
st.markdown("**Practical image-based monitoring for Indian farmers**")

# Simple user session
if "username" not in st.session_state:
    st.session_state.username = None

# ------------------ LOGIN ------------------
if not st.session_state.username:
    st.subheader("Farmer Login / Sign Up")
    name = st.text_input("Enter your name or phone number")
    if st.button("Login / Start"):
        st.session_state.username = name
        st.success(f"Welcome, {name}!")
        st.rerun()
    st.stop()

st.sidebar.success(f"Logged in as: {st.session_state.username}")

# ------------------ TABS ------------------
tab1, tab2, tab3 = st.tabs(["New Monitoring", "My History", "About"])

# ------------------ NEW MONITORING TAB ------------------
with tab1:
    st.subheader("New Field Monitoring (Every 3 days)")
    
    crop = st.selectbox("Select Crop", ["Rice", "Wheat", "Maize", "Potato", "Pulses", "Vegetables"])
    location = st.text_input("Your District / Village (for weather)", "Patna, Bihar")
    monitoring_date = st.date_input("Monitoring Date", datetime.today())
    
    st.markdown("**Upload Photos (5 each)**")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        crop_images = st.file_uploader("5 Crop Photos", type=["jpg","jpeg","png"], accept_multiple_files=True)
    with col2:
        soil_images = st.file_uploader("5 Soil Photos", type=["jpg","jpeg","png"], accept_multiple_files=True)
    with col3:
        weather_images = st.file_uploader("5 Weather/Sky Photos (5 directions)", type=["jpg","jpeg","png"], accept_multiple_files=True)
    
    if st.button("Analyze with AI", type="primary"):
        if len(crop_images) >= 5 and len(soil_images) >= 5 and len(weather_images) >= 5:
            # Simple mock AI analysis
            st.info("AI Analyzing images + weather data...")
            
            # Mock weather fetch using Open-Meteo (example coords for Patna)
            try:
                # You can improve this by adding lat/lon input
                weather_resp = requests.get("https://api.open-meteo.com/v1/forecast?latitude=25.59&longitude=85.13&current=temperature_2m,relative_humidity_2m,rain")
                weather_data = weather_resp.json()
                temp = weather_data["current"]["temperature_2m"]
                humidity = weather_data["current"]["relative_humidity_2m"]
                rain = weather_data["current"].get("rain", 0)
            except:
                temp, humidity, rain = 28, 65, 0
            
            # Very basic image analysis (color average)
            def avg_green(image):
                img = Image.open(image)
                data = img.getdata()
                green = sum(pixel[1] for pixel in data) / len(data)
                return green
            
            crop_green = sum(avg_green(img) for img in crop_images[:5]) / 5
            soil_dark = sum(Image.open(img).convert("L").getdata() for img in soil_images[:5]) / (5 * 255)  # rough darkness
            
            # Rule-based recommendation
            issues = []
            rec = ""
            if crop_green < 100:
                issues.append("Possible Nitrogen deficiency (yellowing leaves)")
                rec = "Apply Urea @ 45-60 kg N/ha in split doses."
            elif humidity < 50 and rain == 0:
                issues.append("Irrigation needed - soil appears dry")
                rec += "\nIrrigate immediately."
            else:
                issues.append("Crop looks healthy")
                rec = "Maintain current practices. Monitor again after 3 days."
            
            subsidy_info = {
                "Urea": "Heavily subsidized. MRP ≈ ₹266 per 45 kg bag (2025-26). Huge government support.",
                "DAP": "Subsidy ≈ ₹29,805 per tonne (Rabi 2025-26 NBS rates).",
                "MOP": "Subsidy as per current NBS (low MRP for farmers)."
            }
            
            st.success("**AI Analysis Complete**")
            st.write(f"**Crop Health**: {'Good' if crop_green > 100 else 'Needs attention'}")
            st.write(f"**Current Weather**: {temp}°C, Humidity {humidity}%, Rain {rain} mm")
            st.write("**Detected Issues**: " + ", ".join(issues))
            st.write("**Recommendation**: " + rec)
            st.info("**Subsidy Info**: " + subsidy_info.get(rec.split()[0] if rec else "Urea", subsidy_info["Urea"]))
            
            # Save to history
            record = {
                "date": str(monitoring_date),
                "crop": crop,
                "location": location,
                "issues": issues,
                "recommendation": rec
            }
            if "history" not in st.session_state:
                st.session_state.history = []
            st.session_state.history.append(record)
            st.success("Monitoring saved!")
        else:
            st.error("Please upload at least 5 images in each category.")

# ------------------ HISTORY TAB ------------------
with tab2:
    st.subheader("Monitoring History")
    if "history" in st.session_state and st.session_state.history:
        df = pd.DataFrame(st.session_state.history)
        st.dataframe(df)
    else:
        st.info("No monitoring records yet. Start with 'New Monitoring' tab.")

# ------------------ ABOUT TAB ------------------
with tab3:
    st.markdown("""
    ### How this works
    - Take photos every **3 days** from 5 different spots.
    - Upload here → AI analyses crop health, soil condition & weather impact.
    - Gets **personalized fertilizer + irrigation advice** + **subsidy information**.
    - Fully offline-capable in future versions.
    
    This directly implements the **AI + Management** solution from the NCATM 2026 abstract in a practical way for small farmers.
    """)

st.caption("Prototype by Grok • For demonstration • Can be upgraded to full production app")