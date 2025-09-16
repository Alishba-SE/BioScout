# app.py
import streamlit as st
import pandas as pd

from data_importer import refresh_observation_data, import_inaturalist_data, import_gbif_data
from config import ISLAMABAD_BOUNDS
import os
from utils.rag import answer_question
from utils.species_identifier import identify_species
from PIL import Image
from database import init_db, df_to_db
from datetime import datetime
import shutil

# Initialize DB
init_db()
def classify_image(image_path: str) -> str:
    # Dummy logic for now – replace with model later
    fname = image_path.lower()
    if "monkey" in fname or "macaque" in fname:
        return "Rhesus Macaque"
    elif "leopard" in fname:
        return "Margalla Leopard"
    elif "kite" in fname:
        return "Black Kite"
    elif "pigeon" in fname:
        return "Pigeon "
    elif "finch" in fname:
        return "Finch "
    elif "Butterfly" in fname:
        return "Monarch Butterfly"
    else:
        return "Unknown"


# Load existing data from DB
df = refresh_observation_data()

# ====== Enhanced Design System ======
PRIMARY_COLOR = "#2E7D32"
SECONDARY_COLOR = "#FFD54F"
BACKGROUND_COLOR = "linear-gradient(135deg, #f3f9ec 0%, #d4e8d0 100%)"
FONT_COLOR = "#2d3436"
ACCENT_COLOR = "#e17055"

# ====== Custom CSS Styling ======
st.markdown(f"""
<style>
    @keyframes fadeIn {{ 0% {{ opacity: 0; transform: translateY(20px); }} 100% {{ opacity: 1; transform: translateY(0); }} }}
    @keyframes leafFloat {{ 0% {{ transform: translateY(0) rotate(0deg); }} 50% {{ transform: translateY(-10px) rotate(5deg); }} 100% {{ transform: translateY(0) rotate(0deg); }} }}
    .main {{ background: {BACKGROUND_COLOR}; animation: fadeIn 0.5s ease-out; font-family: 'Segoe UI', sans-serif; }}
    .content-wrapper {{ max-width: 1200px; margin: 0 auto; padding: 2rem; }}
    .stButton>button {{ background: linear-gradient(45deg, {PRIMARY_COLOR}, #1B5E20) !important; color: white !important; border-radius: 12px !important; padding: 12px 24px !important; transition: all 0.3s ease !important; border: none !important; }}
    .stButton>button:hover {{ transform: translateY(-2px); box-shadow: 0 4px 12px rgba(0,0,0,0.15) !important; }}
    .species-card {{ background: rgba(255, 255, 255, 0.95); border-radius: 16px; padding: 24px; margin: 15px 0; box-shadow: 0 8px 32px rgba(0,0,0,0.1); transition: all 0.3s ease; backdrop-filter: blur(8px); border: 1px solid rgba(255,255,255,0.3); }}
    .section-header {{ color: {PRIMARY_COLOR}; border-bottom: 3px solid {SECONDARY_COLOR}; padding-bottom: 0.5rem; margin: 2rem 0; text-align: center; font-size: 2rem; }}
    .data-section {{ background: rgba(255, 255, 255, 0.9); border-radius: 16px; padding: 2rem; margin: 2rem 0; box-shadow: 0 4px 20px rgba(0,0,0,0.06); }}
    .warning-box {{ background: #FFF3CD; border-left: 4px solid {SECONDARY_COLOR}; border-radius: 8px; padding: 1.5rem; margin: 1rem 0; }}
    .success-box {{ background: #D4EDDA; border-left: 4px solid {PRIMARY_COLOR}; border-radius: 8px; padding: 1.5rem; margin: 1rem 0; }}
    .leaf-animation {{ animation: leafFloat 4s ease-in-out infinite; }}
</style>
""", unsafe_allow_html=True)

# ====== Navigation Sidebar ======
st.sidebar.title("🌿 BioScout Navigation")
page = st.sidebar.radio("Explore Features", ["🏠 About", "📝 Submit Observations", "❓ Ask Questions", "🧠 AI Species Identifier"])

st.sidebar.markdown("---")
st.sidebar.markdown(f"""
<div style="color: {PRIMARY_COLOR}; padding: 1rem; text-align: center;">
    <div class="leaf-animation" style="font-size: 2rem;">🍃</div>
    <div style="font-size: 0.9rem;">
        Version 2.1<br>
        Islamabad Biodiversity Tracker<br>
        [Contact Support](mailto:support@bioscout.pk)
    </div>
</div>
""", unsafe_allow_html=True)

st.markdown('<div class="content-wrapper">', unsafe_allow_html=True)

# ====== Page: About ======
if page == "🏠 About":
    st.markdown(f"""
    <div style="text-align: center; margin-bottom: 3rem;">
        <h1 style="color: {PRIMARY_COLOR}; font-size: 2.5rem;">Welcome to BioScout Islamabad</h1>
        <p style="font-size: 1.2rem; color: {FONT_COLOR};">Pakistan's Premier Biodiversity Monitoring Platform</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns([2, 1])
    with col1:
        st.markdown(f"""
        <div class="data-section">
            <h2 class="section-header">🌱 Key Features</h2>
            <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 1.5rem;">
                <div class="species-card">
                    <h3 style="color: {PRIMARY_COLOR};">Real-time Tracking</h3>
                    <p>Live species monitoring system</p>
                </div>
                <div class="species-card">
                    <h3 style="color: {PRIMARY_COLOR};">AI Identification</h3>
                    <p>Smart species recognition</p>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        try:
            st.markdown('<div class="featured-image">', unsafe_allow_html=True)
            st.image("images/logo.jpg", use_container_width=True, 
                     caption="BioScout logo")
            st.markdown('</div>', unsafe_allow_html=True)
        except:
            st.markdown(f"""
            <div class="warning-box">
                🖼 Featured image not available
            </div>
            """, unsafe_allow_html=True)

    st.markdown(f"""<div class="data-section"><h2 class="section-header">Featured Species</h2>""", unsafe_allow_html=True)
    
    species_data = {
        "Mammals": [
            {"name": "Margalla Leopard", "image": "leopard.jpg", "status": "Endangered"},
            {"name": "Rhesus Macaque", "image": "macaque.jpg", "status": "Common"}
        ],
        "Birds": [
            {"name": "Himalayan Bulbul", "image": "bulbul.webp", "status": "Common"},
            {"name": "Black Kite", "image": "Blackkite.jpg", "status": "Common"}
        ]
    }

    for category, species_list in species_data.items():
        st.markdown(f"""<h3 style="color: {PRIMARY_COLOR}; text-align: center;">🦜 {category}</h3>""", unsafe_allow_html=True)
        cols = st.columns(len(species_list))
        for idx, species in enumerate(species_list):
            with cols[idx]:
                try:
                    st.image(f"images/{species['image']}", use_container_width=True)
                except:
                    st.markdown(f"""<div class="species-card" style="height: 200px;">🖼 Image Coming Soon</div>""", unsafe_allow_html=True)
                st.markdown(f"""
                <div class="species-card">
                    <h4>{species['name']}</h4>
                    <p>Status: <strong>{species['status']}</strong></p>
                </div>
                """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)
# ====== Page: Submit Observations ======
elif page == "📝 Submit Observations":
    st.markdown(f"""<div style="text-align: center;"><h1 style="color: {PRIMARY_COLOR};">📋 Submit Observation</h1></div>""", unsafe_allow_html=True)

    with st.expander("🌍 Import from Global Databases", expanded=True):
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🦋 Sync iNaturalist Data"):
                with st.spinner("Fetching from iNaturalist..."):
                    new_data = import_inaturalist_data()
                    df = pd.concat([df, new_data], ignore_index=True)
                    st.success(f"✅ Added {len(new_data)} new observations!")
        with col2:
            if st.button("🌱 Import GBIF Records"):
                with st.spinner("Querying GBIF..."):
                    new_data = import_gbif_data()
                    df = pd.concat([df, new_data], ignore_index=True)
                    st.success(f"✅ Added {len(new_data)} new records!")

    with st.form("observation_form", clear_on_submit=True):
        st.markdown(f"""<div class="data-section"><h2 class="section-header">New Observation Entry</h2>""", unsafe_allow_html=True)
        col1, col2 = st.columns(2)
        with col1:
            common_name = st.text_input("Common Name*")
            location = st.selectbox("Location*", ["Margalla Hills", "Shakarparian Park", "Rawal Lake", "Other"])
            notes = st.text_area("Field Notes", height=150)
        with col2:
            scientific_name = st.text_input("Scientific Name")
            date_observed = st.date_input("Observation Date*")
            uploaded_image = st.file_uploader("📸 Upload Field Photo", type=["jpg", "jpeg", "png", "webp"])
        
        submitted = st.form_submit_button("🚀 Submit Observation")
        if submitted:
            if not common_name or not location:
                st.warning("⚠ Please complete required fields (*)")
            else:
                img_path = ""
                if uploaded_image:
                    os.makedirs("uploads", exist_ok=True)
                    img_path = f"uploads/{uploaded_image.name}"
                    with open(img_path, "wb") as f:
                        uploaded_image.seek(0)
                        f.write(uploaded_image.read())
                
                new_row = {
                    "species_name": scientific_name if scientific_name else common_name,
                    "common_name": common_name,
                    "date_observed": date_observed.strftime("%Y-%m-%d"),
                    "location": location,
                    "image_url": img_path,
                    "notes": notes,
                    "source": "user"
                }
                df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
                df.to_csv("data/observations.csv", index=False)
                st.success("🎉 Observation successfully archived!")
                st.balloons()

                if uploaded_image:
                    with st.expander("🔍 AI Analysis Results", expanded=True):
                        cols = st.columns([1, 2])
                        with cols[0]:
                            st.image(uploaded_image, use_container_width=True)
                        with cols[1]:
                            suggestion = identify_species(uploaded_image)
                            st.markdown(f"""<div class="species-card"><p>{suggestion}</p></div>""", unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(f"""<div class="data-section"><h2 class="section-header">🌍 Spatial Data Visualization</h2>""", unsafe_allow_html=True)
    if not df.empty and 'latitude' in df.columns and 'longitude' in df.columns:
        st.map(df[['latitude', 'longitude']].dropna())
    else:
        st.warning("📍 Enable location services for spatial analysis")
    st.markdown('</div>', unsafe_allow_html=True)
# ====== Page: AI Species Identifier ======
elif page == "🧠 AI Species Identifier":
    st.markdown(f"""<div style="text-align: center;"><h1 style="color: {PRIMARY_COLOR};">📸 AI Species Identifier</h1></div>""", unsafe_allow_html=True)

    uploaded_image = st.file_uploader("Upload animal image", type=["jpg", "jpeg", "png"])
    observation_note = st.text_area("Observation Notes (optional)")
    observation_date = st.date_input("Date of Observation", datetime.today())
    location = st.selectbox("Location", ["Margalla Hills", "Shakarparian", "Rawal Lake", "Other"])

    if st.button("🔍 Identify Species and Save"):
        if not uploaded_image:
            st.warning("Please upload an image.")
        else:
            os.makedirs("uploads", exist_ok=True)
            img_path = f"uploads/{datetime.now().strftime('%Y%m%d%H%M%S')}_{uploaded_image.name}"
            with open(img_path, "wb") as f:
                f.write(uploaded_image.read())

            with st.spinner("Identifying species using AI..."):
                species_name = classify_image(img_path)

                if species_name != "Unknown":
                    species_info = answer_question(species_name, df)
                    common_name = species_name
                    scientific_name = species_name  # You may split these properly if known
                else:
                    species_info = "Sorry, species could not be identified from the image."
                    common_name = "Unknown"
                    scientific_name = "Unknown"

                st.markdown(f"""<div class="species-card">
                    <h3>🔎 AI Identified Species</h3>
                    <p><strong>Species:</strong> {species_name}</p>
                    <p>{species_info}</p>
                </div>""", unsafe_allow_html=True)

                obs_df = pd.DataFrame([{
                    "species_name": scientific_name,
                    "common_name": common_name,
                    "date_observed": observation_date.strftime("%Y-%m-%d"),
                    "latitude": None,
                    "longitude": None,
                    "location": location,
                    "image_path": img_path,
                    "notes": observation_note,
                    "source": "AI RAG"
                }])
                df_to_db(obs_df, "observations")
                st.success("✅ Observation saved to database!")

# ====== Page: Ask Questions ======
elif page == "❓ Ask Questions":
    st.markdown(f"""<div style="text-align: center;"><h1 style="color: {PRIMARY_COLOR};">🔍 Biodiversity Assistant</h1></div>""", unsafe_allow_html=True)
    question = st.text_input("Ask about Islamabad's wildlife:")
    if question:
        with st.spinner("Analyzing..."):
            answer = answer_question(question, df)
            st.markdown(f"""<div class="species-card"><p>{answer}</p></div>""", unsafe_allow_html=True)

    st.markdown(f"""<div class="data-section"><h2 class="section-header">⚡ Quick Insights</h2>""", unsafe_allow_html=True)
    insight_cols = st.columns(2)
    with insight_cols[0]:
        if st.button("🦉 Top Bird Species"):
            question = "What are the most frequently observed bird species?"
    with insight_cols[1]:
        if st.button("🌺 Rare Plant Alerts"):
            question = "Which plant species are considered rare or endangered?"
    st.markdown('</div>', unsafe_allow_html=True)

# ====== Close wrapper ======
st.markdown('</div>', unsafe_allow_html=True)
# data_importer.py