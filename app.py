import streamlit as st
import requests

# ==========================================
# 🎨 STYLE DARK LIQUID GLASS (CSS CUSTOM)
# ==========================================
st.set_page_config(page_title="Cerberus Guardian", page_icon="🐕", layout="wide")

st.markdown("""
<style>
    /* Fond global sombre avec un léger dégradé */
    .stApp {
        background: radial-gradient(circle at top right, #1a1a2e, #0f0f16, #050505);
        color: #e0e0e0;
        font-family: 'Inter', sans-serif;
    }

    /* Effet de verre pour les onglets */
    .stTabs [data-baseweb="tab-list"] {
        background: rgba(255, 255, 255, 0.03);
        backdrop-filter: blur(10px);
        border-radius: 15px;
        padding: 5px;
        border: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    .stTabs [data-baseweb="tab"] {
        color: #a0a0a0;
        border-radius: 10px;
    }
    .stTabs [aria-selected="true"] {
        background: rgba(255, 0, 0, 0.2) !important;
        color: #ff4b4b !important;
        border: 1px solid rgba(255, 0, 0, 0.3);
    }

    /* Effet de verre pour les expanders (Historique & Conditions) */
    [data-testid="stExpander"] {
        background: rgba(20, 20, 20, 0.4);
        backdrop-filter: blur(12px);
        border-radius: 15px;
        border: 1px solid rgba(255, 255, 255, 0.08);
        box-shadow: 0 4px 30px rgba(0, 0, 0, 0.5);
    }

    /* Champs de texte (Inputs) en verre */
    .stTextInput > div > div > input {
        background: rgba(255, 255, 255, 0.05);
        color: white;
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 10px;
        backdrop-filter: blur(5px);
        transition: 0.3s;
    }
    .stTextInput > div > div > input:focus {
        border-color: #ff4b4b;
        box-shadow: 0 0 10px rgba(255, 75, 75, 0.5);
    }

    /* Bouton principal : Rouge sang / Néon */
    .stButton > button {
        background: linear-gradient(135deg, rgba(255, 75, 75, 0.8), rgba(150, 0, 0, 0.8));
        color: white;
        border: 1px solid rgba(255, 255, 255, 0.2);
        border-radius: 12px;
        backdrop-filter: blur(10px);
        transition: 0.3s;
        font-weight: bold;
    }
    .stButton > button:hover {
        background: linear-gradient(135deg, rgba(255, 75, 75, 1), rgba(200, 0, 0, 1));
        box-shadow: 0 0 20px rgba(255, 75, 75, 0.6);
        transform: scale(1.02);
    }
    
    /* Titre principal */
    h1 {
        text-shadow: 0 0 15px rgba(255, 255, 255, 0.1);
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# INTERFACE
# ==========================================
st.title("🐕 Cerberus Guardian")
st.markdown("<p style='color: #888;'>L'Assistant de Sécurité Autonome. <br><i>L'accès non autorisé sera puni.</i></p>", unsafe_allow_html=True)

tab_scan, tab_history = st.tabs(["🚀 Nouveau Scan", "📜 Historique"])

# ==========================================
# ONGLET 1 : NOUVEAU SCAN
# ==========================================
with tab_scan:
    with st.expander("⚖️ Conditions d'utilisation (Rules of Engagement)", expanded=True):
        st.warning("⚠️ Cet outil ne doit être utilisé que sur des cibles pour lesquelles vous avez une autorisation écrite explicite.")
        autorisation = st.checkbox("Je certifie avoir l'autorisation de scanner cette cible.")

    target = st.text_input("Cible (ex: scanme.nmap.org)", value="scanme.nmap.org")

    if st.button("🚀 Lancer le Scan", type="primary", disabled=not autorisation):
        with st.spinner(f"Cerberus analyse {target}... (1 à 2 minutes)"):
            try:
                response = requests.post(
                    "http://127.0.0.1:8000/scan", 
                    json={"target": target},
                    timeout=600
                )
                
                if response.status_code == 200:
                    data = response.json()
                    st.success("✅ Scan terminé ! Le rapport est sécurisé dans l'historique.")
                    
                    st.markdown("### 📋 Rapport de Sécurité")
                    st.markdown(data["report"])
                    
                    with st.expander("Voir les données brutes (Pour les experts)"):
                        st.code(data["raw_nmap"], language="bash")
                else:
                    st.error(f"❌ Erreur : {response.json().get('detail')}")
            except requests.exceptions.ConnectionError:
                st.error("Impossible de contacter l'API. Vérifiez qu'elle est lancée.")
            except Exception as e:
                st.error(f"Une erreur est survenue : {e}")

# ==========================================
# ONGLET 2 : HISTORIQUE
# ==========================================
with tab_history:
    st.markdown("### 📜 Vos anciens rapports")
    
    try:
        response = requests.get("http://127.0.0.1:8000/history", timeout=10)
        if response.status_code == 200:
            scans = response.json()
            
            if not scans:
                st.info("Aucun scan dans l'historique pour le moment.")
            else:
                for scan in scans:
                    scan_id, target, date = scan
                    with st.expander(f"🎯 {target} — {date}"):
                        detail_res = requests.get(f"http://127.0.0.1:8000/history/{scan_id}")
                        if detail_res.status_code == 200:
                            st.markdown(detail_res.json()["report"])
        else:
            st.error("Erreur lors de la récupération de l'historique.")
    except Exception as e:
        st.error(f"Impossible de charger l'historique : {e}")