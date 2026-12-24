import numpy as np
import re
from engine import corpus, rows, save, embed

# Each anchor delimits a checked finding, contention or procedural fact in its own case.
notes = [
    [
        (
            "The High Court committed",
            "It is fairly",
            "Which statutory proviso did the High Court overlook the rules under?",
            "section 115 oversight",
        ),
        (
            "It is fairly",
            "8. A combined",
            "What did counsel concede about presenting the retirement rules?",
            "counsel concession",
        ),
        (
            "A combined reading",
            "9. In the result",
            "Who had power to accept voluntary retirement?",
            "authority to retire",
        ),
        (
            "In the result, the appeal succeeds",
            None,
            "What became of the suit and costs on appeal?",
            "final relief",
        ),
    ],
    [
        (
            "Therefore, we hold that writ",
            "The impugned orders",
            "Was the writ petition maintainable?",
            "maintainability",
        ),
        (
            "The impugned orders",
            "Before parting",
            "What remedy was ordered against the illegal orders?",
            "quashing",
        ),
        (
            "Before parting with the case",
            "It is regrettable",
            "Why did the advocate claim to carry a licensed weapon?",
            "self defence explanation",
        ),
        (
            "It is regrettable",
            "Such conduct",
            "How did the court assess carrying firearms in terms of professional dignity?",
            "professional criticism",
        ),
    ],
    [
        (
            "Keeping in view the recommendations",
            "For the above reasons I reject",
            "What punishment does the quoted construction of 276-B allow for companies?",
            "fine under 276-B",
        ),
        (
            "For the above reasons I reject",
            "I would like to answer",
            "Did inability to imprison corporations defeat FERA prosecution in this opinion?",
            "FERA prosecution objection",
        ),
        (
            "I would like to answer the reference",
            "The remaining matters",
            "What disposition of the appeal did the author propose?",
            "appeal outcome",
        ),
        (
            "The remaining matters be listed",
            None,
            "Where should the remaining matters be listed?",
            "further listing",
        ),
    ],
    [
        (
            "The question whether his contract of employment",
            "But the question as",
            "Why did continuing employment as principal officer concern controlled business liability?",
            "old contract liability",
        ),
        (
            "But the question as to whether he became",
            "The High Court, therefore",
            "Could the tribunal decide employee status under section 11(1)?",
            "new corporation status",
        ),
        (
            "The High Court, therefore, was right",
            "The appeal thus",
            "What liberty remained after the High Court split the claim?",
            "reserved jurisdiction dispute",
        ),
        (
            "The appeal thus fails",
            "S.B.W.",
            "Who succeeded on appeal and were costs awarded?",
            "costs disposition",
        ),
    ],
    [
        (
            "In the face of these recitals",
            "If this were the true",
            "Why reject postponement until registration or balance payment?",
            "recitals on effective date",
        ),
        (
            "If this were the true",
            "It is only necessary",
            "On immediate title transfer what effect would the February talabs have according to this reasoning?",
            "conditional timeliness",
        ),
        (
            "We would accordingly allow",
            "By COURT",
            "What decree would the minority grant?",
            "minority remedy",
        ),
        (
            "By COURT.-In accordance",
            None,
            "What was the binding majority disposition?",
            "majority outcome",
        ),
    ],
]

# Additional supporting passages found by rereading all twenty source contexts.
also_relevant = {(0, 0, 2), (1, 3, 2)}


def checked():
    docs = list(corpus()[0].values())
    train = {s["document_id"] for s in rows("clean_corpus/splits") if s["split"] == "train"}
    refs = [p for r in rows("evaluation/retrieval_reference_passages") for p in r["relevant_passages"]]
    pairs = []
    for i, group in enumerate(notes):
        d = docs[i]
        key = d["document_id"]
        assert key in train and all(key != r["document_id"] for r in refs)
        t = d["text"]
        for j, (_, _, q, topic) in enumerate(group):
            for k in range(len(group)):
                start, end, _, focus = group[k]
                a = t.rindex(start)
                b = len(t) if not end else t.index(end, a)
                passage = t[a:b].rstrip()
                assert not any(passage in r["exact_text"] or r["exact_text"] in passage for r in refs)
                pairs.append(
                    dict(
                        question_id=f"T{i}{j}",
                        question=q,
                        document_id=key,
                        family=d["case_family_id"],
                        validation=i >= 3,
                        offset_start=a,
                        offset_end=a + len(passage),
                        passage=passage,
                        label=int(j == k or (i, j, k) in also_relevant),
                        reason=(
                            "Supporting evidence for " + topic + "; relevance is not restricted to the anchor passage"
                            if (i,j,k) in also_relevant else
                            "Directly addresses " + topic if j == k else
                            f"Same dispute, addresses {focus} instead of {topic}"
                        ),
                    )
                )
    return pairs


stop = set(
    "the what that does how from when this which with where and are for any can have has was not who why must did will may should under into than about there been their had would".split()
)


def words(t):
    t = re.sub(r"\b(?:sec\.?|s\.)\s*(?=\d)", "section ", t.lower())
    tokens = re.findall(r"\b\w{3,}\b|\b\d+\b", t)
    return [
        x[:-1] if len(x) > 4 and x.endswith("s") and not x.endswith(("ss", "is", "us")) else x
        for x in tokens
        if x not in stop
    ]


def features(q, t, cos):
    a, b = words(q), words(t)
    hits = len(set(a) & set(b))
    phrases = set(zip(a, a[1:]))
    adjacent = len(phrases.intersection(zip(b, b[1:])))
    return [hits / max(1, len(set(a))), hits / max(1, len(set(b))), adjacent / max(1, len(phrases)), cos]


def fusion_validation(pairs):
    from search import Library

    lib = Library({})
    trials = {}
    for k in (25, 8, 60):
        lib.models["fusion"] = k
        rr = []
        questions = {r['question_id']:r for r in pairs}
        for qid,row in questions.items():
            ids, _, _ = lib.search(row)
            references = [r for r in pairs if r['question_id']==qid and r['label']]
            rr.append(
                next(
                    (
                        1 / rank
                        for rank, i in enumerate(ids[:5], 1)
                        for key, a, b, _ in [lib.chunks[i]]
                        for ref in references
                        if key == ref['document_id'] and min(b, ref['offset_end']) - max(a, ref['offset_start']) >= (ref['offset_end'] - ref['offset_start']) / 2
                    ),
                    0,
                )
            )
        trials[k] = float(np.mean(rr))
    return trials


def train():
    pairs = checked()
    save("pairs", pairs)
    q = embed([r["question"] for r in pairs])
    p = embed([r["passage"] for r in pairs])
    X = np.array([features(r["question"], r["passage"], v) for r, v in zip(pairs, (q * p).sum(1))])
    y = np.array([r["label"] for r in pairs])
    n = sum(not r["validation"] for r in pairs)
    models = {}

    def fit(size, k):
        a = X[:size, :k]
        # Pairwise logistic loss on relevant minus distractor.
        delta = np.vstack(
            [(u[v == 1,None,:] - u[None,v == 0,:]).reshape(-1,k)
             for u, v in zip(a.reshape(-1, 4, k), y[:size].reshape(-1, 4))]
        )
        w = np.zeros(k)
        history = {}
        for step in range(400):
            w += 0.4 * ((delta.T @ (1 / (1 + np.exp(delta @ w)))) / len(delta) - 0.008 * w)
            if step in (0, 99, 199, 399):
                history[step + 1] = float(np.logaddexp(0, -delta @ w).mean() + 0.004 * (w @ w))
        return w, history

    configs = {"lexical": 3, "semantic": 4}
    for name, k in configs.items():
        w, loss = fit(n, k)
        scores = (X[n:, :k] @ w).reshape(-1, 4)
        rr = [
            1 / next(rank for rank,index in enumerate(np.argsort(-s,kind='stable'),1) if v[index])
            for s, v in zip(scores, y[n:].reshape(-1, 4))
        ]
        models[name] = dict(
            validation=float(np.mean(rr)), RR=rr, selection_loss=loss, validation_scores=scores.tolist()
        )
    # Prefer the cosine feature on a tie for questions with paraphrased evidence.
    models["preferred"] = max(configs, key=lambda k: (models[k]["validation"], configs[k]))
    trials = fusion_validation(pairs[n:])
    models["fusion_validation"] = trials
    models["fusion"] = max(trials, key=trials.get)
    for name, k in configs.items():
        w, loss = fit(len(y), k)
        models[name].update(weights=w.tolist(), final_loss=loss)
    save("rankers", models)
    print(models)


if __name__ == "__main__":
    train()
