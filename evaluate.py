from search import Library
from engine import rows, save, embed
from evidence import files, question, read, checks
import psutil, time, platform, statistics
from threadpoolctl import threadpool_limits

threadpool_limits(1)


def metrics(lib, ids, refs):
    hits = set()
    rr = 0
    for rank, i in enumerate(ids[:5], 1):
        key, a, b, _ = lib.chunks[i]
        for j, r in enumerate(refs):
            start, end = r["offset_start"], r["offset_end"]
            if (
                key == r["document_id"]
                and lib.docs[key]["text_sha256"] == r["text_sha256"]
                and min(b, end) - max(a, start) >= 0.5 * (end - start)
            ):
                hits.add(j)
                rr = rr or 1 / rank
    return len(hits) / len(refs), rr


if __name__ == "__main__":
    lib = Library()
    save("graph", lib.edges)
    save("claims_a", checks("a", lib.docs))
    queries = rows("evaluation/retrieval_queries")
    queries[-1]["question"] = question(read(files("a")["petition.pdf"])[0])
    refs = {
        r["query_id"]: r["relevant_passages"] for r in rows("evaluation/retrieval_reference_passages")
    }
    scores = []
    orders = []
    for r in queries:
        key = r["query_id"]
        for method in ["Sparse", "Dense", "Hybrid", "lexical", "semantic"] + (
            ["Graph"] if key in ["Q01", "Q02", "Q09"] else []
        ):
            ids, values, path = lib.search(
                r, "Hybrid" if method == "Graph" else method, method == "Graph"
            )
            if method == "Hybrid":
                pool = ids
            if method in ["semantic", "lexical"]:
                assert set(ids) == set(pool)
            recall, rr = metrics(lib, ids, refs[key])
            scores.append(dict(case=key, method=method, Recall5=recall, RR5=rr))
            orders.append(
                dict(
                    query=r,
                    method=method,
                    path=path,
                    results=[
                        dict(
                            chunk=i,
                            score=values[i],
                            document=lib.chunks[i][0],
                            start=lib.chunks[i][1],
                            end=lib.chunks[i][2],
                        )
                        for i in ids
                    ],
                )
            )
    save("orders", orders)
    save("scores", scores)
    means = []
    for method in ["Sparse", "Dense", "Hybrid", "lexical", "semantic", "Graph", "Graph off"]:
        group = [
            s
            for s in scores
            if s["method"] == method
            or (method == "Graph off" and s["case"] in ["Q01", "Q02", "Q09"] and s["method"] == "Hybrid")
        ]
        means.append(
            dict(
                method=method,
                N=len(group),
                Recall5=statistics.mean(s["Recall5"] for s in group),
                MRR5=statistics.mean(s["RR5"] for s in group),
            )
        )
    save("means", means)
    print(means)
    bench = []
    for cached in [False, True]:
        vectors = {r["question"]: embed([r["question"]])[0] for r in queries} if cached else {}
        times = []
        ram = []
        quality = []
        for r in queries * 3:
            start = time.perf_counter()
            ids, _, _ = lib.search(r, vector=vectors.get(r["question"]))
            times.append((time.perf_counter() - start) * 1000)
            ram.append(psutil.Process().memory_info().rss / 2**20)
            quality.append(metrics(lib, ids, refs[r["query_id"]])[0])
        bench.append(
            dict(
                vector_cache=cached,
                requests=len(times),
                mean_ms=statistics.mean(times),
                median_ms=statistics.median(times),
                max_sample_RSS_MiB=max(ram),
                Recall5=statistics.mean(quality),
                CPU=platform.processor(),
            )
        )
    save("benchmark", bench)
    print(bench)
