# utils/generate_corpora.py
import re
from langchain_community.document_loaders import PyPDFLoader

loader = PyPDFLoader("data/formations.pdf")
pages = loader.load()
full_text = "\n".join([p.page_content for p in pages])

# Découpage par formation (chaque bloc commence par "FORMATION")
blocs = re.split(r'\n(?=FORMATION\s+\d+ :|\bFORMATION\b)', full_text)

corpus_formations = []
corpus_prerequis = []
corpus_debouches = []

for bloc in blocs:
    bloc = bloc.strip()
    if not bloc:
        continue
    corpus_formations.append(bloc)
    # Extraire la ligne après "Prérequis :"
    preq_match = re.search(r'Prérequis\s*:\s*(.+)', bloc)
    if preq_match:
        corpus_prerequis.append(preq_match.group(1))
    # Extraire la ligne après "Débouchés :"
    deb_match = re.search(r'Débouchés\s*:\s*(.+)', bloc)
    if deb_match:
        corpus_debouches.append(deb_match.group(1))

with open("data/corpus_formations.txt", "w", encoding="utf-8") as f:
    f.write("\n\n".join(corpus_formations))
with open("data/corpus_prerequis.txt", "w", encoding="utf-8") as f:
    f.write("\n\n".join(corpus_prerequis))
with open("data/corpus_debouches.txt", "w", encoding="utf-8") as f:
    f.write("\n\n".join(corpus_debouches))

print("Corpus générés avec succès.")