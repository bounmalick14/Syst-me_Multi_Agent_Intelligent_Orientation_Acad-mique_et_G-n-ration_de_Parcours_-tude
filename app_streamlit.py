import streamlit as st
import json
from graph.orientation_graph import app, GlobalState

st.set_page_config(page_title="Orientation Académique", layout="wide")
st.title("Système Multi-Agent d'Orientation Académique")

with open("data/etudiants_exemples.json", "r") as f:
    profils = json.load(f)

profil_choisi = st.selectbox("Sélectionnez un profil étudiant", profils, format_func=lambda x: f"{x['nom']} - {x['parcours_actuel']}")

if st.button("Lancer l'orientation"):
    state = GlobalState(
        profil_etudiant=profil_choisi,
        analyse_profil="",
        selected_corpus=None,
        retrieved_docs="",
        partial_answer="",
        need_another_retrieval=False,
        final_context="",
        parcours_genere="",
        error=None
    )
    with st.spinner("Analyse en cours..."):
        # Note : Streamlit ne gère pas facilement input() pour human-in-the-loop.
        # Version simplifiée sans human-in-the-loop interactive (on force acceptation).
        # Pour une vraie intégration, il faudrait coder des callbacks.
        # Ici on simule en désactivant la validation humaine.
        # Nous pouvons remplacer human_validation_node par une version automatique.
        final_state = app.invoke(state)
    st.subheader("Parcours généré")
    st.write(final_state["parcours_genere"])