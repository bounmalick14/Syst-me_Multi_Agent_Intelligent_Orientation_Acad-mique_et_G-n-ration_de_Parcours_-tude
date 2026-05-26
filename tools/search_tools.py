from langchain.tools import tool
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings


# Embeddings gratuits (pas besoin de clé)
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

def index_corpus(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        texts = f.read().split("\n\n")
    texts = [t.strip() for t in texts if t.strip()]
    vectordb = FAISS.from_texts(texts, embeddings)
    return vectordb.as_retriever(k=3)

retriever_formations = index_corpus("data/corpus_formations.txt")
retriever_prerequis = index_corpus("data/corpus_prerequis.txt")
retriever_debouches = index_corpus("data/corpus_debouches.txt")

@tool
def search_formations(query: str) -> str:
    """Recherche des informations sur les formations (contenu, durée, etc.)."""
    docs = retriever_formations.invoke(query)
    return "\n".join([d.page_content for d in docs])

@tool
def search_prerequis(query: str) -> str:
    """Recherche les prérequis et compétences nécessaires."""
    docs = retriever_prerequis.invoke(query)
    return "\n".join([d.page_content for d in docs])

@tool
def search_debouches(query: str) -> str:
    """Recherche les débouchés professionnels."""
    docs = retriever_debouches.invoke(query)
    return "\n".join([d.page_content for d in docs])

tools_map = {
    "formations": search_formations,
    "prerequis": search_prerequis,
    "debouches": search_debouches
}