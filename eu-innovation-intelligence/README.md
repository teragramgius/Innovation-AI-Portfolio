# 🇪🇺 EU Innovation Intelligence System

An operational intelligence tool for EU funding scouting — maps relevant calls, analyses the funded project landscape, identifies potential consortium partners, and produces structured gap reports for a given organisation profile.

**Case study:** [Dinova (Maggioli Group)](https://www.maggioli.it/dinova) — AI, digital transformation, cybersecurity, public sector

---

## 🧠 How It Works

```
Organisation Profile (JSON)
        │
        ├──► Semantic matching ──► Top funding calls ranked by relevance
        ├──► Landscape analysis ──► Similar funded Horizon projects
        ├──► Partner network ──────► Potential consortium members by type & country
        └──► Gap analysis ─────────► What's missing + priority actions
```

The matching engine uses domain overlap + keyword Jaccard similarity. **In production**, replace with Gemini embeddings (`text-embedding-004`) for true semantic search — the architecture is API-agnostic by design.

---

## 📁 Structure

```
eu-innovation-intelligence/
│
├── data/
│   ├── dinova_profile.json        # Organisation profile (swap for any org)
│   ├── horizon_projects.json      # Funded project landscape (CORDIS)
│   └── open_calls.json            # Active funding calls (Funding & Tenders Portal)
│
├── utils/
│   └── intelligence_engine.py     # Core engine — matching, gap analysis, network
│
├── 01_funding_scanner/
│   └── eu_intelligence_notebook.ipynb   # Full analysis notebook
│
├── requirements.txt
└── README.md
```

---

## 🔍 Key Outputs

| Output | Description |
|---|---|
| `call_ranking.png` | Top funding calls ranked by domain + keyword relevance |
| `landscape_projects.png` | Similar funded Horizon projects by budget and score |
| `partner_network.png` | NetworkX graph of potential consortium members |
| `gap_analysis.png` | Consortium readiness — strengths, gaps, priority actions |

---

## 🚀 Quickstart

```bash
git clone https://github.com/<your-username>/eu-innovation-intelligence.git
cd eu-innovation-intelligence

python -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt

# Run CLI report
python utils/intelligence_engine.py

# Or open the notebook
jupyter notebook 01_funding_scanner/eu_intelligence_notebook.ipynb
```

---

## 🔌 Connecting to Real APIs

| Data source | API | Auth |
|---|---|---|
| Funded projects | [CORDIS REST API](https://cordis.europa.eu/api) | None |
| Open calls | [Funding & Tenders Portal](https://ec.europa.eu/info/funding-tenders) | None |
| Research publications | [OpenAlex API](https://openalex.org) | None |
| Patents | [EPO Open Patent Services](https://www.epo.org/searching-for-patents/data/web-services/ops.html) | Free API key |
| Semantic matching | [Gemini API](https://ai.google.dev) — `text-embedding-004` | Free tier |

To swap in a real data source, replace the `load_json()` call in `intelligence_engine.py` with the corresponding API fetch function. The engine logic does not change.

---

## 📌 Background

Built from direct experience coordinating EU Horizon project proposals (KALEIDOS, INHABIT, PERCEIVE). The gap analysis logic reflects real consortium-building challenges observed across multiple Horizon calls — the structural requirement for minimum 3 countries, mixed consortium types (HES + PRC + PUB), and the recurrent difficulty of matching technical expertise to the right funding instrument.

---

## 👤 Author

**Giusy Grieco** — Innovation analyst & EU project architect  
📍 Bologna, Italy · 🔗 [LinkedIn](https://linkedin.com/in/) · [GitHub](https://github.com/)
