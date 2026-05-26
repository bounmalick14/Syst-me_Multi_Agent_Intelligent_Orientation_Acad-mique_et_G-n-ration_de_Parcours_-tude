# Système Multi-Agent d'orientation académique et génération de parcours d'étude

## Description
Système multi-agents intelligent utilisant LangGraph. Il analyse le profil d’un étudiant, interroge dynamiquement trois corpus de connaissances (formations, prérequis, débouchés) via un RAG multi-corpus avec routage, implémente un point de contrôle humain (human-in-the-loop), et génère un parcours d’étude personnalisé.

## Architecture
- **Superviseur** : orchestre le workflow hiérarchique.
- **ProfileAnalyzer** : extrait les caractéristiques de l’étudiant.
- **Router** (LangGraph) : choisit le corpus le plus pertinent.
- **Retriever** : exécute la recherche vectorielle.
- **Generator** : produit une réponse partielle.
- **HumanValidation** : permet à l’utilisateur de valider ou de réorienter la recherche.
- **PathGenerator** : construit le parcours final.

## Tech 
- LangChain, LangGraph
- Groq (LLM) via `langchain-groq`
- HuggingFaceEmbeddings 
- FAISS (vector store)
- Streamlit (interface web bonus)
- uv (gestionnaire de dépendances)

## Installation
```bash
git clone <votre-repo>
cd academic_orientation_multiagent
uv sync
cp .env.example .env   # pour ajouter GROQ_API_KEY