"""Find a spoken name in the contact list. No Flet code here."""
import re
from difflib import SequenceMatcher


def _clean(s):
    s = " ".join(re.findall(r"\w+", s.lower()))
    return re.sub(r"^(call|phone|piga simu kwa|pigia) ", "", s)


def _score(said, name):
    name = _clean(name)
    if said == name:
        return 1.0
    words = name.split()
    if all(w in words for w in said.split()):
        return 0.95
    return max(SequenceMatcher(None, said, t).ratio() for t in [name, *words])


def find(said, contacts, limit=3):
    said = _clean(said)
    if not said:
        return []
    scored = [(max(_score(said, n) for n in [c["name"], *c["other"]]), c) for c in contacts]
    scored.sort(key=lambda x: -x[0])
    if not scored or scored[0][0] < 0.6:
        return []
    best = scored[0][0]
    return [c for s, c in scored if s >= best - 0.1][:limit]
