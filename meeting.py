import numpy as np
import sys
import re
from pathlib import Path
from engine import rows, embed, save
from threadpoolctl import threadpool_limits

threadpool_limits(1)
roles = "OTHER FACT LEGAL_REFERENCE LEGAL_INTERPRETATION DOCUMENT_STATUS ACTION_ITEM DECISION RECOMMENDATION OPEN_QUESTION RISK SCHEDULED_EVENT DEADLINE".split()


def resolve_actions(actions, turns):
    """Apply explicit later task changes, retaining uncertain matches for review."""
    pending = list(actions)
    changed, review = [], []
    ignored = set('i we will shall the a an to of for by on in is it this that task action please decision '
                  'cancel cancelled withdraw withdrawn drop replace supersede defer postpone deadline now '
                  'instead from with due not stated request collect prepare send ask get'.split())
    def terms(text):
        text=re.sub(r'\d{1,2}\s+[A-Z][a-z]+\s+\d{4}','',text)
        return {w.rstrip('s') for w in re.findall(r'[a-z]{3,}',text.lower()) if w not in ignored}
    for tid,text in turns.items():
        flat = re.sub(r'^\[M\d+\]\s*\w+:\s*','',text)
        cancel = re.search(r'\b(cancel|withdraw|drop|supersede|replace|defer|postpone|hold off on|do not proceed with)\b',flat,re.I)
        revised = re.search(r'\bdeadline\b.*\b(now|revised|moved|instead)\b',flat,re.I)
        if cancel and (re.search(r'\b(?:do not|not to|never)\s+(?:cancel|withdraw|drop|replace|defer|postpone)\b',flat,re.I)
                       or not re.search(r'^(?:Decision:|Please\b|Cancel\b|Withdraw\b|Drop\b|Replace\b|Defer\b|Postpone\b|Hold off\b|Do not proceed\b)|\b(?:we|I) (?:will |have decided to )?(?:cancel|withdraw|drop|replace|defer|postpone)\b',flat,re.I)):
            continue
        if not (cancel or revised) or re.search(r'\b(could|might|suggest|proposal|consider)\b',flat,re.I):
            continue
        earlier = [(i,old,task) for i,(old,task) in enumerate(pending) if int(old[1:])<int(tid[1:])]
        if not earlier:
            continue
        words = terms(flat)
        matches = [(i,old,task) for i,old,task in earlier if len(words & terms(task.split(' — ')[-1]))>=2]
        if not matches and len(earlier)==1 and re.search(r'\b(this|that) (task|action)\b',flat,re.I):
            matches=earlier
        if len(matches)!=1:
            review.append((tid,'Task change needs review — '+flat))
            continue
        i,old,task=matches[0]
        when=re.search(r'\d{1,2}\s+[A-Z][a-z]+\s+\d{4}',flat)
        if when and (revised or (cancel and cancel[1].lower() in ('defer','postpone'))):
            pending[i]=(old,re.sub(r'· due .*? —',f'· due {when[0]} —',task))
            changed.append((tid,f'Revised deadline for {old} — {flat}'))
        else:
            pending.pop(i)
            status='Deferred' if cancel and cancel[1].lower() in ('defer','postpone','hold off on') else 'Cancelled or superseded'
            changed.append((tid,f'{status} action from {old} — {task}'))
    return pending,changed,review


def inputs(m):
    t = Path(m["source_file"]).read_text("utf8")
    spans = m["spans"]
    sentences = [t[s["offset_start"] : s["offset_end"]] for s in spans]
    assert sentences == [s["text"] for s in spans]
    return [f"{s['speaker']}: {sentences[i]}" for i, s in enumerate(spans)]


def context(v):
    zero = np.zeros_like(v[:1])
    return np.hstack([v, 0.32 * np.vstack([zero, v[:-1]]), 0.32 * np.vstack([v[1:], zero])])


def forward(x, w):
    a, b, c, d = w
    hidden = np.maximum(0, x @ a + b)
    logits = (x[:, :384] + hidden @ c) @ d
    return hidden, logits


def predict(m):
    w = list(np.load("meeting.npz").values())
    return [roles[i] for i in forward(context(embed(inputs(m))), w)[1].argmax(1)]


def report(y, p):
    result = {}
    for i, r in enumerate(roles):
        n = int((y == i).sum())
        k = int((p == i).sum())
        tp = int(((p == i) & (y == i)).sum())
        result[r] = dict(
            precision=tp / max(k, 1), recall=tp / max(n, 1), F1=2 * tp / max(n + k, 1), support=n
        )
    return result, float(np.mean([v["F1"] for v in result.values()]))


def dataset(split):
    ms = rows("meetings/" + split)
    samples = [(m["meeting_id"], s["span_id"], roles.index(s["label"])) for m in ms for s in m["spans"]]
    return (
        np.vstack([context(embed(inputs(m))) for m in ms]),
        np.array([s[-1] for s in samples]),
        samples,
    )


def export_training_predictions():
    weights = list(np.load('meeting.npz').values())
    for split in ('train','dev'):
        x,y,samples = dataset(split)
        predictions = forward(x,weights)[1].argmax(1)
        save('predictions_'+split,[dict(model='adapted',split=split,meeting=m,span=s,
             gold=roles[int(gold)],prediction=roles[int(pred)])
             for (m,s,_),gold,pred in zip(samples,y,predictions)])
        print('Exported',split,len(predictions),'span predictions')


if __name__ == "__main__" and '--export' not in sys.argv:
    rng = np.random.default_rng(32)

    def rand(n, k):
        return (rng.standard_normal((n, k)) / np.sqrt(n)).astype("f")

    w = [rand(1152, 128), np.zeros(128, "f"), np.zeros((128, 384), "f"), rand(384, 12)]
    initial = [v.copy() for v in w]
    x, y, _ = dataset("train")
    vx, vy, _ = dataset("dev")
    avg, sq = [0] * 4, [0] * 4
    log = []
    best = -1
    step = 0
    # Continue the same adapter from its best dev checkpoint, with gentler updates.
    weights = (len(y) / (len(roles) * np.bincount(y))) ** 0.5
    for epoch in range(44):
        if epoch == 24:
            w = list(np.load("meeting.npz").values())
            avg, sq, step = [0] * 4, [0] * 4, 0
        regularize = epoch >= 24
        rate = 0.0008 if regularize else 0.003
        loss = 0
        for idx in np.array_split(rng.permutation(len(y)), 61):
            step += 1
            z = x[idx]
            if regularize:
                z = z * (rng.random(z.shape) > 0.25).astype("f") / 0.75
            h, l = forward(z, w)
            p = np.exp(l - l.max(1, keepdims=True))
            p /= p.sum(1, keepdims=True)
            target = (np.arange(len(idx)), y[idx])
            loss -= np.log(p[target]).sum()
            p[target] -= 1
            if regularize:
                p *= weights[y[idx], None]
            p /= len(idx)
            g = p @ w[3].T
            gh = (g @ w[2].T) * (h > 0)
            grads = [z.T @ gh, gh.sum(0), h.T @ g, (z[:, :384] + h @ w[2]).T @ p]
            for j, v in enumerate(grads):
                avg[j] = 0.9 * avg[j] + 0.1 * v
                sq[j] = 0.999 * sq[j] + 0.001 * v * v
                w[j] -= rate * (avg[j] / (1 - 0.9**step)) / (np.sqrt(sq[j] / (1 - 0.999**step)) + 1e-8)
        score = report(vy, forward(vx, w)[1].argmax(1))[1]
        log.append(
            dict(epoch=epoch + 1, loss=float(loss / len(y)), dev=score, rate=rate, balanced=regularize)
        )
        if score > best:
            best = score
            np.savez("meeting", *w)
    save("training", log)
    tx, ty, samples = dataset("public_eval")
    metrics = {}
    preds = []
    for name, params in [("initial", initial), ("adapted", list(np.load("meeting.npz").values()))]:
        p = forward(tx, params)[1].argmax(1)
        detail, f = report(ty, p)
        metrics[name] = dict(macro=f, classes=detail)
        preds.extend(
            dict(model=name, meeting=m, span=s, gold=roles[y0], prediction=roles[i])
            for (m, s, y0), i in zip(samples, p)
        )
        print(name, f)
    save("roles", metrics)
    save("predictions", preds)

if __name__ == '__main__':
    export_training_predictions()
