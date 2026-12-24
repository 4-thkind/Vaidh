import json, re
from pathlib import Path
from functools import cache
import numpy as np
import onnxruntime as ort


def rows(path):
    return [json.loads(l) for l in Path("data/" + path + ".jsonl").read_text("utf8").splitlines()]


def save(name, data):
    Path(name + ".json").write_text(json.dumps(data, ensure_ascii=False, indent=1), "utf8")


@cache
def encoder():
    options = ort.SessionOptions()
    options.intra_op_num_threads = 4
    return ort.InferenceSession("assets/model_quantized.onnx", options)


vocab = json.loads(Path("assets/tokenizer.json").read_text("utf8"))["model"]["vocab"]


@cache
def pieces(word):
    result = []
    while word:
        for j in range(len(word), 0, -1):
            piece = ("##" if result else "") + word[:j]
            if piece in vocab:
                result.append(vocab[piece])
                word = word[j:]
                break
        else:
            return [100]
    return result


def tokens(t):
    return (
        [101] + [x for w in re.findall(r"[^\W_]+|[^\w\s]|_", t.lower()) for x in pieces(w)][:318] + [102]
    )


def embed(texts):
    out = []
    for i in range(0, len(texts), 16):
        if len(texts) > 1000 and i % 800 == 0:
            print(f"Encoding passages {i+1:,}–{min(i+800,len(texts)):,} of {len(texts):,}", flush=True)
        batch = list(map(tokens, texts[i : i + 16]))
        n = max(map(len, batch))
        ids = np.array([x + [0] * (n - len(x)) for x in batch], dtype=np.int64)
        mask = (ids != 0).astype(np.int64)
        h = encoder().run(None, dict(input_ids=ids, attention_mask=mask, token_type_ids=ids * 0))[0]
        v = (h * mask[:, :, None].astype("f")).sum(1)
        out.append(v / np.linalg.norm(v, axis=1, keepdims=True))
    return np.vstack(out)


def corpus():
    docs = {d["document_id"]: d for d in rows("clean_corpus/documents")}
    chunks = []
    for key, d in docs.items():
        words = list(re.finditer(r"\S+", d["text"]))
        for i in range(0, len(words), 120):
            a, b = words[i].start(), words[min(i + 199, len(words) - 1)].end()
            chunks.append((key, a, b, d["text"][a:b]))
            if b == words[-1].end():
                break
    assert len(docs) == 244 and sum(len(d["text"].split()) for d in docs.values()) == 1000000
    return docs, chunks


if __name__ == "__main__":
    docs, chunks = corpus()
    np.save("dense.build", embed([c[-1] for c in chunks]))
    Path("dense.build.npy").replace("dense.npy")
