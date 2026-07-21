"""
SmartServe - Intelligent Food Redistribution System
Complete Streamlit Application with Authentication & Dynamic Features
"""

import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go
from streamlit_option_menu import option_menu
import folium
from streamlit_folium import folium_static
from geopy.distance import geodesic
import hashlib

# Page configuration
st.set_page_config(
    page_title="SmartServe - Food Redistribution System",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better visuals
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        color: white;
    }
    .metric-card {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .auth-container {
        max-width: 500px;
        margin: 0 auto;
        padding: 2rem;
        background: white;
        border-radius: 10px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.1);
        border: 1px solid #e0e0e0;
    }
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 5px;
        padding: 0.5rem 1rem;
        font-weight: bold;
        transition: all 0.3s ease;
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 10px rgba(0,0,0,0.2);
    }
    .success-message {
        background-color: #d4edda;
        color: #155724;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
        border-left: 4px solid #28a745;
    }
    .accepted-card {
        background: linear-gradient(135deg, #d4edda 0%, #c3e6cb 100%);
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 1rem;
        border-left: 4px solid #28a745;
    }
    .completed-card {
        background: linear-gradient(135deg, #e2e3e5 0%, #d6d8db 100%);
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 1rem;
        border-left: 4px solid #6c757d;
    }
    .pending-card {
        background: linear-gradient(135deg, #fff3cd 0%, #ffeeba 100%);
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 1rem;
        border-left: 4px solid #ffc107;
    }
    div[data-testid="stExpander"] div[role="button"] p {
        font-size: 1.2rem;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
def init_session_state():
    """Initialize all session state variables"""
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'user_role' not in st.session_state:
        st.session_state.user_role = None
    if 'user_id' not in st.session_state:
        st.session_state.user_id = None
    if 'username' not in st.session_state:
        st.session_state.username = None
    if 'show_register' not in st.session_state:
        st.session_state.show_register = False
    if 'notification' not in st.session_state:
        st.session_state.notification = None
    
    # Users database
    if 'users' not in st.session_state:
        st.session_state.users = {
            "donor1": {
                "username": "donor1",
                "password": hashlib.sha256("donor123".encode()).hexdigest(),
                "role": "Donor",
                "name": "Spice Garden Restaurant",
                "email": "donor1@example.com"
            },
            "ngo1": {
                "username": "ngo1",
                "password": hashlib.sha256("ngo123".encode()).hexdigest(),
                "role": "NGO",
                "name": "Hope Orphanage",
                "email": "ngo1@example.com"
            },
            "donor2": {
                "username": "donor2",
                "password": hashlib.sha256("donor456".encode()).hexdigest(),
                "role": "Donor",
                "name": "Green Bites Cafe",
                "email": "donor2@example.com"
            },
            "ngo2": {
                "username": "ngo2",
                "password": hashlib.sha256("ngo456".encode()).hexdigest(),
                "role": "NGO",
                "name": "Elder Care Home",
                "email": "ngo2@example.com"
            }
        }
    
    # Donors data
    if 'donors' not in st.session_state:
        st.session_state.donors = [
            {
                "id": 1,
                "user_id": "donor1",
                "name": "Spice Garden Restaurant",
                "lat": 28.6139,
                "lon": 77.2090,
                "address": "Connaught Place, New Delhi",
                "type": "Restaurant",
                "contact": "+91-9876543210"
            },
            {
                "id": 2,
                "user_id": "donor2",
                "name": "Green Bites Cafe",
                "lat": 28.6280,
                "lon": 77.2090,
                "address": "Rajouri Garden, New Delhi",
                "type": "Restaurant",
                "contact": "+91-9876543211"
            },
            {
                "id": 3,
                "user_id": None,
                "name": "Grand Hotel",
                "lat": 28.5920,
                "lon": 77.2200,
                "address": "Saket, New Delhi",
                "type": "Hotel",
                "contact": "+91-9876543212"
            },
            {
                "id": 4,
                "user_id": None,
                "name": "Sunshine Bakery",
                "lat": 28.6000,
                "lon": 77.2300,
                "address": "Lajpat Nagar, New Delhi",
                "type": "Bakery",
                "contact": "+91-9876543213"
            }
        ]
    
    # NGOs data
    if 'ngos' not in st.session_state:
        st.session_state.ngos = [
            {
                "id": 1,
                "user_id": "ngo1",
                "name": "Hope Orphanage",
                "lat": 28.6200,
                "lon": 77.2150,
                "address": "Karol Bagh, New Delhi",
                "capacity": 50,
                "contact": "+91-9876543214",
                "food_preference": ["Rice", "Curry", "Bread"]
            },
            {
                "id": 2,
                "user_id": "ngo2",
                "name": "Elder Care Home",
                "lat": 28.5900,
                "lon": 77.2000,
                "address": "Vasant Kunj, New Delhi",
                "capacity": 30,
                "contact": "+91-9876543215",
                "food_preference": ["Rice", "Curry", "Vegetables"]
            },
            {
                "id": 3,
                "user_id": None,
                "name": "Children's Foundation",
                "lat": 28.6350,
                "lon": 77.2200,
                "address": "Rohini, New Delhi",
                "capacity": 75,
                "contact": "+91-9876543216",
                "food_preference": ["Rice", "Packed Food", "Snacks"]
            },
            {
                "id": 4,
                "user_id": None,
                "name": "Old Age Shelter",
                "lat": 28.6050,
                "lon": 77.2050,
                "address": "South Extension, New Delhi",
                "capacity": 40,
                "contact": "+91-9876543217",
                "food_preference": ["Curry", "Bread", "Vegetables"]
            },
            {
                "id": 5,
                "user_id": None,
                "name": "Mid-Day Meal Program",
                "lat": 28.6150,
                "lon": 77.2250,
                "address": "Mayur Vihar, New Delhi",
                "capacity": 100,
                "contact": "+91-9876543218",
                "food_preference": ["Rice", "Curry", "Fresh Vegetables"]
            }
        ]
    
    # Donations data
    if 'donations' not in st.session_state:
        st.session_state.donations = []
    
    # Food safety rules
    if 'food_safety_rules' not in st.session_state:
        st.session_state.food_safety_rules = {
            "Rice": {"max_hours": 4, "category": "cooked", "description": "Cooked rice"},
            "Curry": {"max_hours": 6, "category": "cooked", "description": "Vegetable/meat curry"},
            "Bread": {"max_hours": 12, "category": "bakery", "description": "Fresh bread"},
            "Refrigerated Food": {"max_hours": 8, "category": "refrigerated", "description": "Cold stored food"},
            "Fresh Vegetables": {"max_hours": 24, "category": "fresh", "description": "Raw vegetables"},
            "Packed Food": {"max_hours": 48, "category": "packed", "description": "Sealed packaged food"},
            "Fruits": {"max_hours": 12, "category": "fresh", "description": "Fresh fruits"},
            "Snacks": {"max_hours": 8, "category": "snacks", "description": "Fried/baked snacks"},
            "Dairy Products": {"max_hours": 4, "category": "perishable", "description": "Milk, yogurt, etc."}
        }
    
    # Location history
    if 'location_history' not in st.session_state:
        st.session_state.location_history = []

# Authentication functions
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def authenticate_user(username, password):
    if username in st.session_state.users:
        if st.session_state.users[username]["password"] == hash_password(password):
            return True
    return False

def login():
    st.markdown('<div class="auth-container">', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.title("🍽️ SmartServe")
        st.markdown("<h3 style='text-align: center;'>Intelligent Food Redistribution System</h3>", unsafe_allow_html=True)
        st.markdown("---")
        
        username = st.text_input("Username", placeholder="Enter your username")
        password = st.text_input("Password", type="password", placeholder="Enter your password")
        
        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            if st.button("🔐 Login", use_container_width=True):
                if authenticate_user(username, password):
                    st.session_state.authenticated = True
                    st.session_state.user_id = username
                    st.session_state.username = st.session_state.users[username]["name"]
                    st.session_state.user_role = st.session_state.users[username]["role"]
                    st.success(f"Welcome back, {st.session_state.username}!")
                    st.rerun()
                else:
                    st.error("❌ Invalid username or password")
        
        with col_btn2:
            if st.button("📝 Register", use_container_width=True):
                st.session_state.show_register = True
                st.rerun()
        
        st.markdown("---")
        st.markdown("### Demo Credentials")
        st.info("**Donor:** donor1 / donor123\n\n**NGO:** ngo1 / ngo123")
    
    st.markdown('</div>', unsafe_allow_html=True)

def register():
    st.markdown('<div class="auth-container">', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.title("📝 Register New User")
        st.markdown("---")
        
        username = st.text_input("Username", placeholder="Choose a username")
        name = st.text_input("Organization/Restaurant Name", placeholder="Your name or organization name")
        email = st.text_input("Email", placeholder="your@email.com")
        password = st.text_input("Password", type="password", placeholder="Choose a password")
        confirm_password = st.text_input("Confirm Password", type="password", placeholder="Confirm your password")
        role = st.selectbox("Register as", ["Donor", "NGO"])
        
        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            if st.button("✅ Register", use_container_width=True):
                if username in st.session_state.users:
                    st.error("❌ Username already exists")
                elif password != confirm_password:
                    st.error("❌ Passwords do not match")
                elif not username or not password or not name:
                    st.error("❌ Please fill all required fields")
                elif len(password) < 6:
                    st.error("❌ Password must be at least 6 characters")
                else:
                    st.session_state.users[username] = {
                        "username": username,
                        "password": hash_password(password),
                        "role": role,
                        "name": name,
                        "email": email
                    }
                    
                    if role == "Donor":
                        new_id = len(st.session_state.donors) + 1
                        st.session_state.donors.append({
                            "id": new_id,
                            "user_id": username,
                            "name": name,
                            "lat": 28.6139,
                            "lon": 77.2090,
                            "address": "Please update your location",
                            "type": "Restaurant",
                            "contact": email
                        })
                    else:
                        new_id = len(st.session_state.ngos) + 1
                        st.session_state.ngos.append({
                            "id": new_id,
                            "user_id": username,
                            "name": name,
                            "lat": 28.6139,
                            "lon": 77.2090,
                            "address": "Please update your location",
                            "capacity": 50,
                            "contact": email,
                            "food_preference": ["Rice", "Curry"]
                        })
                    
                    st.success("✅ Registration successful! Please login.")
                    st.session_state.show_register = False
                    st.rerun()
        
        with col_btn2:
            if st.button("← Back to Login", use_container_width=True):
                st.session_state.show_register = False
                st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)

# Helper functions
def calculate_safe_time(food_type, cooking_time):
    rule = st.session_state.food_safety_rules.get(food_type, {"max_hours": 4})
    max_hours = rule["max_hours"]
    cooking_datetime = datetime.strptime(cooking_time, "%Y-%m-%d %H:%M")
    current_time = datetime.now()
    elapsed_hours = (current_time - cooking_datetime).total_seconds() / 3600
    remaining_hours = max(0, max_hours - elapsed_hours)
    
    if remaining_hours > 2:
        status = "Safe"
    elif remaining_hours > 0:
        status = "Critical"
    else:
        status = "Expired"
    
    return remaining_hours, status

def find_nearby_ngos(donor_lat, donor_lon, radius_km=10):
    nearby = []
    for ngo in st.session_state.ngos:
        if ngo.get("lat") and ngo.get("lon"):
            try:
                distance = geodesic((donor_lat, donor_lon), (ngo["lat"], ngo["lon"])).kilometers
                if distance <= radius_km:
                    nearby.append({**ngo, "distance": round(distance, 2)})
            except:
                continue
    return sorted(nearby, key=lambda x: x["distance"])

def find_nearby_donors(ngo_lat, ngo_lon, radius_km=10):
    nearby = []
    for donor in st.session_state.donors:
        if donor.get("lat") and donor.get("lon"):
            try:
                distance = geodesic((ngo_lat, ngo_lon), (donor["lat"], donor["lon"])).kilometers
                if distance <= radius_km:
                    nearby.append({**donor, "distance": round(distance, 2)})
            except:
                continue
    return sorted(nearby, key=lambda x: x["distance"])

def update_location(role, location_name, lat, lon, address):
    if role == "Donor":
        for donor in st.session_state.donors:
            if donor["user_id"] == st.session_state.user_id:
                donor["name"] = location_name
                donor["lat"] = lat
                donor["lon"] = lon
                donor["address"] = address
                return True
    else:
        for ngo in st.session_state.ngos:
            if ngo["user_id"] == st.session_state.user_id:
                ngo["name"] = location_name
                ngo["lat"] = lat
                ngo["lon"] = lon
                ngo["address"] = address
                return True
    return False

def get_user_data(role):
    if role == "Donor":
        for donor in st.session_state.donors:
            if donor["user_id"] == st.session_state.user_id:
                return donor
    else:
        for ngo in st.session_state.ngos:
            if ngo["user_id"] == st.session_state.user_id:
                return ngo
    return None

def donor_dashboard():
    user_data = get_user_data("Donor")
    
    st.markdown('<div class="main-header">', unsafe_allow_html=True)
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        st.title(f"🍽️ Welcome, {user_data['name']}")
        st.markdown("### Share Food, Save Lives")
    with col2:
        donor_donations = [d for d in st.session_state.donations if d.get('donor_id') == st.session_state.user_id]
        st.metric("Your Donations", len(donor_donations))
    with col3:
        total_meals = sum([d.get('meals', 0) for d in donor_donations])
        st.metric("Meals Provided", total_meals)
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Show notification if exists
    if st.session_state.notification:
        st.markdown(f'<div class="success-message">🎉 {st.session_state.notification}</div>', unsafe_allow_html=True)
        st.session_state.notification = None
    
    # Location Management
    with st.expander("📍 Manage Your Location", expanded=True):
        col1, col2 = st.columns(2)
        with col1:
            location_name = st.text_input("Location Name", value=user_data.get('name', ''))
            address = st.text_area("Full Address", value=user_data.get('address', ''))
            lat = st.number_input("Latitude", value=user_data.get('lat', 28.6139), format="%.6f")
            lon = st.number_input("Longitude", value=user_data.get('lon', 77.2090), format="%.6f")
        
        with col2:
            st.markdown("### Map Preview")
            m = folium.Map(location=[lat, lon], zoom_start=14)
            folium.Marker([lat, lon], popup=location_name, icon=folium.Icon(color="green")).add_to(m)
            folium_static(m, width=400, height=300)
        
        if st.button("💾 Update Location", use_container_width=True):
            if update_location("Donor", location_name, lat, lon, address):
                st.success("✅ Location updated successfully!")
                st.rerun()
    
    # Post Donation
    with st.expander("📝 Post New Food Donation", expanded=True):
        col1, col2 = st.columns(2)
        
        with col1:
            food_type = st.selectbox("🍲 Food Type", list(st.session_state.food_safety_rules.keys()))
            quantity_kg = st.number_input("📦 Quantity (kg)", min_value=0.5, value=2.0, step=0.5)
            meals_estimate = int(quantity_kg * 4)
            st.info(f"🍽️ Approximately {meals_estimate} meals")
            cooking_time = st.datetime_input("⏰ Cooking Time", value=datetime.now() - timedelta(hours=1))
        
        with col2:
            cooking_time_str = cooking_time.strftime("%Y-%m-%d %H:%M")
            remaining_hours, status = calculate_safe_time(food_type, cooking_time_str)
            
            if status == "Safe":
                st.success(f"✅ Safe to donate - {remaining_hours:.1f} hours remaining")
            elif status == "Critical":
                st.warning(f"⚠️ Critical - Only {remaining_hours:.1f} hours left!")
            else:
                st.error("❌ Food has expired - Cannot donate")
            
            description = st.text_area("📝 Description", placeholder="Food description...")
            pickup_notes = st.text_area("🚚 Pickup Instructions")
        
        # Nearby NGOs
        st.markdown("### 🔍 Nearby NGOs")
        radius = st.slider("Search Radius (km)", 5, 20, 10, key="donor_radius")
        nearby_ngos = find_nearby_ngos(user_data['lat'], user_data['lon'], radius)
        
        if nearby_ngos:
            st.success(f"✅ Found {len(nearby_ngos)} NGOs within {radius}km!")
            
            # Map
            m = folium.Map(location=[user_data['lat'], user_data['lon']], zoom_start=13)
            folium.Marker([user_data['lat'], user_data['lon']], popup=f"Donor: {user_data['name']}", 
                         icon=folium.Icon(color="green")).add_to(m)
            for ngo in nearby_ngos:
                folium.Marker([ngo["lat"], ngo["lon"]], popup=f"{ngo['name']}<br>{ngo['distance']}km",
                             icon=folium.Icon(color="blue")).add_to(m)
            folium_static(m, width=700, height=400)
            
            # NGO List
            for ngo in nearby_ngos:
                col1, col2, col3 = st.columns([2, 1, 1])
                with col1:
                    st.markdown(f"**{ngo['name']}**")
                    st.caption(f"📍 {ngo['address']} | 📏 {ngo['distance']}km")
                with col2:
                    st.caption(f"👥 Capacity: {ngo['capacity']}")
                with col3:
                    if status != "Expired":
                        if st.button(f"📤 Send to {ngo['name'][:10]}", key=f"donate_{ngo['id']}"):
                            donation = {
                                "id": len(st.session_state.donations) + 1,
                                "donor_id": st.session_state.user_id,
                                "donor_name": user_data['name'],
                                "ngo_id": ngo['id'],
                                "ngo_name": ngo['name'],
                                "food_type": food_type,
                                "quantity_kg": quantity_kg,
                                "meals": meals_estimate,
                                "description": description,
                                "pickup_notes": pickup_notes,
                                "cooking_time": cooking_time_str,
                                "remaining_hours": remaining_hours,
                                "status": "Pending",
                                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
                                "accepted_by": None,
                                "accepted_time": None
                            }
                            st.session_state.donations.append(donation)
                            st.success(f"✅ Donation sent to {ngo['name']}!")
                            st.balloons()
                            st.rerun()
                st.divider()
    
    # Display Donations with Status
    donor_donations = [d for d in st.session_state.donations if d.get('donor_id') == st.session_state.user_id]
    
    if donor_donations:
        st.markdown("## 📋 Your Donations")
        
        # Separate donations by status
        pending = [d for d in donor_donations if d['status'] == 'Pending']
        accepted = [d for d in donor_donations if d['status'] == 'Accepted']
        completed = [d for d in donor_donations if d['status'] == 'Completed']
        
        # Show Accepted Donations with Thank You Message
        if accepted:
            st.markdown("### ✅ Accepted Donations")
            for donation in accepted:
                with st.container():
                    st.markdown(f"""
                    <div class="accepted-card">
                        <h4>🎉 Thank You! Your donation has been accepted!</h4>
                        <p><strong>🍽️ Food:</strong> {donation['food_type']} - {donation['quantity_kg']} kg ({donation['meals']} meals)</p>
                        <p><strong>🏢 Accepted by:</strong> {donation.get('ngo_name', 'NGO')}</p>
                        <p><strong>📅 Accepted on:</strong> {donation.get('accepted_time', donation['timestamp'])}</p>
                        <p><strong>🚚 Pickup Instructions:</strong> {donation.get('pickup_notes', 'Will be coordinated')}</p>
                        <p style="color: #28a745; font-weight: bold;">🌟 Your generosity is making a difference! The food will help feed those in need.</p>
                    </div>
                    """, unsafe_allow_html=True)
        
        # Show Pending Donations
        if pending:
            st.markdown("### ⏳ Pending Donations")
            for donation in pending:
                with st.container():
                    st.markdown(f"""
                    <div class="pending-card">
                        <p><strong>🍽️ {donation['food_type']}</strong> - {donation['quantity_kg']} kg ({donation['meals']} meals)</p>
                        <p><strong>⏰ Time Left:</strong> {donation['remaining_hours']:.1f} hours</p>
                        <p><strong>📍 NGO:</strong> {donation['ngo_name']}</p>
                        <p><em>Waiting for NGO to accept...</em></p>
                    </div>
                    """, unsafe_allow_html=True)
        
        # Show Completed Donations
        if completed:
            st.markdown("### ✅ Completed Donations")
            for donation in completed[-5:]:
                with st.container():
                    st.markdown(f"""
                    <div class="completed-card">
                        <p><strong>🍽️ {donation['food_type']}</strong> - {donation['quantity_kg']} kg ({donation['meals']} meals)</p>
                        <p><strong>🏢 Delivered to:</strong> {donation['ngo_name']}</p>
                        <p><strong>📅 Completed on:</strong> {donation.get('completed_time', donation['timestamp'])}</p>
                        <p>✨ Thank you for helping reduce food waste!</p>
                    </div>
                    """, unsafe_allow_html=True)

def ngo_dashboard():
    user_data = get_user_data("NGO")
    
    st.markdown('<div class="main-header">', unsafe_allow_html=True)
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        st.title(f"🏢 Welcome, {user_data['name']}")
        st.markdown("### Receive & Distribute Food")
    with col2:
        pending_count = len([d for d in st.session_state.donations if d.get('status') == 'Pending'])
        st.metric("Available Donations", pending_count)
    with col3:
        my_accepted = len([d for d in st.session_state.donations if d.get('ngo_id') == user_data['id'] and d.get('status') == 'Accepted'])
        st.metric("My Accepted", my_accepted)
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Location Management
    with st.expander("📍 Manage Your Location", expanded=True):
        col1, col2 = st.columns(2)
        with col1:
            location_name = st.text_input("Organization Name", value=user_data.get('name', ''))
            address = st.text_area("Full Address", value=user_data.get('address', ''))
            capacity = st.number_input("👥 Capacity", value=user_data.get('capacity', 50), min_value=10, step=10)
            lat = st.number_input("Latitude", value=user_data.get('lat', 28.6139), format="%.6f")
            lon = st.number_input("Longitude", value=user_data.get('lon', 77.2090), format="%.6f")
        
        with col2:
            m = folium.Map(location=[lat, lon], zoom_start=14)
            folium.Marker([lat, lon], popup=location_name, icon=folium.Icon(color="blue")).add_to(m)
            folium_static(m, width=400, height=300)
        
        if st.button("💾 Update Location", use_container_width=True):
            if update_location("NGO", location_name, lat, lon, address):
                for ngo in st.session_state.ngos:
                    if ngo["user_id"] == st.session_state.user_id:
                        ngo["capacity"] = capacity
                st.success("✅ Location updated!")
                st.rerun()
    
    # Nearby Donors
    st.markdown("### 🔍 Nearby Food Donors")
    radius = st.slider("Search Radius (km)", 5, 20, 10, key="ngo_radius")
    nearby_donors = find_nearby_donors(user_data['lat'], user_data['lon'], radius)
    
    if nearby_donors:
        st.success(f"✅ Found {len(nearby_donors)} donors within {radius}km!")
        m = folium.Map(location=[user_data['lat'], user_data['lon']], zoom_start=13)
        folium.Marker([user_data['lat'], user_data['lon']], popup=f"NGO: {user_data['name']}", 
                     icon=folium.Icon(color="blue")).add_to(m)
        for donor in nearby_donors:
            folium.Marker([donor["lat"], donor["lon"]], popup=f"{donor['name']}<br>{donor['distance']}km",
                         icon=folium.Icon(color="green")).add_to(m)
        folium_static(m, width=700, height=400)
    
    # AVAILABLE FOOD DONATIONS WITH ACCEPT BUTTON
    st.markdown("---")
    st.markdown("## 🍲 Available Food Donations")
    st.markdown("### Click the **ACCEPT DONATION** button to claim a donation")
    
    pending_donations = [d for d in st.session_state.donations if d.get('status') == 'Pending']
    
    if pending_donations:
        for donation in pending_donations:
            with st.container():
                st.markdown("---")
                col1, col2, col3, col4 = st.columns([2, 1.5, 1.5, 1.5])
                
                with col1:
                    st.markdown(f"### 🍽️ {donation['food_type']}")
                    st.markdown(f"**Quantity:** {donation['quantity_kg']} kg")
                    st.markdown(f"**Meals:** {donation['meals']} meals")
                    st.markdown(f"**Donor:** {donation['donor_name']}")
                    if donation.get('description'):
                        st.caption(f"📝 {donation['description'][:80]}")
                
                with col2:
                    st.markdown("**⏰ Food Safety**")
                    if donation['remaining_hours'] > 2:
                        st.success(f"✅ Safe - {donation['remaining_hours']:.1f} hours left")
                    elif donation['remaining_hours'] > 0:
                        st.warning(f"⚠️ Critical - {donation['remaining_hours']:.1f} hours left")
                    else:
                        st.error("❌ Expired")
                    st.markdown(f"**📅 Posted:** {donation['timestamp'][:10]}")
                
                with col3:
                    st.markdown("**📍 Pickup Info**")
                    if donation.get('pickup_notes'):
                        st.caption(f"🚚 {donation['pickup_notes'][:60]}")
                    else:
                        st.caption("No special instructions")
                
                with col4:
                    st.markdown("**🎯 Action**")
                    if donation['remaining_hours'] > 0:
                        if st.button(f"✅ ACCEPT DONATION", key=f"accept_{donation['id']}", use_container_width=True):
                            # Update donation status
                            donation['status'] = "Accepted"
                            donation['ngo_id'] = user_data['id']
                            donation['ngo_name'] = user_data['name']
                            donation['accepted_time'] = datetime.now().strftime("%Y-%m-%d %H:%M")
                            
                            # Set notification for donor
                            st.session_state.notification = f"Your donation of {donation['food_type']} ({donation['quantity_kg']} kg) has been accepted by {user_data['name']}! Thank you for your generosity!"
                            
                            st.success(f"✅ You accepted donation from {donation['donor_name']}!")
                            st.info(f"📞 Thank you message has been sent to the donor!")
                            st.balloons()
                            st.rerun()
                    else:
                        st.button("❌ EXPIRED", disabled=True, key=f"expired_{donation['id']}", use_container_width=True)
    else:
        st.info("📭 No pending donations available. Check back later!")
    
    # My Accepted Donations
    st.markdown("---")
    st.markdown("## ✅ My Accepted Donations (Pending Pickup)")
    
    my_accepted = [d for d in st.session_state.donations 
                  if d.get('ngo_id') == user_data['id'] and d.get('status') == 'Accepted']
    
    if my_accepted:
        for donation in my_accepted:
            with st.container():
                st.markdown("---")
                col1, col2, col3 = st.columns([2, 1.5, 1.5])
                
                with col1:
                    st.markdown(f"**{donation['food_type']}** - {donation['quantity_kg']} kg")
                    st.markdown(f"**Donor:** {donation['donor_name']}")
                    st.markdown(f"**Meals:** {donation['meals']}")
                
                with col2:
                    st.markdown("**⏰ Status**")
                    st.warning("🟡 Waiting for pickup")
                    if donation['remaining_hours'] > 0:
                                            st.caption(f"Food safe for: {donation['remaining_hours']:.1f} more hours")
                
                with col3:
                    if st.button(f"📦 MARK AS RECEIVED", key=f"complete_{donation['id']}", use_container_width=True):
                        donation['status'] = "Completed"
                        donation['completed_time'] = datetime.now().strftime("%Y-%m-%d %H:%M")
                        
                        # Set notification for donor about completion
                        st.session_state.notification = f"Great news! Your donation of {donation['food_type']} has been received by {user_data['name']}. Thank you for making a difference! 🎉"
                        
                        st.success("🎉 Donation received! Thank you for helping reduce food waste!")
                        st.balloons()
                        st.rerun()
    else:
        st.info("No accepted donations waiting for pickup")
    
    # Completed Donations
    st.markdown("---")
    st.markdown("## 📜 Completed Donations History")
    
    my_completed = [d for d in st.session_state.donations 
                   if d.get('ngo_id') == user_data['id'] and d.get('status') == 'Completed']
    
    if my_completed:
        for donation in my_completed[-5:]:
            st.markdown(f"✅ **{donation['food_type']}** - {donation['quantity_kg']} kg from {donation['donor_name']} completed on {donation.get('completed_time', donation['timestamp'][:10])}")
    else:
        st.info("No completed donations yet")

def impact_dashboard():
    st.markdown("---")
    st.markdown("## 🌍 Global Impact")
    
    total_donations = len(st.session_state.donations)
    total_meals = sum([d.get('meals', 0) for d in st.session_state.donations])
    total_kg = sum([d.get('quantity_kg', 0) for d in st.session_state.donations])
    completed = len([d for d in st.session_state.donations if d.get('status') == 'Completed'])
    accepted = len([d for d in st.session_state.donations if d.get('status') == 'Accepted'])
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("🍽️ Total Donations", total_donations)
    with col2:
        st.metric("🥘 Meals Saved", f"{total_meals:,}")
    with col3:
        st.metric("📦 Food Rescued (kg)", f"{total_kg:.0f}")
    with col4:
        co2_saved = total_kg * 2.5
        st.metric("🌱 CO₂ Reduced (kg)", f"{co2_saved:.0f}")
    
    # Second row of metrics
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("✅ Completed Donations", completed)
    with col2:
        st.metric("🟡 Accepted (Pending)", accepted)
    with col3:
        if total_donations > 0:
            success_rate = (completed / total_donations * 100)
            st.metric("📈 Success Rate", f"{success_rate:.0f}%")
    
    if st.session_state.donations:
        status_counts = {}
        for d in st.session_state.donations:
            status = d.get('status', 'Pending')
            status_counts[status] = status_counts.get(status, 0) + 1
        
        fig = px.pie(values=list(status_counts.values()), names=list(status_counts.keys()), 
                     title="Donations by Status", color_discrete_sequence=px.colors.qualitative.Set3)
        st.plotly_chart(fig, use_container_width=True)
        
        # Recent activity
        st.markdown("---")
        st.markdown("### 📊 Recent Activity")
        recent_df = pd.DataFrame(st.session_state.donations[-10:])
        if not recent_df.empty:
            recent_df = recent_df[['food_type', 'quantity_kg', 'meals', 'donor_name', 'ngo_name', 'status', 'timestamp']]
            recent_df.columns = ['Food Type', 'Quantity (kg)', 'Meals', 'Donor', 'NGO', 'Status', 'Time']
            st.dataframe(recent_df, use_container_width=True, hide_index=True)

def main():
    init_session_state()
    
    if not st.session_state.authenticated:
        if st.session_state.show_register:
            register()
        else:
            login()
    else:
        with st.sidebar:
            st.title(f"👋 {st.session_state.username}")
            st.markdown(f"**Role:** {st.session_state.user_role}")
            st.markdown("---")
            
            if st.session_state.user_role == "Donor":
                user_donations = [d for d in st.session_state.donations if d.get('donor_id') == st.session_state.user_id]
                pending = len([d for d in user_donations if d.get('status') == 'Pending'])
                accepted = len([d for d in user_donations if d.get('status') == 'Accepted'])
                completed = len([d for d in user_donations if d.get('status') == 'Completed'])
                
                st.metric("📤 Your Donations", len(user_donations))
                st.metric("🍽️ Meals Donated", sum([d.get('meals', 0) for d in user_donations]))
                st.markdown("---")
                st.markdown("**Status Breakdown:**")
                st.markdown(f"🟡 Pending: {pending}")
                st.markdown(f"✅ Accepted: {accepted}")
                st.markdown(f"🎉 Completed: {completed}")
            else:
                ngo_data = get_user_data("NGO")
                if ngo_data:
                    available = len([d for d in st.session_state.donations if d.get('status') == 'Pending'])
                    my_accepted = len([d for d in st.session_state.donations if d.get('ngo_id') == ngo_data['id'] and d.get('status') == 'Accepted'])
                    my_completed = len([d for d in st.session_state.donations if d.get('ngo_id') == ngo_data['id'] and d.get('status') == 'Completed'])
                    
                    st.metric("🍲 Available Donations", available)
                    st.metric("📦 My Accepted", my_accepted)
                    st.metric("✅ My Completed", my_completed)
            
            st.markdown("---")
            if st.button("🚪 Logout", use_container_width=True):
                for key in ['authenticated', 'user_role', 'user_id', 'username', 'notification']:
                    if key in st.session_state:
                        del st.session_state[key]
                st.rerun()
        
        # Main content based on role
        if st.session_state.user_role == "Donor":
            donor_dashboard()
        else:
            ngo_dashboard()
        
        # Show global impact dashboard
        impact_dashboard()
        
        # Footer
        st.markdown("---")
        st.markdown("""
        <div style="text-align: center; padding: 2rem; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 10px; margin-top: 2rem;">
            <h4 style="color: white;">SmartServe - Intelligent Food Redistribution System</h4>
            <p style="color: white;">Reducing Food Waste Using Smart Matching & Spoilage Estimation</p>
            <p style="color: white; font-size: 0.8rem;">© 2024 SmartServe | Making Every Meal Count</p>
        </div>
        """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
                    