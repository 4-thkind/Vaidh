import streamlit as st
import re, hashlib
from pathlib import Path
from collections import Counter
from evidence import date, pdf, read, files, public, payment, entities, checks, question, decide
from engine import embed, rows
from search import Library, load

from meeting import predict, resolve_actions

st.set_page_config(page_title="Vaidh · Evidence desk", page_icon="▰", layout="wide")
st.markdown(
    """<style>
:root {--desk-red:#bb2233;--desk-orange:#ff8800;--desk-canvas:#f5f2ee;--desk-surface:#fffefc;--desk-ink:#292329;--desk-muted:#665d62;--desk-line:#e2dbd5;--desk-soft:#f8f5f1;--desk-selected:#fbecef}
.stApp,[data-testid="stAppViewContainer"],[data-testid="stMain"] {background:var(--desk-canvas);color:var(--desk-ink)}
[data-testid="stHeader"] {background:var(--desk-canvas)}
h1,h2,h3 {font-family:"Segoe UI",Arial,sans-serif!important;letter-spacing:-.025em!important;line-height:1.25!important;color:var(--desk-ink)}
h1 {font-size:1.85rem!important;font-weight:650!important;margin-bottom:.35rem!important}
h2 {font-size:1.35rem!important;font-weight:650!important}
h3 {font-size:1.18rem!important}
.stMainBlockContainer {max-width:1440px;padding-top:3.5rem;padding-bottom:3rem}
.vaidh-masthead {display:flex;justify-content:space-between;align-items:center;gap:2rem;background:var(--desk-surface);color:var(--desk-ink);padding:1.35rem 1.6rem;border:1px solid var(--desk-line);border-bottom:2px solid var(--desk-red);border-radius:10px 10px 0 0}
.vaidh-brand {font-size:1.9rem;font-weight:750;letter-spacing:.08em;line-height:1}
.vaidh-brand span {color:var(--desk-red)}
.vaidh-masthead p {margin:.55rem 0 0;color:var(--desk-muted);font-size:.98rem}
.vaidh-stamp {font:.73rem/1.8 Consolas,monospace;letter-spacing:.08em;text-align:right;color:var(--desk-muted);white-space:nowrap}
.vaidh-kicker {font:.75rem/1.5 Consolas,monospace;letter-spacing:.1em;text-transform:uppercase;color:var(--desk-muted);margin:.5rem 0 .6rem}
.st-key-matter_controls {background:var(--desk-surface);border:1px solid var(--desk-line);border-top:0;border-radius:0 0 10px 10px;padding:1rem 1.6rem}
.st-key-client [data-testid="stButtonGroup"] {width:100%}
.st-key-client button {min-height:3.25rem;min-width:7rem;flex:1;background:#f1ece7!important;border:1px solid #d4c9c2!important;color:#45363d!important;opacity:1!important}
.st-key-client button * {color:#45363d!important;-webkit-text-fill-color:#45363d!important;opacity:1!important}
.st-key-client button p {font-size:1.12rem!important;font-weight:650!important}
.st-key-client button[aria-checked="true"],.st-key-client button[kind="segmented_controlActive"] {background:#bb2233!important;border-color:#bb2233!important;color:#ffffff!important}
.st-key-client button[aria-checked="true"] *,.st-key-client button[kind="segmented_controlActive"] * {color:#ffffff!important;-webkit-text-fill-color:#ffffff!important}
.st-key-client button:focus-visible {outline:3px solid #292329;outline-offset:3px}
.st-key-workspace_nav {padding:.6rem 0 1rem;border-bottom:1px solid var(--desk-line);margin-bottom:.4rem}
.st-key-workspace_nav [role="radiogroup"] {gap:.6rem!important;flex-wrap:wrap;justify-content:center;width:100%}
.st-key-workspace_nav label[data-baseweb="radio"] {margin:0!important;padding:.6rem 1.15rem;border-radius:7px;border:1px solid transparent;background:transparent;min-height:2.8rem}
.st-key-workspace_nav label[data-baseweb="radio"] p {color:var(--desk-muted)!important;font-weight:550}
.st-key-workspace_nav label[data-baseweb="radio"]:has(input:checked) {background:var(--desk-selected);border-color:#e7bcc3}
.st-key-workspace_nav label[data-baseweb="radio"]:has(input:checked) p {color:#982030!important}
.st-key-case_accounts,.st-key-meeting_notes {background:var(--desk-surface);border:1px solid var(--desk-line);border-radius:10px;padding:1.35rem}
.st-key-meeting_notes {border-top:3px solid #e5ab68}
.st-key-comparison {background:var(--desk-soft);border:1px solid var(--desk-line);border-radius:7px}
.stMarkdown p,.stMarkdown a,[data-testid="stText"],[data-testid="stText"] pre,[data-baseweb="select"] *,input {font-size:1.05rem!important;line-height:1.55!important}
[data-testid="stText"],[data-testid="stText"] pre {font-family:inherit!important;white-space:pre-wrap;overflow-wrap:anywhere}
[data-testid="stCaptionContainer"] {opacity:1!important}
[data-testid="stCaptionContainer"] p {font-size:.96rem!important;color:var(--desk-muted)!important;line-height:1.5!important}
[data-testid="stBadge"],[data-testid="stBadge"] span,.stBadge {font-size:.94rem!important}
label p,summary p {font-size:1rem!important}
a {color:#a32030!important;text-underline-offset:3px}
[data-testid="stExpander"] {background:var(--desk-surface);border:1px solid var(--desk-line);border-radius:7px}
[data-testid="stExpander"] summary p {color:var(--desk-ink)!important;font-size:1rem!important}
[data-testid="stMetric"] {padding:12px 14px;background:var(--desk-soft);border:1px solid var(--desk-line);border-radius:6px}
[data-testid="stMetricValue"] {font-size:1.5rem!important;color:var(--desk-ink)!important}
.stButton button {min-height:2.8rem;background:var(--desk-surface);color:var(--desk-ink);border:1px solid #d4c9c2;border-radius:7px}
.stButton button:hover {background:var(--desk-selected);border-color:var(--desk-red);color:#982030}
.stButton button:focus-visible {outline:3px solid var(--desk-red);outline-offset:3px}
.stButton button[kind="primary"] {background:#bb2233!important;border-color:#bb2233!important;color:#ffffff!important}
.stButton button[kind="primary"] * {color:#ffffff!important;-webkit-text-fill-color:#ffffff!important}
.stButton button[kind="primary"]:hover {background:#982030!important}
.stButton p {font-weight:600;font-size:1rem!important}
[data-testid="stTabs"] [role="tablist"] {gap:.8rem;border-bottom:1px solid var(--desk-line)}
[data-testid="stTabs"] [role="tab"] p {font-size:.94rem!important}
[data-testid="stTabs"] [aria-selected="true"] {color:#982030!important}
[data-testid="stFileUploader"] {background:var(--desk-surface);border:1px dashed #cbbbaf;border-radius:8px;padding:.65rem}
@media(max-width:700px) {
h1 {font-size:1.55rem!important}
.stMainBlockContainer {padding-inline:.85rem}
.vaidh-masthead {padding:1.1rem;gap:1rem}
.vaidh-brand {font-size:1.65rem}
.vaidh-stamp {display:none}
.st-key-matter_controls,.st-key-case_accounts,.st-key-meeting_notes {padding:.9rem}
.st-key-workspace_nav label[data-baseweb="radio"] {padding:.5rem .65rem;flex:1 1 40%}
.st-key-comparison [data-testid="stHorizontalBlock"] {display:grid;grid-template-columns:1fr 1fr;gap:.45rem}
.st-key-comparison [data-testid="stColumn"] {min-width:0!important;width:100%!important}
.st-key-comparison [data-testid="stColumn"]:last-child {grid-area:1/2;text-align:right}
.st-key-comparison [data-testid="stColumn"]:nth-child(2)::before {content:"First account"}
.st-key-comparison [data-testid="stColumn"]:nth-child(3)::before {content:"Reply"}
.st-key-comparison [data-testid="stColumn"]::before {font-size:.92rem;color:var(--desk-muted)}
}
</style>""",
    unsafe_allow_html=True,
)
state = st.session_state


def switch():
    for k in list(state):
        if k not in ("client", "screen"):
            del state[k]


st.markdown(
    '<div class="vaidh-masthead"><div><div class="vaidh-brand">VAIDH<span>.</span></div>'
    '<p>Document review &amp; legal research.</p></div>'
    '<div class="vaidh-stamp">DOCUMENTS / LAW / ACTIONS<br>SOURCE-LINKED CASEWORK</div></div>',
    unsafe_allow_html=True,
)
with st.container(key="matter_controls"):
    matter, note, reset = st.columns([2, 3, 1], vertical_alignment="center")
    client = matter.segmented_control(
        "Client folder",
        ["a", "b"],
        format_func=lambda x: "Client " + x.upper(),
        default="a",
        required=True,
        key="client",
        on_change=switch,
        width="stretch",
    )
    note.caption(
        "Fictional case files · Private evidence stays in its client folder. "
        "Switching clients clears uploads and previous results."
    )
    if reset.button("Reset workspace", width="stretch"):
        switch()
        st.rerun()
with st.container(key="workspace_nav"):
    screen = st.radio(
        "Workspace", ["Review", "Sources", "Research", "Benchmarks"],
        format_func=lambda x: {"Review": "01  Review", "Sources": "02  Sources",
                               "Research": "03  Research", "Benchmarks": "04  Benchmarks"}[x],
        horizontal=True, key="screen", label_visibility="collapsed", width="stretch",
    )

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
    tabs = st.tabs(["Actions", "Decisions", "Facts", "Risks", "Changes"])
    for tab, (title, items) in zip(tabs, groups.items()):
        with tab:
            st.caption(f"{title} · {len(items)} source-linked entries")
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
    st.markdown(f'<div class="vaidh-kicker">CLIENT {client.upper()} / CASE REVIEW</div>', unsafe_allow_html=True)
    st.title("Payment accounts & meeting notes")
    st.caption("Compare the selected accounts, inspect a citation and keep the next steps beside the evidence.")
    documents, meeting = st.columns([7, 5], gap="large")
    with documents, st.container(key="case_accounts"):
        accounts()
    with meeting, st.container(key="meeting_notes"):
        if client == "a":
            minutes()
        else:
            st.subheader("Read the comparison")
            st.write("**Match** · Both selected documents state the same value.")
            st.write("**Disagree** · The two accounts state different values.")
            st.write("**Incomplete** · At least one account leaves this detail unstated.")
            st.divider()
            st.caption("No meeting is attached to this client in the app. Only Client B’s documents are available here.")


def accounts():
    st.subheader("Payment comparison")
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
    fields = ("Status", "Amount", "Payment date")
    complete = [f for f in fields if all(d.get(f, ("", ""))[1] for d in data)]
    conflicts = sum(data[0][f][0] != data[1][f][0] for f in complete)
    conflict_card, gap_card = st.columns(2)
    conflict_card.metric("Conflicting fields", conflicts)
    gap_card.metric("Incomplete fields", len(fields) - len(complete))
    version = "Original copy" if second == "response_v1.pdf" else "Corrected copy" if second == "response_v2.pdf" else "Selected account"
    st.caption(f"Current reply: {second} · {version}. Counts describe the documents, not verified payments.")
    with st.container(border=True, key="comparison"):
        for field in fields:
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
        st.button(
            "Research this petition", type="primary", width="stretch",
            on_click=lambda: state.update(screen="Research", research_start="Petition · Q10"),
        )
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
        with st.expander("Citation explorer · one statement, two reply versions"):
            versions = {n: payment(read(private[n])[0]) for n in ("response_v1.pdf", "response_v2.pdf")}
            dates = list(dict.fromkeys(v["Payment date"][0] for v in versions.values()))
            chosen_date = st.radio("Date in the statement", dates, horizontal=True, key="citation_date")
            claim = f"The reply says that {old['Amount'][0]} was paid on {chosen_date}."
            st.write(claim)
            st.caption("This checks attribution, amount and date in a payment sentence. It does not verify a bank transfer.")
            for name, facts in versions.items():
                quote = facts.get("Amount", ("", ""))[1]
                decision, reason = decide(claim, "matter-a-response", quote, client)
                st.markdown(f"**{name} · {decision.capitalize()}**")
                st.caption(reason)
                st.text(quote)
                if st.button("Inspect " + name, key="citation_" + name):
                    source(name, 1, quote)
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


def remove_upload(name):
    uploads.pop(name, None)
    for key in ("account", "current", "source_name"):
        if state.get(key) == name:
            del state[key]
    state["aliases"] = {alias: target for alias, target in state.get("aliases", {}).items() if target != name}
    state["upload_revision"] = state.get("upload_revision", 0) + 1


def intake():
    st.markdown('<div class="vaidh-kicker">DOCUMENTS / ORIGINALS & EXTRACTION</div>', unsafe_allow_html=True)
    st.title("Source register")
    st.caption("Read the page and its extracted text together. Select a detail to inspect its original source.")
    incoming, options = st.columns([3, 1], gap="large")
    upload = incoming.file_uploader(
        "Add a PDF to this client · first page only for new files", type="pdf",
        key=f"source_upload_{client}_{state.get('upload_revision', 0)}",
    )
    incoming.caption("The supplied PDFs are already listed below. Add another PDF to test this client’s first-page extraction. Reset clears all session uploads.")
    lang = options.radio("Reading language", ["eng", "hin"], horizontal=True)
    demo = options.button("Try an unreadable file")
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
    name = st.selectbox("Open source", list(private) + list(public), key="source_name")
    if name in uploads:
        st.button("Remove uploaded source", on_click=remove_upload, args=(name,))
    n = public.get(name, 1)
    data = raw(name)
    if name in pages:
        t, method = pages[name]["text"], pages[name]["method"]
    elif name in uploads:
        t, method = uploads[name][1:]
    else:
        t, method = read(data)
    st.caption(
        f"{'Shared law' if name in pages else 'Client '+client.upper()} · {method} extraction · original page {n}"
    )
    with st.expander("Document identity · SHA-256"):
        st.code(hashlib.sha256(data).hexdigest(), language=None)
    a, b = st.columns(2)
    with a:
        st.subheader("Original page")
        showpage(data, n)
    with b:
        st.subheader("Readable text & details")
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
    st.markdown('<div class="vaidh-kicker">PUBLIC LAW / FIND & VERIFY</div>', unsafe_allow_html=True)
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
        key="research_start",
    )
    r = presets.get(pick, {}).copy()
    if pick.startswith("Petition") and st.button("Inspect petition"):
        source("petition.pdf")
    if pick == "Typed question" and not state.get("q" + pick):
        st.caption("Start with an issue, or write your own question below.")
        for col, (label, example) in zip(st.columns(3), [
            ("No-dues certificate", "Can a disputed no-dues certificate prevent a claim for unpaid money?"),
            ("Penalty clause", "What compensation is allowed when a contract contains a penalty clause?"),
            ("Arbitration deadline", "When can a payment dispute be too late for arbitration?"),
        ]):
            col.button(label, width="stretch", on_click=lambda text=example: state.update({"qTyped question": text}))
    r["question"] = st.text_input(
        "Question", r.get("question", ""), key="q" + pick,
        placeholder="Ask about an issue, not just a case name. Press Enter to search.",
    )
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
    st.markdown('<div class="vaidh-kicker">MEASUREMENTS / MODEL & SYSTEM</div>', unsafe_allow_html=True)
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
