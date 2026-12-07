import streamlit as st
import requests

# Configuration de la page
st.set_page_config(page_title="Cerberus AI Scanner", page_icon="🐕", layout="centered")

st.title("🐕 Cerberus AI")
st.subheader("Scanner de vulnérabilités automatisé par Intelligence Artificielle")
st.markdown("Entrez un nom de domaine pour lancer une analyse de sécurité.")

# Champ de saisie et bouton
target = st.text_input("Cible (ex: scanme.nmap.org)", value="scanme.nmap.org")

if st.button("🚀 Lancer le Scan", type="primary"):
    with st.spinner(f"Analyse de {target} en cours... (Cela peut prendre 30 à 60 secondes)"):
        try:
            # Appel à notre API FastAPI
            response = requests.post(
                "http://127.0.0.1:8000/scan", 
                json={"target": target},
                timeout=180 # On laisse 3 minutes max
            )
            
            if response.status_code == 200:
                data = response.json()
                st.success("✅ Scan terminé avec succès !")
                
                # Affichage du rapport
                st.markdown("### 📋 Rapport de Sécurité")
                st.markdown(data["report"])
                
                # Bouton pour voir les détails bruts (pour les experts)
                with st.expander("Voir les données brutes (Nmap)"):
                    st.code(data["raw_nmap"], language="bash")
            else:
                st.error(f"❌ Erreur : {response.json().get('detail')}")
                
        except requests.exceptions.ConnectionError:
            st.error("Impossible de contacter l'API. Assurez-vous que le serveur FastAPI est lancé.")
        except Exception as e:
            st.error(f"Une erreur est survenue : {e}")