import numpy as np
import json, re
from pathlib import Path
from collections import Counter
from rank import words, features
from engine import corpus, embed
from collections import defaultdict
import math


def load(name):
    return json.loads(Path(name + ".json").read_text("utf8"))


def allowed(d, r):
    until = r.get("decision_date_to")
    return all(not r.get(k) or d[k] == r[k] for k in ("court", "document_type")) and (
        not until or bool(d["decision_date"] and d["decision_date"] <= until)
    )


graph_ids = [
    "sc-" + x
    for x in "2438a5933b0f5db1 26aa2adfaf277f30 796c056cd27c4167 7e4e483983b04ca5 8fcec41b4f558d04 a2ed0c333c005b26 4c4284c9c3e39208 abaf0e20b5b849c1 cda23a965265eca6".split()
] + ["statute-contract-extract"]


def graph(docs, chunks):
    edges = []
    for key in graph_ids:
        t = docs[key]["text"]
        pattern = r"(?i)section (\d+) of (?:the )?(?:Indian )?(Contract|Arbitration) Act\b"
        if key.startswith("statute"):
            pattern = r"(?m)^(7[34])\. Compensation[^\n]+"
        for m in re.finditer(pattern, t):
            act = m[2] if m.lastindex == 2 else "Contract"
            node = f"{act.title()} Act §{m[1]}"
            if act.lower() == "arbitration":
                node += f" (edition unresolved · {key})"
            candidates = [
                i
                for i, (k, a, b, _) in enumerate(chunks)
                if k == key and a <= m.start() and b >= m.end()
            ]
            if candidates:
                edges.append(
                    dict(source=key, node=node, quote=m[0], start=m.start(), chunk=candidates[-1])
                )
    return edges


class Library:
    def __init__(self, models=None):
        self.docs, self.chunks = corpus()
        self.dense = np.load("dense.npy")
        self.models = load("rankers") if models is None else models
        if self.dense.shape != (len(self.chunks), 384) or (
            models is None and "fusion" not in self.models
        ):
            raise ValueError("Search index and settings need rebuilding")
        self.edges = graph(self.docs, self.chunks)
        self.index = defaultdict(list)
        for i, (_, _, _, t) in enumerate(self.chunks):
            tokens = words(t)
            for word, n in Counter(tokens).items():
                self.index[word].append((i, n * 2.2 / (n + 0.3 + 0.9 * len(tokens) / 145)))

    def search(self, r, method="Hybrid", links=False, vector=None):
        q = r["question"]
        s = np.zeros(len(self.chunks))
        for word in set(words(q)):
            hits = self.index.get(word, [])
            idf = math.log((len(s) + 1) / (len(hits) + 0.5))
            for i, w in hits:
                s[i] += w * idf
        d = self.dense @ (embed([q])[0] if vector is None else vector)
        valid = {k for k, v in self.docs.items() if allowed(v, r)}
        ids = np.array([i for i, c in enumerate(self.chunks) if c[0] in valid], dtype=int)

        def order(x):
            return ids[np.argsort(-x[ids], kind="stable")]

        scores = {"Sparse": s, "Dense": d}
        hybrid = np.zeros(len(s))
        for x in (s, d):
            hybrid[order(x)] += 1 / (self.models["fusion"] + np.arange(len(ids)))
        scores["Hybrid"] = hybrid
        pool = order(hybrid)[:20].tolist()
        if method in ("lexical", "semantic"):
            w = self.models[method]["weights"]
            score = {i: float(np.dot(features(q, self.chunks[i][-1], d[i])[: len(w)], w)) for i in pool}
            return sorted(score, key=score.get, reverse=True), score, []
        x = scores[method]
        ranked = order(x)[:20].tolist()
        path = []
        if links:
            eligible = [e for e in self.edges if e["source"] in valid]
            sections = re.findall(r"(?i)section\s+(\d+)", q)
            seeds = [e for e in eligible if e["chunk"] in ranked[:10]]
            seeds.sort(key=lambda e: ranked.index(e["chunk"]))
            nodes = {"Contract Act §" + n for n in sections if "contract" in q.lower()}
            if not sections and seeds:
                nodes = {seeds[0]["node"]}
            matches = [e for e in eligible if e["node"] in nodes]
            if matches:
                anchor = next((e for e in seeds if e in matches), None)
                targets = [e for e in matches if not anchor or e["source"] != anchor["source"]]
                if not targets and sections:
                    targets = matches
                if targets:
                    target = max(targets, key=lambda e: x[e["chunk"]])
                    path = ([anchor] if anchor and anchor != target else []) + [target]
                    i = target["chunk"]
                    ranked = ([i] + [j for j in ranked if j != i])[:20]
        return ranked, {i: float(x[i]) for i in ranked}, path

    def answer(self, q, ids, path):
        keys = set(words(q))
        choices = []
        for i in ids[:5]:
            t = self.chunks[i][-1]
            for m in re.finditer(r"[^.!?]+[.!?]", t):
                sentence = m[0].strip()
                if m.start() == 0 or len(sentence) < 45:
                    continue
                overlap = keys.intersection(words(sentence))
                if not overlap:
                    continue
                limit = bool(
                    re.search(
                        r"\b(?:however|unless|cannot|barred|voluntary|estoppel|no further|precluded|discharged|not entitled|no claim|final settlement)\b",
                        sentence,
                        re.I,
                    )
                )
                choices.append((len(overlap), limit, i, sentence))
        if not choices or max(choices)[0] < min(2, max(1, len(keys))):
            return []
        choices.sort(reverse=True)
        chosen = []
        if path:
            e = path[-1]
            t = self.chunks[e["chunk"]][-1]
            a = e["start"] - self.chunks[e["chunk"]][1]
            text = t[max(0, t.rfind(". ", 0, a) + 2 if ". " in t[:a] else 0) :]
            end = text.find(". ", text.find(e["quote"]) + len(e["quote"]))
            chosen.append(("Graph", e["chunk"], text[: end + 1] if end >= 0 else text))
        for constrained in (True, False, False, False):
            for n, limit, i, sentence in choices:
                if constrained and (not limit or n < 2):
                    continue
                if any(sentence in c[2] for c in chosen):
                    continue
                chosen.append(("Check qualification" if limit else "Extract", i, sentence))
                break
        return chosen
