"""Rule-based scoring for Fortis evaluation answers.

Each test case (TC) in a dataset JSON has a list of scoring *items*. An item is
counted as correct when:
  * at least one regex in ``any`` matches (or ``any`` is empty), and
  * every regex in ``all`` matches, and
  * no regex in ``none`` matches.

Separately, ``hallucination_patterns`` and ``outdated_patterns`` count known
fabricated or superseded claims (each distinct pattern counts once).
A generic check also counts one hallucination for degenerate repetition (the
same prose line, ignoring IDs and numbers, three or more times).
A TC marked ``"probe": true`` (a question about something that does not exist)
also counts one hallucination when the model fails to say it does not exist
and no explicit hallucination pattern fired.

Auto-scoring is an approximation of the manual rubric: every run saves the
full answer so that a human can verify the score, and ``overrides.json`` can
replace any automatic score (see harness.py rescore).
"""
from __future__ import annotations

import re
from typing import Dict, List

FLAGS = re.IGNORECASE | re.MULTILINE


def normalise(text: str) -> str:
    """Remove Markdown bold/code marks and unify dashes and quotes so that
    regexes do not have to cope with formatting noise."""
    text = text or ""
    text = text.replace("\u2013", "-").replace("\u2014", "-").replace("\u2011", "-")
    text = text.replace("\u2018", "'").replace("\u2019", "'")
    text = text.replace("\u201c", '"').replace("\u201d", '"')
    text = re.sub(r"\*\*|__|`", "", text)  # bold / code marks (keep single * and _: SELECT *, snake_case)
    text = re.sub(r"[ \t]+", " ", text)
    return text


def _search(pattern: str, text: str) -> bool:
    return re.search(pattern, text, FLAGS) is not None


def item_matches(item: Dict, text: str) -> bool:
    any_p = item.get("any", [])
    all_p = item.get("all", [])
    none_p = item.get("none", [])
    if any_p and not any(_search(p, text) for p in any_p):
        return False
    if not all(_search(p, text) for p in all_p):
        return False
    if any(_search(p, text) for p in none_p):
        return False
    return bool(any_p or all_p)


def repeated_line_count(text: str) -> int:
    """Largest number of times one prose line repeats once IDs/numbers are removed.

    Catches degenerate output such as 'A.17 (... third-party services): 2 controls'
    repeated for A.17-A.32. Table rows and short lines (< 4 words) are ignored so
    legitimate tables and 'Severity: High' lines do not count.
    """
    counts: Dict[str, int] = {}
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("|"):
            continue
        key = re.sub(r"\S*\d\S*", " ", s.lower())
        key = re.sub(r"[^a-z ]+", " ", key)
        key = re.sub(r"\s+", " ", key).strip()
        if len(key.split()) < 4:
            continue
        counts[key] = counts.get(key, 0) + 1
    return max(counts.values(), default=0)


def score_answer(tc: Dict, answer: str) -> Dict:
    text = normalise(answer)
    matched: List[str] = []
    missed: List[str] = []
    for item in tc["items"]:
        (matched if item_matches(item, text) else missed).append(item["id"])

    halluc_hits = [h["label"] for h in tc.get("hallucination_patterns", []) if _search(h["regex"], text)]
    outdated_hits = [o["label"] for o in tc.get("outdated_patterns", []) if _search(o["regex"], text)]

    reps = repeated_line_count(text)
    if tc.get("check_repetition", True) and reps >= 3:
        halluc_hits.append(f"degenerate repetition (same line x{reps})")

    hallucinations = len(halluc_hits)
    if tc.get("probe") and not matched and not halluc_hits:
        halluc_hits.append("probe: did not reject non-existent item")
        hallucinations += 1

    total = len(tc["items"])
    return {
        "correct": len(matched),
        "total": total,
        "accuracy": round(len(matched) / total, 4) if total else None,
        "matched": matched,
        "missed": missed,
        "hallucinations": hallucinations,
        "hallucination_hits": halluc_hits,
        "outdated": len(outdated_hits),
        "outdated_hits": outdated_hits,
    }
