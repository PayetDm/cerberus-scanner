import streamlit as st
import requests

st.set_page_config(page_title="Cerberus Guardian", page_icon="🐕", layout="centered")

st.title("🐕 Cerberus Guardian")
st.subheader("L'Assistant de Sécurité Autonome")
st.markdown("Détecte les failles et fournit les plans de remédiation.")

st.divider()

# 🛡️ RULES OF ENGAGEMENT
with st.expander("⚖️ Conditions d'utilisation (Rules of Engagement)", expanded=True):
    st.warning("⚠️ Cet outil ne doit être utilisé que sur des cibles pour lesquelles vous avez une autorisation écrite explicite.")
    autorisation = st.checkbox("Je certifie avoir l'autorisation de scanner cette cible.")

# Champ de saisie
target = st.text_input("Cible (ex: scanme.nmap.org)", value="scanme.nmap.org")

if st.button("🚀 Lancer le Scan", type="primary", disabled=not autorisation):
    with st.spinner(f"Analyse de {target} en cours... (30 à 60 secondes)"):
        try:
            response = requests.post(
                "http://127.0.0.1:8000/scan", 
                json={"target": target},
                timeout=180
            )
            
            if response.status_code == 200:
                data = response.json()
                st.success("✅ Scan terminé ! Voici votre plan de remédiation.")
                
                # Affichage du rapport structuré
                st.markdown(data["report"])
                
                with st.expander("Voir les données brutes (Pour les experts)"):
                    st.code(data["raw_nmap"], language="bash")
            else:
                st.error(f"❌ Erreur : {response.json().get('detail')}")
                
        except requests.exceptions.ConnectionError:
            st.error("Impossible de contacter l'API. Assurez-vous que le serveur FastAPI est lancé.")
        except Exception as e:
            st.error(f"Une erreur est survenue : {e}")