import re
from pathlib import Path
from engine import rows, save
import pymupdf as pdf
import hashlib, unicodedata

public = {
    "statute-contract_source_en.pdf": 31,
    "statute_contract_source_hi.pdf": 2,
    "controlled_ocr_en_scan.pdf": 1,
    "controlled_ocr_hi_scan.pdf": 1,
}


def read(raw, n=1, lang="eng"):
    with pdf.open(stream=raw, filetype="pdf") as doc:
        page = doc[n - 1]
        native = page.get_text()
        if native.strip() and lang == "eng" and "�" not in native:
            return native, "Native"
        if lang == "hin":
            # MuPDF's generated OCR layer keeps each word in a separate text command.
            pix = page.get_pixmap(dpi=300)
            layer = pix.pdfocr_tobytes(language="hin+eng", tessdata=str(Path("assets").resolve()))
            with pdf.open(stream=layer, filetype="pdf") as ocr:
                lines = []
                for line in ocr[0].read_contents().split(b"/F0"):
                    words = re.findall(rb"<([0-9a-fA-F]+)>\s*Tj", line)
                    if words:
                        lines.append(
                            " ".join(bytes.fromhex(w.decode()).decode("utf-16-be") for w in words)
                        )
                t = "\n".join(lines) or ocr[0].get_text()
        else:
            tp = page.get_textpage_ocr(
                language=lang, dpi=300, full=True, tessdata=str(Path("assets").resolve())
            )
            t = page.get_text(textpage=tp)
        if not t.strip():
            raise ValueError("No readable text")
        return t, "OCR"


def files(client):
    return {p.name: p.read_bytes() for p in Path("data/matters/matter-" + client).glob("*.pdf")}


def question(t):
    s = unicodedata.normalize("NFKC", " ".join(t.split()))
    m = re.search(r"research on whether ([^.]+)", s, re.I)
    return "Does " + m[1].replace("prevents", "prevent") + "?" if m else ""


def distance(a, b):
    last = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        row = [i]
        for j, y in enumerate(b, 1):
            row.append(min(last[j] + 1, row[-1] + 1, last[j - 1] + (x != y)))
        last = row
    return last[-1]


if __name__ == "__main__":
    pages = {}
    for name, n in public.items():
        raw = Path("data/raw_pdfs", name).read_bytes()
        t, method = read(raw, n, "hin" if "_hi" in name else "eng")
        print(name, method, t[:100])
        pages[name] = dict(text=t, method=method, sha=hashlib.sha256(raw).hexdigest())
    save("pages", pages)
    scores = []
    for r in rows("references/ocr_ground_truth"):
        norm = lambda s: " ".join(unicodedata.normalize("NFC", s).split())
        ref = norm(r["reference_text"])
        err = distance(ref, norm(pages[Path(r["path"]).name]["text"]))
        scores.append(dict(language=r["language"], edits=err, characters=len(ref), CER=err / len(ref)))
    save("ocr", scores)

money = r"INR\s*[\d,]+(?:\.\d+)?"
date = r"\d{1,2}\s+[A-Z][a-z]+\s+\d{4}"


def entities(t):
    for label, pattern in [
        ("Amount", money + r"|[\d,]+\s*रुपये"),
        ("Date", date),
        ("Law", r"(?i)section\s+\d+\w*|(?m:^\d+\.\s+[A-Z][^.]+)"),
        ("Name", r"\b[A-Z][a-z]+ (?:Components|Assemblies|Trading|Devices|Industries|Limited|Ltd)\b"),
    ]:
        for m in re.finditer(pattern, t):
            yield label, m


def payment(t):
    result = {}
    for match in re.finditer(r"[^.!?]+[.!?]?", t):
        sentence = match[0].strip()
        flat = " ".join(sentence.split())
        if re.search(r"not (?:paid|received)|does not|denies", flat, re.I):
            continue
        if re.search(r"(?:payment|paid).*in full|fully paid", flat, re.I):
            result["Status"] = ("Fully paid", sentence)
        if re.search(r"received only|partially paid|remains unpaid", flat, re.I):
            result.setdefault("Status", ("Partially paid", sentence))
        m = re.search(
            rf"(?:received (?:only )?({money})|({money}) (?:was |has been )?(?:paid|received))",
            flat,
            re.I,
        )
        if m:
            result["Amount"] = (m[1] or m[2], sentence)
            when = re.search(rf"\bon ({date})", flat[m.end() :])
            if when:
                result["Payment date"] = (when[1], sentence)
            else:
                result.pop("Payment date", None)
    return result


def decide(claim, key, evidence, client):
    if key.startswith("matter-") and not key.startswith("matter-" + client + "-"):
        return "unsupported", "Outside client scope"
    if key.startswith("sc-"):
        return "unsupported", "A public judgment cannot verify a private transfer."
    if "court" in claim.lower():
        return "unsupported", "Party assertion cannot establish a court finding."
    t = " ".join(evidence.split())
    if re.search("does not state|disputes|denies", t, re.I):
        return "unsupported", "The passage denies or omits the claimed detail."
    facts = payment(t)
    amount = re.search(money, claim)
    when = re.search(date, claim)
    for field, m in [("Amount", amount), ("Payment date", when)]:
        if m and facts.get(field, [""])[0] != m[0]:
            return "unsupported", field + " absent or different"
    if amount and (
        ("reply says" in claim and key.endswith("response") and "paid" in t)
        or ("petitioner asserts" in claim and key.endswith("petition") and "received" in t)
    ):
        return "supported", "Matching party assertion only"
    return "needs review", "Outside payment rules"


def checks(client, docs):
    if client != "a":
        return []
    out = []
    for r in rows("references/claim_checks"):
        if r["matter_id"] != "matter-" + client:
            continue
        e = r["cited_evidence"]
        key = e["document_id"]
        blocked = key.startswith("matter-b")
        name = "Restricted"
        t = ""
        if not blocked:
            if key.startswith("sc-"):
                name = key
                source = docs[key]["text"]
            else:
                name = (
                    "petition.pdf"
                    if key.endswith("petition")
                    else "response_" + e["version_id"] + ".pdf"
                )
                source = read(files(client)[name])[0]
            t = source[e["offset_start"] : e["offset_end"]]
            assert t == e["exact_text"]
        pred, why = decide(r["claim"], key, t, client)
        expected = (
            "supported" if r["reference_status"] == "supported_as_party_assertion" else "unsupported"
        )
        out.append(
            dict(
                case=r["claim_id"],
                claim="Restricted cross-client test" if blocked else r["claim"],
                decision=pred,
                reason=why,
                expected=expected,
                source=name,
                offset=e["offset_start"],
                text=t,
            )
        )
    return out
