"""Simple Streamlit dashboard for vehicle inventory."""
import streamlit as st
import pandas as pd
import requests
from datetime import datetime

# API base URL
API_URL = "http://localhost:8000"

st.set_page_config(page_title="Vehicle Inventory Dashboard", layout="wide")

st.title("🚗 Vehicle Inventory Management Dashboard")

# Sidebar
st.sidebar.header("Controls")

if st.sidebar.button("🔄 Trigger Sync"):
    with st.spinner("Triggering sync..."):
        response = requests.post(f"{API_URL}/trigger-sync")
        if response.status_code == 200:
            st.sidebar.success("Sync triggered successfully!")
        else:
            st.sidebar.error("Failed to trigger sync")

# Main content
col1, col2, col3 = st.columns(3)

# Sync Status
try:
    sync_response = requests.get(f"{API_URL}/sync-status")
    if sync_response.status_code == 200:
        sync_data = sync_response.json()
        
        with col1:
            st.metric("Total Active Vehicles", sync_data.get('total_active', 0))
        
        with col2:
            st.metric("Vehicles Added", sync_data.get('vehicles_added', 0))
        
        with col3:
            st.metric("Vehicles Removed", sync_data.get('vehicles_removed', 0))
        
        if sync_data.get('last_sync'):
            st.info(f"Last sync: {sync_data['last_sync']}")
except Exception as e:
    st.error(f"Could not fetch sync status: {e}")

# ML Metrics
st.subheader("📊 ML Model Performance")
try:
    ml_response = requests.get(f"{API_URL}/ml-metrics")
    if ml_response.status_code == 200:
        ml_data = ml_response.json()
        
        if ml_data.get('model_trained'):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("MAE", f"${ml_data.get('mae', 0):.2f}")
            
            with col2:
                st.metric("RMSE", f"${ml_data.get('rmse', 0):.2f}")
            
            with col3:
                st.metric("R² Score", f"{ml_data.get('r2_score', 0):.4f}")
        else:
            st.warning("ML model not trained yet")
except Exception as e:
    st.error(f"Could not fetch ML metrics: {e}")

# Vehicle List
st.subheader("🚙 Vehicle Inventory")

try:
    vehicles_response = requests.get(f"{API_URL}/vehicles")
    if vehicles_response.status_code == 200:
        vehicles = vehicles_response.json()
        
        if vehicles:
            df = pd.DataFrame(vehicles)
            
            # Select columns to display
            display_cols = ['vin', 'title', 'year', 'mileage', 'price', 'predicted_price', 'fuel_type', 'transmission']
            display_cols = [col for col in display_cols if col in df.columns]
            
            st.dataframe(df[display_cols], use_container_width=True)
            
            # Price comparison chart
            if 'price' in df.columns and 'predicted_price' in df.columns:
                st.subheader("💰 Price Comparison")
                
                chart_data = df[['price', 'predicted_price']].dropna()
                if not chart_data.empty:
                    st.line_chart(chart_data)
        else:
            st.info("No vehicles in inventory")
except Exception as e:
    st.error(f"Could not fetch vehicles: {e}")
    st.info("Make sure the API server is running: python api.py")

# Footer
st.markdown("---")
st.markdown("Vehicle Inventory Management System | DreamTech AI Solutions")
