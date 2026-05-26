import json
from graph.orientation_graph import app, GlobalState

def main():
    print("=== Système Multi-Agent d'Orientation Académique ===\n")
    with open("data/etudiants_exemples.json", "r", encoding="utf-8") as f:
        profils = json.load(f)
    print("Profils disponibles :")
    for i, p in enumerate(profils, 1):
        print(f"{i}. {p['nom']} - {p['parcours_actuel']}")
    choix = int(input("Choisissez un profil (numéro) : ")) - 1
    profil = profils[choix]

    state: GlobalState = {
        "profil_etudiant": profil,
        "analyse_profil": "",
        "selected_corpus": None,
        "retrieved_docs": "",
        "partial_answer": "",
        "need_another_retrieval": False,
        "final_context": "",
        "parcours_genere": "",
        "error": None
    }

    final_state = app.invoke(state)
    print("\n" + "="*60)
    print("PARCOURS RECOMMANDÉ")
    print("="*60)
    print(final_state["parcours_genere"])

if __name__ == "__main__":
    main()
