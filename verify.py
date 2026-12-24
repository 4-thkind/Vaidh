from streamlit.testing.v1 import AppTest
import re
from pathlib import Path
from engine import rows
from evidence import checks, payment
from search import load, Library, allowed
from rank import words
from meeting import predict, resolve_actions

lib = Library()
task=[('M01','Meera · due not stated — I will collect the bank statement.')]
pending,history,review=resolve_actions(task,{'M02':'[M02] Nisha: Cancel the bank statement collection.'})
assert not pending and history and not review
assert resolve_actions(task,{'M02':'[M02] Nisha: Could we cancel the bank statement collection?'})[0]==task
assert resolve_actions(task,{'M02':'[M02] Nisha: Do not cancel the bank statement collection.'})[0]==task
assert resolve_actions(task,{'M02':'[M02] Nisha: The client cancelled the bank statement request yesterday.'})[0]==task
assert resolve_actions(task,{'M02':'[M02] Nisha: Cancel the research note.'})[0]==task
both=task+[('M01','Arjun · due not stated — I will prepare the research note.')]
assert resolve_actions(both,{'M02':'[M02] Nisha: Cancel that task.'})[2]
updated=resolve_actions(both,{'M02':'[M02] Nisha: The deadline for the research note is now 12 April 2026.'})
assert '12 April 2026' in updated[0][1][1] and updated[1]
postponed=resolve_actions(task,{'M02':'[M02] Nisha: Postpone the bank statement collection until 12 April 2026.'})
assert '12 April 2026' in postponed[0][0][1] and postponed[1]
assert len(load('predictions_train'))==3893 and len(load('predictions_dev'))==316
assert len({c[0] for c in lib.chunks}) == 244
pairs = load("pairs")
assert len({(r["question_id"], r["passage"]) for r in pairs}) == 80
assert pairs[2]['label']==1 and pairs[30]['label']==1
for qid in {r['question_id'] for r in pairs}:
    labels={r['label'] for r in pairs if r['question_id']==qid}
    assert labels=={0,1}
held = {r["family"] for r in pairs if r["validation"]}
assert len(held) == 2 and all(r["validation"] == (r["family"] in held) for r in pairs)
assert words("Sec. 74 claims") == words("Section 74 claim")
assert len(load("pages")["controlled_ocr_hi_scan.pdf"]["text"].split()) > 30
assert len(load("predictions")) == 2 * 337
for r in pairs:
    assert lib.docs[r["document_id"]]["text"][r["offset_start"] : r["offset_end"]] == r["passage"]
assert all(x["decision"] == x["expected"] for x in checks("a", lib.docs))
assert not checks("b", lib.docs)
assert all("LOTUS" not in str(x) and "160,000" not in str(x) for x in checks("a", lib.docs))
assert payment("INR 27,000 was paid on 1 August 2024.")["Amount"][0] == "INR 27,000"
assert not payment("The invoice was issued on 1 August 2024.")
assert (
    Path("data/raw_pdfs/statute_contract_source_hi.pdf").read_bytes()
    == Path("data/raw_pdfs/statute_contract_source_hi_duplicate.pdf").read_bytes()
)
assert predict(rows("meetings/public_eval")[0]) == [
    x["prediction"]
    for x in load("predictions")
    if x["meeting"] == "matter-a-meeting" and x["model"] == "adapted"
]
for o in load("orders"):
    if o["method"] in ("lexical", "semantic"):
        ids, scores, _ = lib.search(o["query"], o["method"])
        assert ids == [v["chunk"] for v in o["results"]]
        assert all(scores[a] >= scores[b] for a, b in zip(ids, ids[1:]))
    for v in o["results"]:
        assert allowed(lib.docs[v["document"]], o["query"])
a = AppTest.from_file("app.py", default_timeout=60).run()


def check():
    assert not a.exception, [x.message for x in a.exception]


def labels():
    return [b.label for b in a.button]


check()
assert "28 March 2026" in labels()
a.selectbox[1].select("response_v2.pdf").run()
check()
assert "30 March 2026" in labels() and "28 March 2026" in labels()[-2]
a.button[-2].click().run()
check()
assert any("newer copy" in w.value for w in a.warning)
a.radio(key="screen").set_value("Research").run()
check()
for name in ["Q01", "Q09", "Petition · Q10"]:
    a.selectbox[0].select(name).run()
    check()
    if not a.checkbox[0].value:
        a.checkbox[0].check().run()
    check()
a.radio(key="screen").set_value("Review").run()
check()
assert "30 March 2026" in labels()
a.radio(key="client").set_value("b").run()
check()
assert "roles" not in a.session_state and "vectors" not in a.session_state
a.radio(key="screen").set_value("Review").run()
check()
a.text_input[0].set_value("INV-2026-017").run()
check()
assert "INR 160,000" in labels()
assert not any(re.search("A-CEDAR|Nisha|Meera|480,000 was paid", t.value) for t in a.text)
a.radio(key="screen").set_value("Sources").run()
check()
a.button[0].click().run()
check()
assert a.error
a.radio(key="screen").set_value("Benchmarks").run()
check()
print("Evidence, models, orders and Streamlit scenarios passed")
