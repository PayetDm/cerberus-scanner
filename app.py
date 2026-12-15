# ==========================================
# STDLIB
# ==========================================
import streamlit as st
import requests
import time

# ==========================================
# 🎨 STYLE DISCORD / DARK LIQUID GLASS
# ==========================================
st.set_page_config(page_title="Cerberus Guardian", page_icon="🐕", layout="wide")

st.markdown("""
<style>
    /* Masquer le menu Streamlit par défaut */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    /* Le fond principal (comme la zone de chat Discord) */
    .stApp {
        background-color: #36393f;
        color: #dcddde;
    }
    
    /* La barre latérale (comme la liste des serveurs/salons Discord) */
    [data-testid="stSidebar"] {
        background-color: #2f3136 !important;
        border-right: 1px solid #202225;
    }

    /* Les boutons dans la sidebar */
    [data-testid="stSidebar"] .stButton > button {
        background-color: transparent;
        color: #b9bbbe;
        border: none;
        text-align: left;
        padding: 10px 15px;
        border-radius: 5px;
        width: 100%;
        font-weight: 600;
        transition: 0.2s;
    }
    [data-testid="stSidebar"] .stButton > button:hover {
        background-color: #393c43;
        color: #ffffff;
    }

    /* Les champs de texte (comme la barre de message Discord) */
    .stTextInput > div > div > input {
        background-color: #40444b !important;
        color: #dcddde !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 10px 15px;
    }

    /* Les expanders (comme les embeds Discord) */
    [data-testid="stExpander"] {
        background-color: #2f3136;
        border: 1px solid #202225;
        border-radius: 8px;
        box-shadow: 0 4px 10px rgba(0,0,0,0.2);
    }

    /* Le bouton principal d'action */
    .stButton > button[kind="primary"] {
        background-color: #ff4b4b !important;
        color: white !important;
        border: none !important;
        border-radius: 5px !important;
        font-weight: bold;
        padding: 10px 20px;
    }
    .stButton > button[kind="primary"]:hover {
        background-color: #ff3333 !important;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# SIDEBAR (Navigation)
# ==========================================
with st.sidebar:
    st.markdown("<h2 style='text-align: center; color: white;'>🐕 Cerberus</h2>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #b9bbbe; font-size: 0.8em;'>Guardian v1.0</p>", unsafe_allow_html=True)
    st.divider()
    
    # On utilise le session_state pour gérer la page active
    if "page" not in st.session_state:
        st.session_state.page = "scan"

    if st.button("🚀 Nouveau Scan", use_container_width=True):
        st.session_state.page = "scan"
    if st.button("📜 Historique", use_container_width=True):
        st.session_state.page = "history"
    if st.button("👁️ Live Sentinel", use_container_width=True):
        st.session_state.page = "live"

    st.divider()
    st.markdown("<p style='color: #b9bbbe; font-size: 0.8em;'>Connecté en tant qu'Admin</p>", unsafe_allow_html=True)


# ==========================================
# PAGE : NOUVEAU SCAN
# ==========================================
if st.session_state.page == "scan":
    st.title("🚀 Nouveau Scan")
    st.markdown("Lancez une analyse de sécurité sur une cible autorisée.")
    st.divider()

    with st.expander("⚖️ Conditions d'utilisation", expanded=True):
        st.warning("⚠️ Cet outil ne doit être utilisé que sur des cibles pour lesquelles vous avez une autorisation écrite explicite.")
        autorisation = st.checkbox("Je certifie avoir l'autorisation de scanner cette cible.")

    target = st.text_input("Cible (ex: scanme.nmap.org)", value="scanme.nmap.org")

    if st.button("🚀 Lancer le Scan", type="primary", disabled=not autorisation):
        with st.spinner(f"Cerberus analyse {target}... (1 à 2 minutes)"):
            try:
                response = requests.post("http://127.0.0.1:8000/scan", json={"target": target}, timeout=600)
                if response.status_code == 200:
                    data = response.json()
                    st.success("✅ Scan terminé ! Le rapport est sécurisé dans l'historique.")
                    st.markdown("### 📋 Rapport de Sécurité")
                    st.markdown(data["report"])
                    with st.expander("Voir les données brutes (Nmap)"):
                        st.code(data["raw_nmap"], language="bash")
                else:
                    st.error(f"❌ Erreur : {response.json().get('detail')}")
            except Exception as e:
                st.error(f"Une erreur est survenue : {e}")

# ==========================================
# PAGE : HISTORIQUE
# ==========================================
elif st.session_state.page == "history":
    st.title("📜 Historique des Scans")
    st.divider()
    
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

# ==========================================
# PAGE : LIVE SENTINEL (Placeholder pour ce matin)
# ==========================================
elif st.session_state.page == "live":
    st.title("👁️ Live Sentinel")
    st.markdown("Surveillance en temps réel des logs serveurs.")
    st.info("🚧 Ce module est en cours de développement. Il affichera les alertes en direct (connecté au script `sentinel.py`).")
    
    # Faux graphique pour l'esthétique en attendant le développement
    st.metric(label="Menaces détectées aujourd'hui", value="12", delta="+3")
    st.metric(label="Alertes Discord envoyées", value="12", delta="+3")