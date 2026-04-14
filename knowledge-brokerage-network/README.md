# 🔗 Knowledge Brokerage Network Analysis

A network analysis tool that maps knowledge flows inside a university ecosystem, identifies structural holes — missing connections with high combinatorial potential — and simulates what a knowledge broker assistant would produce for a given research problem.

**Case study:** Università di Bologna (synthetic data, structurally faithful to fieldwork observations during [KALEIDOS Horizon Europe project](https://kaleidosproject.eu))

---

## 🧩 The Problem

Universities generate vast amounts of knowledge. Most of it doesn't travel.

The gap is not in research output — it's in the absence of *institutional connective tissue*: knowledge brokers who map who knows what, identify where high-value combinations are missing, and route external opportunities (Horizon calls, industry partnerships, policy processes) to the right internal nodes.

During KALEIDOS fieldwork at Unibo, this became concrete: the Dept. of Management didn't know the Dept. of Computer Science had data stewards. Cybersecurity researchers (DIMES) and policy researchers (DSPS) had never collaborated despite directly complementary expertise. DISTAL had strong agricultural data competence with zero connection to the ML infrastructure 200 metres away.

This project operationalises the diagnosis.

---

## 📁 Structure

```
knowledge-brokerage-network/
│
├── data/
│   └── unibo_synthetic.json         # Synthetic Unibo ecosystem data
│
├── 01_network_mapping/
│   └── knowledge_brokerage_notebook.ipynb   # Full analysis
│
├── 02_nlp_research_profiling/        # Coming: OpenAlex + BERTopic
└── 03_broker_assistant/              # Coming: Gemini-powered broker
```

---

## 🔍 Key Outputs

| Output | Description |
|---|---|
| `dept_profile.png` | Publications vs patents, data steward coverage, Horizon participation |
| `knowledge_network.png` | Directed flow graph — actual connections by type and strength |
| `broker_centrality.png` | Betweenness/degree/closeness centrality → composite broker score |
| `structural_holes.png` | Actual flows vs high-potential missing links (heatmap) |

---

## 📊 Core Findings (from synthetic Unibo data)

- **Only 37.5% of departments** have a designated data steward — FAIR data compliance is structurally incomplete
- **DM (Management) is the natural broker hub** by betweenness centrality, but this role is informal, not institutional
- **DISTAL (Agriculture) is isolated**: strong ML-for-agriculture potential, zero connection to DISI's ML infrastructure
- **Cybersecurity governance gap**: DIMES (technical NIS2 expertise) and DSPS (policy framing) have never collaborated

---

## 🚀 Quickstart

```bash
git clone https://github.com/<your-username>/knowledge-brokerage-network.git
cd knowledge-brokerage-network

python -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt

jupyter notebook 01_network_mapping/knowledge_brokerage_notebook.ipynb
```

---

## 🔌 Production Upgrade — Gemini Embeddings

The broker assistant currently uses keyword overlap (Jaccard). To upgrade to semantic matching:

```python
import google.generativeai as genai

genai.configure(api_key="YOUR_GEMINI_API_KEY")  # free tier available

def embed(text: str) -> list[float]:
    result = genai.embed_content(
        model='models/text-embedding-004',
        content=text
    )
    return result['embedding']

# Then use cosine similarity instead of Jaccard
from numpy.linalg import norm
import numpy as np

def cosine_sim(a, b):
    return np.dot(a, b) / (norm(a) * norm(b))
```

The `broker_match()` function in the notebook accepts a drop-in replacement.

---

## 📌 Background

Developed from direct fieldwork as WP4 project manager on the [KALEIDOS Horizon Europe project](https://kaleidosproject.eu) (Università di Bologna / Alma Cube Innovation Incubator), which investigated knowledge valorisation practices across open and closed science ecosystems in EU research institutions.

The structural holes identified here informed recommendations in KALEIDOS D4.1 Policy Guidelines Report (DOI: [10.5281/zenodo.17909495](https://doi.org/10.5281/zenodo.17909495)).

---

## 👤 Author

**Giusy Grieco** — Innovation analyst & EU project architect  
📍 Bologna, Italy · 🔗 [LinkedIn](https://linkedin.com/in/) · [GitHub](https://github.com/)
