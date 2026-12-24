import streamlit as st
import re, hashlib
from pathlib import Path
from collections import Counter
from evidence import date, pdf, read, files, public, payment, entities, checks, question
from engine import embed, rows
from search import Library, load

from meeting import predict, resolve_actions

st.set_page_config(page_title="Vaidh · Evidence review", layout="wide")
st.markdown(
    """<style>
h1,h2,h3 {font-family:Georgia,serif!important;letter-spacing:-.015em!important;line-height:1.25!important}
h1 {font-size:1.85rem!important}
h2 {font-size:1.48rem!important}
h3 {font-size:1.28rem!important}
.stMainBlockContainer {max-width:1140px;padding-top:3.8rem}
.stMarkdown p, .stMarkdown a, [data-testid="stText"], [data-testid="stText"] pre,
[data-baseweb="select"] *, input {font-size:1.05rem!important;line-height:1.55!important}
[data-testid="stText"], [data-testid="stText"] pre {font-family:inherit!important;white-space:pre-wrap;overflow-wrap:anywhere}
[data-testid="stCaptionContainer"] {opacity:1!important}
[data-testid="stCaptionContainer"] p {font-size:.98rem!important;color:#36504c!important;line-height:1.5!important}
[data-testid="stBadge"], [data-testid="stBadge"] span, .stBadge {font-size:.94rem!important}
label p, summary p {font-size:1rem!important}
a {color:#075f57!important;text-underline-offset:3px}
[data-testid="stExpander"],[data-testid="stVerticalBlockBorderWrapper"] {border-color:#d4e0db}
[data-testid="stExpander"] {background:white;border-radius:12px}
[data-testid="stExpander"] summary p {color:#12574d;font-size:1rem!important}
[data-testid="stMetric"] {border-top:3px solid #28746a;padding:12px;background:white}
[data-testid="stMetricValue"] {font-size:1.45rem!important}
.stButton button {min-height:2.8rem;background:white;color:#075f57;border:1px solid #9fbeb6}
.stButton button:hover {background:#e7f3ed;border-color:#175f54}
.stButton p {font-weight:600;font-size:1rem!important}
[data-testid="stSidebar"] .stRadio label {padding:.3rem .1rem}
[data-testid="stSidebar"] .stRadio label p {font-size:1.04rem!important}
@media(max-width:700px) {
h1 {font-size:1.6rem!important}
.stMainBlockContainer {padding-inline:1rem}
.st-key-comparison [data-testid="stHorizontalBlock"] {display:grid;grid-template-columns:1fr 1fr;gap:.45rem}
.st-key-comparison [data-testid="stColumn"] {min-width:0!important;width:100%!important}
.st-key-comparison [data-testid="stColumn"]:last-child {grid-area:1/2;text-align:right}
.st-key-comparison [data-testid="stColumn"]:nth-child(2)::before {content:"First account"}
.st-key-comparison [data-testid="stColumn"]:nth-child(3)::before {content:"Reply"}
.st-key-comparison [data-testid="stColumn"]::before {font-size:.92rem;color:#36504c}
}
</style>""",
    unsafe_allow_html=True,
)
state = st.session_state


def switch():
    for k in list(state):
        if k not in ("client", "screen"):
            del state[k]


with st.sidebar:
    st.title("Vaidh.")
    st.caption("Evidence workspace")
    client = st.radio(
        "Client folder",
        ["a", "b"],
        format_func=lambda x: "Client " + x.upper(),
        horizontal=True,
        key="client",
        on_change=switch,
    )
    screen = st.radio("Workspace", ["Review", "Sources", "Research", "Benchmarks"], key="screen")
    st.divider()
    st.caption(
        "Local session · Fictional case files\n\nClients share the law library. Switching client clears uploads and private results."
    )
    if st.button("Reset workspace"):
        switch()
        st.rerun()

private = files(client)
pages = load("pages")
uploads = state.setdefault("uploads", {})
private.update({k: v[0] for k, v in uploads.items()})


def raw(name):
    return private[name] if name in private else Path("data/raw_pdfs", name).read_bytes()


def showpage(data, n):
    with pdf.open(stream=data, filetype="pdf") as d:
        st.image(d[n - 1].get_pixmap(matrix=pdf.Matrix(1.6, 1.6)).tobytes("png"), width="stretch")


@st.dialog("Source inspection", width="large")
def source(name, n=1, quote="", offset=None):
    st.write(name, " · page ", n)
    if name == "response_v1.pdf":
        st.warning("Original preserved · A newer copy exists (v2).")
    if offset is not None:
        st.caption(f"Character {offset}")
    if quote:
        st.text(quote)
    showpage(raw(name), n)


@st.cache_resource
def library():
    return Library()


def minutes():
    m = rows("meetings/public_eval")[0]
    assert m["meeting_id"] == "matter-a-meeting" and client == "a"
    if "roles" not in state:
        state.roles = predict(m)
    transcript = Path(m["source_file"]).read_text("utf8")
    turns = {x[1]: x[0] for x in re.finditer(r"\[(M\d+)\].*", transcript)}
    st.subheader("Preparation meeting")
    st.caption(
        "7 April 2026 · Draft minutes from predicted roles and explicit wording. Check each turn before acting."
    )
    groups = {
        "Pending work": [],
        "Decisions & revisions": [],
        "Evidence & dates": [],
        "Risks & uncertainty": [],
    }
    for s, r in zip(m["spans"], state.roles):
        tid, t = s["turn_id"], s["text"]
        if t.startswith("Decision:") or "not agreed to" in t:
            groups["Decisions & revisions"].append((tid, t))
        elif r == "ACTION_ITEM" and re.match("I will |We also need someone|[A-Z][a-z]+, please ", t):
            owner = (
                s["speaker"]
                if t.startswith("I will")
                else t.split(",")[0] if ", please " in t else "not stated"
            )
            due = re.match(rf"\s*by ({date})", transcript[s["offset_end"] :])
            groups["Pending work"].append(
                (tid, f"{owner} · due {due[1] if due else 'not stated'} — {t}")
            )
        elif r == "RISK" or re.search("cannot locate|uncertainty|not checked|does not prove", t):
            groups["Risks & uncertainty"].append((tid, t))
        elif r in ("FACT", "DOCUMENT_STATUS", "SCHEDULED_EVENT") or re.search(
            date + "|missing payment date|invoice total", t
        ):
            groups["Evidence & dates"].append((tid, t))
    pending,changed,review = resolve_actions(groups['Pending work'],turns)
    groups['Pending work'] = pending
    groups['Changed or cancelled work'] = changed
    groups['Risks & uncertainty'].extend(review)
    for title, items in groups.items():
        st.markdown("**" + title + "**")
        for tid, t in items:
            with st.expander(tid + " · " + t):
                st.text(turns[tid])
                for original in re.findall(r'from (M\d+)|for (M\d+)',t):
                    key=next((v for v in original if v),None)
                    if key and key in turns:
                        st.text(turns[key])
    with st.expander("All predicted roles · open transcript"):
        for s, r in zip(m["spans"], state.roles):
            st.text(f"{s['turn_id']}  {r}  {s['text']}")
        st.text(transcript)


def review():
    st.title("Payment review")
    st.caption(
        "Select an amount or date to see who said it and where. Neither account proves a bank transfer."
    )
    choices = list(private)
    if client == "a":
        choices = ["petition.pdf", "response_v1.pdf", "response_v2.pdf"] + list(uploads)
    left, right = st.columns(2)
    first = left.selectbox(
        "First account", choices, index=choices.index(state.get("account", choices[0]))
    )
    second = right.selectbox(
        "Current reply", choices, index=choices.index(state.get("current", choices[1]))
    )
    state.account, state.current = first, second
    data = [payment(read(private[n])[0] if n not in uploads else uploads[n][1]) for n in [first, second]]
    with st.container(border=True, key="comparison"):
        for field in ("Status", "Amount", "Payment date"):
            values = [d.get(field, ("Missing", "")) for d in data]
            cols = st.columns([1.25, 2, 2, 1.05], vertical_alignment="center")
            cols[0].markdown(f"**{field}**")
            for j, (v, t) in enumerate(values):
                if t:
                    if cols[j + 1].button(v, key=field + str(j), width="stretch"):
                        source([first, second][j], 1, t)
                else:
                    cols[j + 1].write("Missing")
            if not all(t for v, t in values):
                cols[3].badge("Incomplete", color="gray")
            elif values[0][0] != values[1][0]:
                cols[3].badge("Disagree", color="orange")
            else:
                cols[3].badge("Match", color="green")
    if client == "a":
        old = payment(read(private["response_v1.pdf"])[0])
        if st.button("Trace original citation · " + old["Payment date"][0]):
            source("response_v1.pdf", 1, old["Payment date"][1])
        if second == "response_v2.pdf":
            with st.container(border=True):
                st.subheader("What changed in the reply?")
                for col, (field, (value, _)) in zip(st.columns(3), old.items()):
                    current = data[1].get(field, ["Missing"])[0]
                    col.metric(
                        field,
                        current,
                        "Unchanged" if value == current else "Previously " + value,
                        delta_color="off",
                    )
                st.caption(
                    "One revised account. Keeping both versions does not create a second witness."
                )
    q = st.text_input(
        "Ask these files about an invoice",
        placeholder="What amount and payment date are stated for INV-2026-017?",
    )
    if q:
        inv = re.search(r"INV-[\d-]+", q, re.I)
        for n, d in zip([first, second], data):
            text = uploads[n][1] if n in uploads else read(private[n])[0]
            if inv and inv[0].lower() not in text.lower():
                st.info("No matching invoice in " + n)
            else:
                with st.expander(
                    n + " · " + " / ".join(d.get(f, ["Missing"])[0] for f in ("Amount", "Payment date")),
                    expanded=True,
                ):
                    st.text(d.get("Amount", ["", "No supported payment sentence"])[1])
                    showpage(private[n], 1)
    if client == "a":
        st.divider()
        with st.expander("Check nine claims against their sources"):
            tests = checks(client, {d["document_id"]: d for d in rows("clean_corpus/documents")})
            counts = Counter(x["decision"] for x in tests)
            st.write(
                f"Accuracy {sum(x['decision']==x['expected'] for x in tests)}/9 · {counts['supported']} supported · {counts['unsupported']} unsupported · {counts['needs review']} need review"
            )
            st.caption(
                "C03 → C04 keeps the claim fixed and changes only the evidence. Rules cover explicit payment language and attribution."
            )
            st.dataframe([{k: v for k, v in x.items() if k != "text"} for x in tests], hide_index=True)
            for x in tests:
                if x["text"]:
                    with st.expander(x["case"] + " · " + x["decision"] + " · " + x["source"]):
                        st.write(x["claim"])
                        st.text(x["text"])
                        st.caption(f"Offset {x['offset']} · {x['reason']}")
                        if x["source"] in private:
                            showpage(private[x["source"]], 1)
        minutes()


def intake():
    st.title("Source register")
    upload = st.file_uploader("Add a PDF to this client · first page only for new files", type="pdf")
    lang = st.radio("Reading language", ["eng", "hin"], horizontal=True)
    demo = st.button("Try an unreadable file")
    if demo or upload:
        data = b"invalid" if demo else upload.getvalue()
        sha = hashlib.sha256(data).hexdigest()
        other = "b" if client == "a" else "a"
        if any(
            f["sha256"] == sha and f["path"].startswith("data/matters/matter-" + other + "/")
            for f in load("file_manifest")["files"]
        ):
            st.error("This file belongs to another folder. Import refused.")
            return
        known = {v["sha"]: k for k, v in pages.items()}
        known.update({hashlib.sha256(v).hexdigest(): k for k, v in private.items()})
        if sha in known:
            aliases = state.setdefault("aliases", {})
            aliases[upload.name] = known[sha]
            st.success("Identical bytes · alias for " + known[sha])
        else:
            try:
                t, method = read(data, 1, lang)
                name = sha[:10] + " · " + upload.name
                uploads[name] = (data, t, method)
                private[name] = data
            except Exception as ex:
                st.error("Cannot read this PDF. Export an unlocked, legible copy and retry.")
                st.code(f"PDF open / extraction · {type(ex).__name__} · {sha[:12]}")
    if state.get("aliases"):
        st.write(state.aliases)
    name = st.selectbox("Open source", list(private) + list(public))
    n = public.get(name, 1)
    data = raw(name)
    if name in pages:
        t, method = pages[name]["text"], pages[name]["method"]
    elif name in uploads:
        t, method = uploads[name][1:]
    else:
        t, method = read(data)
    st.caption(
        f"{'Shared' if name in pages else 'Client '+client.upper()} · {method} · page {n} · SHA-256 {hashlib.sha256(data).hexdigest()}"
    )
    a, b = st.columns(2)
    with a:
        showpage(data, n)
    with b:
        st.text(t)
        for label, m in entities(t):
            if st.button(label + " · " + m[0], key=f"{label}{m.start()}"):
                source(name, n, m[0], m.start())


def passage(lib, i):
    key, a, b, t = lib.chunks[i]
    d = lib.docs[key]
    st.caption(f"{key} · {a}–{b} · {d['decision_date'] or 'Undated'}")
    st.text(t)
    for p in d.get("page_map") or []:
        if p["offset_start"] < b and p["offset_end"] > a:
            st.caption("Original page " + str(p["page"]))
            showpage(raw(key.replace("-extract", "_source_en.pdf")), p["page"])


def research():
    st.title("Library research")
    try:
        lib = library()
    except (OSError, ValueError) as exc:
        st.error(
            "Search is unavailable. Rebuild the index with engine.py, then run rank.py and restart the app."
        )
        st.code(f"Search index load · {type(exc).__name__}")
        return
    st.caption(
        f"Sparse + Dense · each covers 244 records / 1,000,000 words · {len(lib.chunks):,} passages"
    )
    presets = {r["query_id"]: r for r in rows("evaluation/retrieval_queries")[:9]}
    if client == "a":
        presets["Petition · Q10"] = dict(
            question=question(read(private["petition.pdf"])[0]), court="Supreme Court of India"
        )
    pick = st.selectbox(
        "Start from",
        ["Typed question"] + list(presets),
        format_func=lambda k: f"{k} · {presets[k]['question']}" if k.startswith("Q") else k,
    )
    r = presets.get(pick, {}).copy()
    if pick.startswith("Petition") and st.button("Inspect petition"):
        source("petition.pdf")
    r["question"] = st.text_input("Question", r.get("question", ""), key="q" + pick)
    if not presets.get(pick):
        c, d, e = st.columns(3)
        r["court"] = c.selectbox("Court", [None, "Supreme Court of India"])
        r["document_type"] = d.selectbox("Type", [None, "judgment", "statutory_extract"])
        until = e.date_input("Decided by", value=None)
        r["decision_date_to"] = str(until) if until else None
    st.caption(
        " · ".join(
            [
                r.get("court") or "Any court",
                (r.get("document_type") or "Any document type").replace("_", " "),
                "Through " + r["decision_date_to"] if r.get("decision_date_to") else "Any date",
            ]
        )
    )
    method = st.radio(
        "Rank passages by",
        ["Hybrid", "Sparse", "Dense", "lexical", "semantic"],
        horizontal=True,
        format_func=lambda x: (
            "Rerank · " + x + (" ★" if x == lib.models["preferred"] else "") if x in lib.models else x
        ),
    )
    st.caption(
        "Sparse matches words. Dense matches meaning. Hybrid combines both. The starred reranker reorders Hybrid’s top 20 and was selected on validation."
    )
    graph = method == "Hybrid" and st.checkbox("Follow source links · compare both answers")
    q = r["question"].strip()
    if not q:
        return
    vectors = state.setdefault("vectors", {})
    if q not in vectors:
        vectors[q] = embed([q])[0]
    for enabled in ([False, True] if graph else [False]):
        ids, scores, path = lib.search(r, method, enabled, vectors[q])
        st.subheader("With linked evidence" if enabled else "What the sources say")
        if enabled:
            if not path:
                st.info("No eligible section path. The order is unchanged.")
            for e in path:
                with st.expander(e["node"] + " ↔ " + e["source"]):
                    st.text(e["quote"])
                    passage(lib, e["chunk"])
            st.caption(
                "A mention does not establish agreement. The linked passage is promoted ahead of similarity scores."
            )
        answer = lib.answer(q, ids, path)
        if not answer:
            st.warning("Insufficient matching evidence in these passages.")
        else:
            st.caption("Source excerpts · Check qualifications, quoted opinions and later law.")
            for tag, i, t in answer:
                st.write(t)
                with st.expander(f"{tag} · #{ids.index(i)+1} · " + lib.docs[lib.chunks[i][0]]["title"]):
                    passage(lib, i)
        st.subheader("Ranked passages")
        for j, i in enumerate(ids, 1):
            with st.expander(f"{j:02}  ·  {scores[i]:.4f}  ·  " + lib.docs[lib.chunks[i][0]]["title"]):
                passage(lib, i)


def benchmarks():
    st.title("Evaluation notebook")
    st.caption("Supplied examples · CPU · incomplete relevance judgments")
    st.write(
        "Recall measures how much of the known evidence appears in the first five results. MRR rewards placing the first useful result near the top."
    )
    st.table(
        [{**x, "Recall5": f"{x['Recall5']:.1%}", "MRR5": f"{x['MRR5']:.3f}"} for x in load("means")]
    )
    st.write(
        "Same document and text hash, at least half the reference covered. Q01 moves from fourth to fifth via Contract Act §74. Q02 finds no eligible path. Q09 already ranks first."
    )
    st.caption(
        "The 2005 cutoff excludes the 2015 judgment sc-a2ed0c333c005b26 from Q01. A statute without court or date remains eligible for Q09."
    )
    st.write("Selected reranker on eight held-out questions — " + load("rankers")["preferred"])
    with st.expander("Ranker weights, validation and checked examples"):
        st.json(load("rankers"))
        st.dataframe(load("pairs"))
        st.dataframe([x for x in load("scores") if client == "a" or x["case"] != "Q10"])
    st.subheader("Meeting roles · 337 spans")
    for col, (key, v) in zip(st.columns(2), load("roles").items()):
        col.metric(key + " · macro-F1", f"{v['macro']:.3f}")
        col.dataframe(v["classes"])
    st.caption(
        "Recurring templates limit transfer. The classifier can mistake a historical date for a deadline."
    )
    st.line_chart([x["dev"] for x in load("training")])
    st.subheader("OCR · two controlled scans")
    st.dataframe(load("ocr"), hide_index=True)
    st.caption(
        "NFC and collapsed whitespace on both sides. Hindi word boundaries come from the OCR layer. Check punctuation against the page."
    )
    st.subheader("Hybrid · three passes over ten queries")
    st.dataframe(load("benchmark"), hide_index=True)
    st.write(
        "Repeated queries skipped encoding. Compare the measured before/after times in the table; fixed condition order and CPU load limit generalisation. Ranking and memory costs remain. RSS is sampled after requests. The dense scan and full sort grow with the corpus. A GPU could accelerate matrix operations, while sorting and term lookups remain CPU work."
    )


{"Review": review, "Sources": intake, "Research": research, "Benchmarks": benchmarks}[screen]()
