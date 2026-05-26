from typing import TypedDict, Literal, Optional
from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage, AIMessage

from config.llm_config import get_llm
from tools.search_tools import tools_map
from tools.human_validation import ask_human

llm = get_llm()

# ---------- État global ----------
class GlobalState(TypedDict):
    profil_etudiant: dict
    analyse_profil: str
    # Pour le sous-graphe RAG
    selected_corpus: Optional[str]
    retrieved_docs: str
    partial_answer: str
    need_another_retrieval: bool
    final_context: str          # résultat consolidé après validation(s)
    parcours_genere: str
    error: Optional[str]

# ---------- Nœuds du sous-graphe RAG ----------
def router_node(state: GlobalState) -> GlobalState:
    prompt = open("prompts/router.txt").read()
    formatted = prompt.format(analyse=state["analyse_profil"])
    response = llm.invoke([HumanMessage(content=formatted)])
    choix = response.content.strip().lower()
    if "formation" in choix:
        state["selected_corpus"] = "formations"
    elif "prerequis" in choix:
        state["selected_corpus"] = "prerequis"
    else:
        state["selected_corpus"] = "debouches"
    return state

def retriever_node(state: GlobalState) -> GlobalState:
    tool = tools_map[state["selected_corpus"]]
    result = tool.invoke(state["analyse_profil"])
    state["retrieved_docs"] = result
    return state

def generator_node(state: GlobalState) -> GlobalState:
    prompt = open("prompts/generator.txt").read()
    formatted = prompt.format(
        corpus=state["selected_corpus"],
        docs=state["retrieved_docs"],
        profil=state["analyse_profil"]
    )
    response = llm.invoke([HumanMessage(content=formatted)])
    state["partial_answer"] = response.content
    return state

def human_validation_node(state: GlobalState) -> GlobalState:
    print("\n" + "="*50)
    print("🔍 Réponse partielle obtenue :")
    print(state["partial_answer"])
    print("="*50)
    choix = ask_human("Souhaitez-vous : 1) Accepter et continuer, 2) Interroger un autre corpus, 3) Annuler ?")
    if choix == "2":
        state["need_another_retrieval"] = True
    elif choix == "1":
        state["need_another_retrieval"] = False
        # On accumule le contexte
        if "final_context" not in state or not state["final_context"]:
            state["final_context"] = state["partial_answer"]
        else:
            state["final_context"] += "\n\n" + state["partial_answer"]
    else:
        state["need_another_retrieval"] = False
        state["final_context"] = "Processus interrompu par l'utilisateur."
    return state

# Condition pour boucler ou terminer
def after_human(state: GlobalState) -> Literal["router", "end"]:
    if state.get("need_another_retrieval", False):
        state["need_another_retrieval"] = False  # reset
        return "router"
    else:
        return "end"

# Construction du sous-graphe RAG
rag_workflow = StateGraph(GlobalState)
rag_workflow.add_node("router", router_node)
rag_workflow.add_node("retriever", retriever_node)
rag_workflow.add_node("generator", generator_node)
rag_workflow.add_node("human_validation", human_validation_node)

rag_workflow.set_entry_point("router")
rag_workflow.add_edge("router", "retriever")
rag_workflow.add_edge("retriever", "generator")
rag_workflow.add_edge("generator", "human_validation")
rag_workflow.add_conditional_edges("human_validation", after_human, {"router": "router", "end": END})

rag_graph = rag_workflow.compile()

# ---------- Agents principaux (orchestrés par le superviseur) ----------
def profile_analyzer(state: GlobalState) -> GlobalState:
    prompt = open("prompts/profile_analyzer.txt").read()
    profil = state["profil_etudiant"]
    formatted = prompt.format(
        nom=profil.get("nom", ""),
        parcours=profil.get("parcours_actuel", ""),
        centres_interet=", ".join(profil.get("centres_interet", [])),
        competences=", ".join(profil.get("competences", [])),
        objectif=profil.get("objectif", "")
    )
    response = llm.invoke([HumanMessage(content=formatted)])
    state["analyse_profil"] = response.content
    return state

def path_generator(state: GlobalState) -> GlobalState:
    prompt = open("prompts/path_generator.txt").read()
    formatted = prompt.format(
        analyse=state["analyse_profil"],
        contexte=state.get("final_context", "Aucune information contextuelle.")
    )
    response = llm.invoke([HumanMessage(content=formatted)])
    state["parcours_genere"] = response.content
    return state

# ---------- Superviseur : orchestre tout ----------
def supervisor_node(state: GlobalState) -> GlobalState:
    # 1. Analyser le profil
    state = profile_analyzer(state)
    if state.get("error"):
        return state
    # 2. Lancer le sous-graphe RAG (avec human-in-the-loop)
    result_rag = rag_graph.invoke(state)
    # Récupérer le contexte final accumulé
    state["final_context"] = result_rag.get("final_context", "")
    # 3. Générer le parcours final
    state = path_generator(state)
    return state

# Graphe principal (superviseur seul)
main_workflow = StateGraph(GlobalState)
main_workflow.add_node("supervisor", supervisor_node)
main_workflow.set_entry_point("supervisor")
main_workflow.add_edge("supervisor", END)
app = main_workflow.compile()