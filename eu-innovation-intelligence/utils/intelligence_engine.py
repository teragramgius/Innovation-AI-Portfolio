"""
EU Innovation Intelligence — Core Engine
Semantic matching between organisation profile and EU funding landscape.
No external API calls needed for demo mode; plug in real APIs for production.
"""

import json
import math
from pathlib import Path
from typing import Optional
from collections import Counter

DATA_DIR = Path(__file__).parent.parent / "data"


# ── Data loaders ───────────────────────────────────────────────────────────────

def load_json(filename: str):
    with open(DATA_DIR / filename, encoding="utf-8") as f:
        return json.load(f)


# ── Semantic similarity (keyword overlap, no ML deps needed for demo) ──────────

def _tokenise(text: str) -> set[str]:
    """Lowercase word tokens, remove stopwords."""
    stopwords = {
        "and", "or", "for", "the", "of", "in", "to", "a", "an", "with",
        "on", "at", "by", "from", "as", "is", "are", "be", "this", "that"
    }
    tokens = set(text.lower().replace("-", " ").replace("/", " ").split())
    return tokens - stopwords


def jaccard_similarity(text_a: str, text_b: str) -> float:
    """Jaccard similarity between two text blobs."""
    a, b = _tokenise(text_a), _tokenise(text_b)
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def domain_overlap(profile_domains: list, item_domains: list) -> float:
    """Fraction of profile domains present in item domains."""
    if not item_domains:
        return 0.0
    matches = len(set(profile_domains) & set(item_domains))
    return matches / len(profile_domains)


def score_call(call: dict, profile: dict) -> dict:
    """Score a funding call against an organisation profile."""
    # Domain match
    dom_score = domain_overlap(profile["core_domains"], call.get("fit_domains", []))

    # Keyword match between org description and call topics
    call_text = " ".join(call.get("topics", []) + [call.get("title", "")])
    org_text   = " ".join(profile["technologies"] + profile["core_domains"] + [profile["description"]])
    kw_score   = jaccard_similarity(org_text, call_text)

    # Composite score
    total = round((dom_score * 0.6 + kw_score * 0.4), 4)

    return {
        "call_id":    call["id"],
        "title":      call["title"],
        "programme":  call["programme"],
        "deadline":   call["deadline"],
        "budget":     call["budget_per_project"],
        "domain_match":  round(dom_score, 3),
        "keyword_match": round(kw_score, 3),
        "score":         total,
        "status":        call["status"],
        "url":           call.get("url", ""),
        "fit_domains":   call.get("fit_domains", []),
        "topics":        call.get("topics", []),
    }


def rank_calls(profile: dict, calls: list, top_n: int = 5) -> list:
    """Return top-N calls ranked by relevance to the profile."""
    scored = [score_call(c, profile) for c in calls]
    return sorted(scored, key=lambda x: x["score"], reverse=True)[:top_n]


# ── Landscape analysis — past Horizon projects ────────────────────────────────

def find_similar_projects(profile: dict, projects: list, top_n: int = 5) -> list:
    """Find past Horizon projects most similar to the organisation's domains."""
    results = []
    for p in projects:
        dom_score = domain_overlap(profile["core_domains"], p.get("domains", []))
        kw_score  = jaccard_similarity(
            " ".join(profile["core_domains"] + profile["technologies"]),
            " ".join(p.get("keywords", []) + [p.get("title", "")])
        )
        score = round(dom_score * 0.5 + kw_score * 0.5, 4)
        results.append({
            "id":           p["id"],
            "acronym":      p["acronym"],
            "title":        p["title"],
            "programme":    p["programme"],
            "coordinator":  p["coordinator"]["name"],
            "n_partners":   len(p["partners"]),
            "budget":       p["eu_contribution"],
            "score":        score,
            "domains":      p.get("domains", []),
            "partners":     p["partners"],
        })
    return sorted(results, key=lambda x: x["score"], reverse=True)[:top_n]


# ── Partner network analysis ───────────────────────────────────────────────────

def extract_partner_network(projects: list, profile_domains: list) -> dict:
    """
    Extract potential partners from funded projects in relevant domains.
    Returns frequency-ranked partner list with country and type info.
    """
    partner_counter: Counter = Counter()
    partner_meta: dict = {}

    for p in projects:
        dom_match = domain_overlap(profile_domains, p.get("domains", []))
        if dom_match < 0.2:
            continue
        for partner in p.get("partners", []):
            key = partner["name"]
            partner_counter[key] += 1
            partner_meta[key] = {
                "name":    partner["name"],
                "country": partner["country"],
                "type":    partner["type"],
                "appearances": partner_counter[key],
            }

    return dict(
        sorted(partner_meta.items(),
               key=lambda x: x[1]["appearances"], reverse=True)
    )


# ── Gap analysis ──────────────────────────────────────────────────────────────

def gap_analysis(profile: dict, target_calls: list) -> dict:
    """
    Compare profile's consortium assets against requirements of target calls.
    Returns structured gap report.
    """
    gaps = profile["consortium_assets"]["gaps"]
    strengths = profile["consortium_assets"]["strengths"]

    call_requirements = []
    for call in target_calls:
        if call["id"] in profile.get("target_calls", []):
            call_requirements.append({
                "call": call["id"],
                "title": call["title"],
                "requires": call["consortium_requirements"],
                "trl": call["trl_expected"],
            })

    return {
        "organisation": profile["name"],
        "strengths": strengths,
        "identified_gaps": gaps,
        "target_calls_matched": len(call_requirements),
        "call_details": call_requirements,
        "priority_actions": _generate_actions(gaps, call_requirements),
    }


def _generate_actions(gaps: list, calls: list) -> list:
    """Generate priority actions from gap list."""
    actions = []
    gap_lower = " ".join(gaps).lower()

    if "academic" in gap_lower or "hes" in gap_lower:
        actions.append(
            "Identify 1-2 university partners (HES) — prioritise IT/ES/DE "
            "institutions with track record in AI governance or cybersecurity. "
            "Candidates: Politecnico di Milano, KU Leuven, Karlstad University."
        )
    if "non-italian" in gap_lower or "eu partner" in gap_lower:
        actions.append(
            "Recruit at least one non-Italian EU partner to meet min-3-countries "
            "requirement. Consider existing CORDIS network of past Maggioli projects."
        )
    if "civil society" in gap_lower or "ngo" in gap_lower:
        actions.append(
            "Map civil society organisations active in AI ethics / digital rights "
            "for calls requiring societal perspective (CL4-HUMAN topics)."
        )
    if "cert" in gap_lower or "cybersecurity authority" in gap_lower:
        actions.append(
            "Establish formal link with CINI Cybersecurity Lab or CSIRT Italia "
            "for Cluster 3 cybersecurity calls — adds credibility and NIS2 alignment."
        )
    if not actions:
        actions.append("Profile appears well-matched to target calls. Focus on consortium finalisation.")

    return actions


# ── Main report ───────────────────────────────────────────────────────────────

def generate_intelligence_report(profile_file: str = "dinova_profile.json") -> dict:
    """Full intelligence report for an organisation profile."""
    profile  = load_json(profile_file)
    calls    = load_json("open_calls.json")
    projects = load_json("horizon_projects.json")

    top_calls    = rank_calls(profile, calls)
    similar_proj = find_similar_projects(profile, projects)
    partners     = extract_partner_network(projects, profile["core_domains"])
    gaps         = gap_analysis(profile, calls)

    return {
        "organisation":        profile["name"],
        "top_funding_calls":   top_calls,
        "similar_projects":    similar_proj,
        "potential_partners":  list(partners.values())[:10],
        "gap_analysis":        gaps,
    }


if __name__ == "__main__":
    report = generate_intelligence_report()

    print(f"\n{'═'*60}")
    print(f"  EU INNOVATION INTELLIGENCE REPORT")
    print(f"  Organisation: {report['organisation']}")
    print(f"{'═'*60}")

    print("\n📋 TOP FUNDING CALLS BY RELEVANCE")
    print("─" * 60)
    for i, c in enumerate(report["top_funding_calls"], 1):
        print(f"\n  {i}. [{c['score']:.2f}] {c['title'][:55]}...")
        print(f"     Programme : {c['programme']}")
        print(f"     Deadline  : {c['deadline']}")
        print(f"     Budget    : {c['budget']}")
        print(f"     Domain fit: {c['domain_match']:.0%}  |  Keyword fit: {c['keyword_match']:.0%}")

    print("\n\n🔍 SIMILAR FUNDED PROJECTS (LANDSCAPE)")
    print("─" * 60)
    for p in report["similar_projects"]:
        print(f"\n  [{p['score']:.2f}] {p['acronym']} — {p['title'][:50]}...")
        print(f"     Coordinator : {p['coordinator']}")
        print(f"     Partners    : {p['n_partners']} | Budget: €{p['budget']:,.0f}")

    print("\n\n🤝 POTENTIAL CONSORTIUM PARTNERS")
    print("─" * 60)
    for p in report["potential_partners"]:
        print(f"  {p['name'][:40]:40s}  [{p['country']}] {p['type']}  (appears {p['appearances']}x)")

    print("\n\n⚠️  GAP ANALYSIS")
    print("─" * 60)
    print("\n  Strengths:")
    for s in report["gap_analysis"]["strengths"]:
        print(f"    ✓ {s}")
    print("\n  Gaps:")
    for g in report["gap_analysis"]["identified_gaps"]:
        print(f"    ✗ {g}")
    print("\n  Priority Actions:")
    for i, a in enumerate(report["gap_analysis"]["priority_actions"], 1):
        print(f"\n  {i}. {a}")

    print(f"\n{'═'*60}\n")
