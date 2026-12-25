# Vaidh

**Follow the claim. Open the evidence. Keep the original.**

A lawyer opens two documents about the same invoice. One says INR 80,000 was received. The other says INR 480,000 was paid. A corrected reply changes the payment date, a certificate is disputed, and a meeting records what the team still needs to check. Vaidh brings the documents, legal research and planned work into one local workspace, with a source behind each displayed finding.

Built for the **Applied AI Developer Assignment, Exploration Lab, IIT Kanpur**. The application runs on CPU with **Streamlit, MiniLM, ONNX Runtime, NumPy and PyMuPDF**. The public library contains **244 records and exactly 1,000,000 words**. Two components are trained locally, a passage relevance scorer and a contextual meeting-role classifier.

**Live app:** [vaidh-utkarsh.streamlit.app](https://vaidh-utkarsh.streamlit.app/)

## 1. The problem

Both fictional clients use invoice INV-2026-017. Within Client A, two copies of the reply give different dates. An invoice date appears in the petition, but its receipt date is missing. A public judgment discusses payment law without establishing anything about this private transfer.

Those distinctions determine what the system should show. A result needs its client, source and document copy. A missing date must remain missing. A party's assertion needs its attribution. A correction must preserve the original for anyone checking an older citation.

Vaidh organises the work around four questions. What does each document say? Which source addresses the legal issue? What does this exact citation support? Which tasks did the meeting actually commit to?

## 2. Who it helps

**The lawyer reviewing the matter** compares the parties' accounts and opens the original sentence behind an amount or date. The disputed certificate can become a research question without losing its connection to the petition.

**The researcher preparing a note** compares word search, meaning search and Hybrid, then inspects how a trained scorer reorders the same evidence. A graph path gives the exact source mention behind an additional lead.

**The person organising the file** reviews OCR, recognises duplicate bytes, retains corrected copies and checks meeting actions with explicit owners and deadlines. Unknown fields remain visible.

## 3. The case in one walkthrough

**Open the matter and establish whose account is being read.** Client A's petition represents Aster Components, while the reply records Horizon Assemblies' position. The two documents concern invoice INV-2026-017, but they describe different payment outcomes. Review begins with the petition and response_v1.pdf so the initial disagreement is visible before a correction is selected.

**Compare the payment statements.** The petition says **INR 80,000 was received** and that the account remains partly unpaid. The original reply asserts **INR 480,000 paid in full on 28 March 2026**. Vaidh extracts these values from the actual selected PDFs, then flags the disagreement in status and amount. It does not choose a winner or turn either party's assertion into a verified payment.

**Investigate the missing information.** The petition mentions other dates, including an invoice date and a due date, but does not state when the INR 80,000 receipt occurred. Its payment-date entry therefore stays **Missing**. Clicking the two amount entries opens each document's exact sentence and page. The lawyer can check the amount, wording and attribution before using the comparison in a note.

**Bring in the correction without losing the history.** Selecting response_v2.pdf changes the reply's stated payment date to **30 March 2026**. The petition is read independently, so its missing date remains missing. Trace original citation still opens response_v1.pdf and its 28 March sentence, with a newer-copy warning. This makes the correction inspectable instead of silently replacing the evidence used earlier.

**Check the effect of changing only the evidence.** Keep the statement “The reply says that INR 480,000 was paid on 28 March 2026.” C03 cites v1 and is supported as a party assertion. C04 cites v2 and is unsupported because the cited date has changed. The claim stays fixed throughout. This isolates whether the checker reads the evidence's content rather than merely accepting a valid-looking citation.

**Research the issue that the file raises.** The petition disputes a no-dues certificate and asks whether it prevents further payment claims or arbitration. The Research screen extracts that request into a question and searches the same public library used for typed questions. A reviewer can compare Sparse, Dense and Hybrid, enable the selected scorer, and open the source behind each answer excerpt. The task is to inspect both helpful material and qualifications, including the possibility that a voluntary final settlement limits a further claim.

**Connect the research to the next work on the matter.** The meeting asks for bank material, a readable certificate and a research note. M05 assigns Meera the bank-material action with a 10 April deadline; M07 assigns Arjun's note for 11 April. M09 leaves the certificate request unassigned, and M12 gives no deadline for updating the table. M10's proposed demand letter is read alongside M11's decision to hold the draft. Draft minutes keep the supporting transcript turns available for checking these distinctions.

**Switch matters and repeat the invoice lookup.** Client B also uses INV-2026-017, but its documents state **INR 160,000 paid on 7 April 2026**. Switching clears A's private session outputs and hides A's meeting. Reusing the invoice number must not retrieve A's INR 80,000 account, original reply date or internal reference. This final step tests whether the same interface continues to use the correct client's evidence.

## 4. What Vaidh does

The interface has four workspaces. **Sources** puts the visible page beside extracted text and clickable entities. **Review** compares selected accounts, checks citations and shows A's meeting. **Research** searches the public library from a typed question or the petition. **Benchmarks** exposes the saved results and training evidence.

A Client A/B segmented control selects the private matter, while centred navigation keeps the four workspaces within reach. Review places payment comparison beside tabbed meeting notes, counts conflicting and incomplete fields, and offers a citation explorer for comparing one statement against both reply versions. The petition shortcut opens the document-derived research question directly. Warm neutral reading surfaces, red selection states and a restrained orange accent keep the emphasis on evidence.


```mermaid
flowchart TB
    C[Choose client folder] --> UI[Streamlit workspace]
    UI --> S[Sources]
    UI --> R[Review]
    UI --> Q[Research]
    UI --> B[Benchmarks]
    S --> H[Hash bytes and check aliases]
    H --> T[Native extraction or OCR]
    T --> E[Entities with source references]
    R --> P[Payment facts from selected copies]
    P --> V[Compare status, amount and date]
    R --> M[Contextual meeting roles and minutes]
    Q --> I[Shared public corpus]
    I --> K[Sparse and Dense retrieval]
    K --> F[Hybrid reciprocal rank fusion]
    F --> RR[Optional trained reranker]
    F --> G[Optional graph traversal]
    RR --> A[Extractive answer and ranked passages]
    G --> A
    A --> O[Open original text or mapped PDF page]
    E --> O
    V --> O
    M --> MT[Open supporting transcript turn]
```

The four screens are deliberately small. Sources explains where text came from. Review organises the dispute and planned work. Research searches the public corpus. Benchmarks shows how the components were measured.

## 5. A correction through time

```mermaid
sequenceDiagram
    actor Lawyer
    participant UI as Review
    participant Parser as Payment extraction
    participant Source as Original files
    Lawyer->>UI: Select petition and response v1
    UI->>Source: Read active client's files
    Source-->>Parser: Selected text
    Parser-->>UI: Values and supporting sentences
    Lawyer->>UI: Select response v2
    UI->>Source: Read corrected reply
    Source-->>Parser: New text
    Parser-->>UI: Revised date and unchanged petition gap
    Lawyer->>UI: Open old citation
    UI->>Source: Open v1 page and sentence
    Source-->>Lawyer: Original date and newer-copy warning
```

Current selection and historical evidence have different jobs. The current response supplies today's comparison. The original remains the source for the earlier claim. Changing the selection does not make the two copies independent confirmations of payment.

That separation shaped the implementation. We retain the original files and read the chosen copy when building the comparison. An older source action explicitly names v1. The session stores the working selection, while a source reference keeps identifying the evidence it originally used. The supplied versions are handled explicitly; automatically discovering the relationship between arbitrary uploaded revisions remains outside the current implementation.

File identity has a separate role. A renamed upload of the same Hindi PDF has identical SHA-256 bytes and becomes an alias. A corrected reply has changed content and remains its own copy. Client ownership comes from the active matter folder. A filename or invoice number alone is insufficient to decide either identity or permission.

## 6. What is trained

```mermaid
flowchart LR
    D[Checked question-passage pairs] --> X[Term coverage and word-pair features]
    X --> L[Pairwise logistic training]
    L --> W[Lexical weights]
    X --> CS[Add MiniLM cosine]
    CS --> LS[Same training objective]
    LS --> WS[Semantic weights]
    TR[Training meeting spans] --> EM[Frozen MiniLM vectors]
    EM --> CT[Target plus neighboring spans]
    CT --> AD[Trainable residual adapter and head]
    AD --> CP[Best dev checkpoint]
```

MiniLM supplies 384-dimensional representations. The passage scorer learns a short weight vector. The meeting classifier learns added weights and a twelve-label head. There is one meeting architecture, with continued optimisation selected on the supplied dev split.

## The approach we took

We started with the supplied evidence and the failure cases the application had to survive. A wrong amount, lost negation, borrowed date or cross-client result would make an attractive answer unreliable. We therefore built source inspection and document comparison around exact text before adding model-based ranking and meeting interpretation.

The next decision was to keep the work local and explainable. The assignment permits CPU training, pretrained encoders and lightweight models. Reusing MiniLM lets one compact asset supply semantic features for two workflows. A small pairwise scorer makes the ranking ablation easy to inspect, and the meeting adapter learns the custom roles without updating the full encoder. This was a practical choice for the available data and machine, not the result of a benchmark against every alternative model.

We then treated each improvement as a question to measure. Does adding cosine help reorder the same candidates? Do supported graph relationships retrieve useful evidence? Does continuing the meeting adapter with balanced gradients improve dev macro-F1? Does reusing question vectors reduce request time? The results include gains, unchanged scores and regressions. Keeping those outcomes visible is part of explaining what the system actually learned.

### First make the documents inspectable

The four public processing pages are the English Contract Act's physical page 31, the Hindi Contract Act's page 2 and page 1 of each controlled scan. The five client PDFs are read within their own folders. Native extraction works for selectable English text. The scans require OCR, and the Hindi statute's selectable layer contains corrupted characters, so its rendered page is read with bilingual OCR.

An early Hindi output joined words that were visibly separated on the page. Adding English recognition recovered the Latin invoice code, but did not fix all spacing. Inspection of the internally generated OCR PDF showed that its text commands still retained recognised word boundaries. Decoding those commands restored spaces without reconstructing text from the supplied reference. Character error on the controlled Hindi sample fell from 47 edits to two; punctuation remains imperfect.

```mermaid
flowchart TD
    F[Read the selected PDF page] --> N[Inspect native text]
    N -->|Readable English text| KEEP[Keep native extraction]
    N -->|Scan or Hindi processing| OCR[Render page and run OCR]
    OCR --> WORDS[Recover recognised Hindi word boundaries]
    KEEP --> TEXT[Preserve extracted text]
    WORDS --> TEXT
    TEXT --> ENTITY[Find dates, amounts, names and provisions]
    ENTITY --> SOURCE[Open original page and supporting span]
    TEXT --> CHECK[Compare controlled output with reference]
```

Entity rules are deliberately narrow and inspectable. Payment parsing looks for a receipt or payment statement before associating an amount and a date. It skips sentences that deny or omit the payment detail, which prevents the petition's explicit missing-date sentence from supplying a false value. The parser returns the supporting sentence with each value so the UI can open it directly.

### Then separate finding evidence from writing an answer

The legal corpus is already supplied as clean text, so we preserve it and its IDs. Fixed overlapping windows make every indexed passage a direct character slice. The index can therefore return a source even when its passage boundaries differ from the reference annotations. Statute page maps connect those slices back to the original PDFs.

Sparse scoring rewards exact words and provisions. Dense similarity adds a route for related wording. Hybrid combines their rank positions so that both can contribute without assuming their numerical scores share a scale. Court, date and document-type restrictions determine which records can be returned. Q09 permits its undated statute, while Q01's cutoff excludes a 2015 judgment despite its vocabulary.

```mermaid
flowchart LR
    Q[Question and restrictions] --> S[Sparse term matches]
    Q --> D[Dense MiniLM similarity]
    S --> H[Hybrid rank fusion]
    D --> H
    H --> P[Same top 20 candidates]
    P --> L[Lexical feature scorer]
    P --> M[Same scorer plus cosine]
    L --> E[Compare first five source intervals]
    M --> E
    H --> A[Select source sentences]
    A --> V[Answer excerpts with inspectable citations]
```

The answer feature selects sentences from the retrieved sources. A qualification cue reserves space for material that may limit a claim. This makes the evidence easy to inspect, but it is not a legal stance classifier. A source can quote an allegation, minority view or rejected argument. The original context is still necessary before relying on the excerpt.

### Teach relevance with a controlled contrast

We wrote questions from five train case families and paired each with four checked passages, including relevant and irrelevant material. Same-case contrasts make the task more demanding than choosing between unrelated documents, because vocabulary can match while the issue differs. A hard negative should fail to answer the question; evidence against the client's preferred position can still be relevant.

Before fitting selection weights, two complete families were held out. The trained weights are evaluated by how early the relevant passage appears for each held-out question. Both configurations reach MRR 1.0 on that four-candidate task, so the declared tie policy selects the cosine configuration. Both are then refit on all candidate-created pairs and frozen for the public comparison.

The held-out retrieval check is harder. Searching all 8,291 passages gives Hybrid MRR 0.375 on the eight reserved questions, rather than the small-pool result of 1.0. These numbers measure different tasks. A source-context review corrected rows 3 and 31 to relevant because they support their questions. Training and validation now allow multiple positives; both scorers were refit and frozen before rerunning public evaluation. Perfect small-pool validation still does not establish full-library accuracy.

### Test graph retrieval as an experiment

We chose ten public records and extracted exact Act-section mentions. This creates a small graph whose links can be checked in source text. A relationship says that a provision is mentioned; it does not say the two judgments agree or that the law has remained unchanged. Ambiguous Arbitration Act editions stay source-local.

The graph reuses the normal Research answer feature. With links enabled, a supported target can be promoted and cited beside ordinary results. The same three questions and restrictions are used with links disabled. Q01 adds a related judgment but pushes the known relevant hit down one place, Q02 has no eligible path, and Q09 is already first. The slight MRR regression is a useful result because it shows why source relationships need relevance checks as well as valid edges.

### Use context to interpret the meeting

Meeting spans are short enough that a sentence's role may depend on its neighbours. The input concatenates target, previous and next MiniLM vectors. The model sees speaker-prefixed text and surrounding language; supplied labels, split names and annotation-origin fields do not enter those features. Initial and adapted predictions use the same spans, context and twelve-label order.

The first training phase fits the residual adapter and head. Its dev history suggests very low training loss with remaining role errors. Continuing from the best dev checkpoint at a lower rate introduces 25% input dropout and inverse square-root class weighting. The resulting dev peak is epoch 39. Evaluation macro-F1 improves from the earlier 0.665 to 0.686, with uneven gains across roles.

```mermaid
flowchart TD
    T[Full transcript and supplied boundaries] --> I[Target span with speaker]
    T --> C[Previous and next span context]
    I --> E[Frozen MiniLM representations]
    C --> E
    E --> R[Residual adapter and twelve-label head]
    R --> P[One predicted role per span]
    P --> W[Explicit commitment and date wording checks]
    W --> M[Draft actions, decisions, evidence and uncertainty]
    M --> O[Open original transcript turn]
```

Minutes need more than a role label. The classifier marks A's invoice-total span S005 as ACTION_ITEM, but the wording check prevents that number from becoming work to perform. Conversely, a missed role can omit valid work. M09's missing assignee and deadline remain unstated, and M12's table update receives no invented deadline. Explicit decisions such as holding the letter draft remain visible, and a later-turn resolver removes explicitly cancelled or superseded work from pending actions. Revised explicit deadlines are recorded with their source. Ambiguous task matches are flagged for review rather than closed.

### Measure the costs as well as the scores

The resource experiment repeats the same ten Hybrid questions three times under each condition. Cached query vectors are prepared before timing. The search still scores and orders passages on each request, so the comparison measures warm request latency rather than the full cost of first preparing the cache.

The latest saved run is faster with reuse, consistent with avoiding repeated encoding; the fixed-order timing experiment is still a limited measurement. Process RSS is sampled after requests rather than tracked continuously. The condition order is fixed, so laptop load is a confounder. Larger corpora would increase posting traversal, dense scoring and sorting; GPU arithmetic alone would not remove all of those costs.

## 7. How the implementation fits together

Retrieval begins with exact source slices, up to **200 words** with a **120-word stride**, producing **8,291 passages**. Sparse postings score shared terms; Dense compares normalised **384-dimensional MiniLM vectors**. Hybrid adds reciprocal ranks with offset **25**. Both trained scorers receive the same top **20** Hybrid candidates. The answer selects source sentences and exposes a possible qualification, with an expandable passage behind each excerpt.

The relevance model learns query coverage, passage coverage and adjacent-word-pair overlap. The semantic ablation adds **one cosine feature**. There are **80 pairs, 20 questions and five train families**. Three families provide **48 rows** for selection fitting, while two whole families provide **32 held-out rows**. Both variants score **1.0 MRR** on the small four-passage validation task. The declared tie-break selects semantic, then both are refit on all pairs before public evaluation.

The meeting model reads a target span together with its two neighbours. Their vectors form a **1,152-dimensional input** to a **128-unit ReLU residual adapter** and twelve-label head. One architecture is trained on **3,893 spans from 80 meetings**, selected on **316 dev spans**, and evaluated on **337 public_eval spans**. Dev selects **epoch 39**, after lower-rate continuation with class balancing and **25% input dropout**.


### The numerical operations behind a result

The dense index has shape **8,291 × 384**. For a batch of passages, the encoder returns a representation for each token. We sum the vectors selected by the attention mask and divide by the resulting vector's L2 norm. Normalising a sum gives the same direction as normalising its mean. A normalised query is compared with every indexed passage using a matrix-vector product, so the dense score is cosine similarity. The simplified tokenizer supplies at most **320 tokens**, including the boundary tokens, and inference runs in batches of **16** with four ONNX intra-operation threads.

The sparse implementation is explicit about its approximation. For a term appearing `n` times in a passage of `L` retained terms, its contribution is computed as follows, where `N` is the number of passages and `df` is the number containing the term.

```text
idf(term)          = log((N + 1) / (df(term) + 0.5))
term_weight        = 2.2 * n / (n + 0.3 + 0.9 * L / 145)
sparse_score       = sum(idf(term) * term_weight for each distinct query term)
hybrid_score       = 1 / (25 + sparse_rank) + 1 / (25 + dense_rank)
```

The two ranks in that expression are zero-based positions among eligible passages. A rank is therefore comparable across retrieval methods even though a sparse term score and a cosine score use different scales. Ties in the underlying retrieval orders use stable sorting. Hybrid's first twenty passage IDs become the shared reranking pool.

The lexical model receives **three features**. Query coverage is the fraction of distinct query terms present in the passage. Passage coverage divides the same overlap count by the passage's distinct term count. Word-pair overlap measures how many adjacent pairs in the normalised query also occur in the passage. The semantic variant appends cosine, producing **four features**. Neither score is a calibrated probability.

```text
score(question, passage) = dot(weights, features)
delta                    = features(relevant) - features(irrelevant)
loss                     = mean(log(1 + exp(-dot(weights, delta))))
                           + 0.004 * squared_L2_norm(weights)
```

Every relevant passage is compared with every irrelevant passage for the same question; a question can have more than one relevant passage. Optimisation uses **400 steps**, learning rate **0.4**, and a regularisation gradient coefficient of **0.008**. Final learned semantic weights, in feature order, are approximately **[3.6095, 1.1869, 0.2529, 2.2242]**. They are saved alongside the lexical weights, validation orders and loss observations in `rankers.json`, so the ranking can be inspected without interpreting a transformer attention map.

The meeting classifier has a different task and objective. Its input and forward pass are defined directly in `meeting.context()` and `meeting.forward()`.

```text
x       = concat(target, 0.32 * previous, 0.32 * next)  # 1,152 values
hidden  = ReLU(x @ A + b)                            # 128 values
adapted = target + hidden @ C                       # 384 values
logits  = adapted @ D                               # 12 values
role    = argmax(logits)
```

Here `A` is **1,152 × 128**, `C` is **128 × 384**, and `D` is **384 × 12**. Cross-entropy trains the adapter and classification head with Adam. The initial output projection `C` is zero, so the baseline uses the frozen target representation with a randomly initialised head. Training subsequently learns the contextual residual. The continuation phase uses **0.0008** learning rate, **25% input dropout** and weights proportional to the inverse square root of training-class frequency. Dev macro-F1 selects the checkpoint; public evaluation does not update weights.

These details also clarify the limits. Reranking can reorder only retrieved candidates. The classifier's context covers neighbouring spans, so a much later revision needs downstream handling. A high similarity score does not establish support for a private payment claim. Those claims use the separate amount, date, attribution and client checks in `evidence.decide()`.

### How the training objective moves the weights

For a relevant passage and a distractor, let their feature difference be $\Delta_i=\phi(q_i,p_i^+)-\phi(q_i,p_i^-)$. A positive margin $w^\top\Delta_i$ means the scorer places the relevant passage above the distractor. The implementation minimises the following regularised pairwise objective over $M$ comparisons.

$$
\mathcal{L}_{rank}(w)=\frac{1}{M}\sum_{i=1}^{M}\log\left(1+e^{-w^\top\Delta_i}\right)+0.004\lVert w\rVert_2^2
$$

Its gradient gives the update implemented in `rank.train()`.

$$
w\leftarrow w+0.4\left[\frac{1}{M}\sum_{i=1}^{M}\frac{\Delta_i}{1+e^{w^\top\Delta_i}}-0.008w\right]
$$

A badly ordered pair has a small or negative margin and contributes a stronger correction. A confidently ordered pair contributes less. The regularisation term discourages growing the weights simply to make every training margin large. The selection-training portion has **38 comparisons** from twelve questions, and the final fit has **62 comparisons** from twenty questions.

For the meeting classifier, logits $z_{ic}$ become class probabilities through softmax. The initial training phase uses mean cross-entropy over a batch $B$.

$$
p_{ic}=\frac{\exp(z_{ic}-\max_j z_{ij})}{\sum_{k=1}^{12}\exp(z_{ik}-\max_j z_{ij})},\qquad
\mathcal{L}_{CE}=-\frac{1}{|B|}\sum_{i\in B}\log p_{i,y_i}
$$

Subtracting the largest logit improves numerical stability without changing the probabilities. During continuation, each example's gradient is multiplied by its class weight $\alpha_c=\sqrt{N_{train}/(12n_c)}$, where $n_c$ counts that role in training. This gives less frequent roles more influence. The loss recorded in `training.json` remains the unweighted cross-entropy, so it should not be described as the weighted training objective.

Input dropout during continuation follows $\widetilde{x}=x\odot m/0.75$, where each mask entry is independently retained with probability **0.75**. The division preserves the expected input value. Inference uses the complete input. Both the initial and selected models are evaluated with dropout disabled.

### How a returned passage becomes a measured hit

An indexed passage occupies source interval $[a,b)$ and a reference occupies $[u,v)$. Their coverage is measured relative to the reference length.

$$
\operatorname{coverage}=\frac{\max(0,\min(b,v)-\max(a,u))}{v-u}
$$

A match needs coverage of at least **0.5**, the same document ID and the same source text hash. This prevents a tiny shared boundary from counting as a full hit. Let $R_q$ be the reference passages for a question and $H_{q,5}$ the distinct references matched in its first five results.

$$
\operatorname{Recall@5}(q)=\frac{|H_{q,5}|}{|R_q|},\qquad
\operatorname{MRR@5}=\frac{1}{Q}\sum_{q=1}^{Q}
\begin{cases}1/r_q,&r_q\leq5\\0,&\text{no match in the first five}\end{cases}
$$

Here $r_q$ is the one-based rank of the first matching passage. We also average per-question recall over the same question set. For example, Q01's graph promotion moves its first reference hit from rank four to rank five, changing reciprocal rank from **0.25 to 0.20**. The other two graph cases are unchanged, so mean MRR drops by $0.05/3\approx0.0167$ while recall stays constant.

Meeting evaluation computes each role's precision and recall from pooled evaluation spans. With true positives $TP_c$, false positives $FP_c$ and false negatives $FN_c$, the per-class and macro scores are defined below.

$$
P_c=\frac{TP_c}{TP_c+FP_c},\quad
R_c=\frac{TP_c}{TP_c+FN_c},\quad
F1_c=\frac{2TP_c}{2TP_c+FP_c+FN_c},\quad
\operatorname{MacroF1}=\frac{1}{12}\sum_{c=1}^{12}F1_c
$$

Undefined values are set to zero. Each role contributes equally to macro-F1, even when its span count is small. This makes the weak DOCUMENT_STATUS score visible instead of allowing frequent roles to dominate the summary. OCR uses $CER=d_{edit}(prediction,reference)/|reference|$, after identical NFC and whitespace normalisation. The Hindi result is therefore $2/307\approx0.006515$, or **0.65%**. Citation accuracy is the fraction of the nine decisions matching their expected mapping, **9/9** in the saved run; it measures those supplied checks rather than general legal validity.

| File | Responsibility | Main output |
| --- | --- | --- |
| `engine.py` | Read exact corpus slices, tokenise and run MiniLM | `dense.npy` |
| `evidence.py` | Extract PDF text, identify entities, parse payments, check citations | `pages.json`, `ocr.json` |
| `rank.py` | Build labelled pairs, train and compare feature scorers | `pairs.json`, `rankers.json` |
| `meeting.py` | Build span context, train adapter/head, score roles | `meeting.npz`, `training.json`, `roles.json`, `predictions.json` |
| `search.py` | Build sparse postings, retrieve, fuse, rerank and follow edges | Ranked chunk IDs, scores and graph path |
| `evaluate.py` | Fixed reference matching, search comparison, claim export, timing | `orders.json`, `scores.json`, `means.json`, `claims_a.json`, `benchmark.json` |
| `app.py` | Client selection, source viewing and user workflows | Session-local uploads, selected copies and predictions |
| `verify.py` | Check source offsets, outputs and Streamlit scenarios | Pass/fail assertions |

## 8. Keep the clients separate

`files(client)` reads one matter folder. `switch()` clears private session state on a client change. A's meeting screen is guarded by its selected client. The public index contains only the supplied public corpus. The upload path checks known opposite-client file hashes against the original manifest. These mechanisms meet the synthetic folder-selection use case. They are not a production access-control system.

Evidence offsets always refer to a particular representation. Corpus offsets index untouched supplied text. Client citation checks use native PDF extraction offsets. OCR text has its own representation and is displayed with the rendered original. A source ID without the correct representation and version would be insufficient for a dependable citation.

## 9. Where the current implementation stops

The source viewer opens exact sentences and complete pages but does not draw bounding boxes. Uploaded PDF analysis covers the first page and lives in the current session. Supplied response versions have explicit handling; arbitrary revisions are not automatically grouped. Meeting context covers adjacent spans; downstream rules also match later explicit cancellations and deadline revisions to earlier actions, retaining uncertain matches for review. The answer selector can expose a qualification but cannot certify a legal holding or current law.


## 10. What the measured results say

The current selected semantic scorer improves Hybrid Recall@5 from **0.55 to 0.65** and MRR@5 from **0.4083 to 0.4283**. Each hit needs the same document and text hash and at least **50% reference-span coverage**; each reference counts once. Known references are incomplete, and the small average gain does not make every question better.

The graph is a separate experiment over **Q01, Q02 and Q09** using ten fixed public records. Promoting a supported section-74 relationship pushes Q01's known hit from fourth to fifth. Q02 finds no path, and Q09 stays unchanged. Three-case MRR falls from **0.4167 to 0.4000**, with recall unchanged at **0.6667**. Supported relationships can still introduce ranking noise.

Controlled OCR has **0 edits in 318 English characters** and **2 in 307 Hindi characters**, after identical NFC and whitespace normalisation. The nine supplied citation checks all match, with **three supported and six unsupported**. These are measurements on the supplied examples, with narrow extraction and claim-checking rules.

The query-vector experiment made **30 full-library requests per condition**. Reuse took **2.95 ms mean**, compared with **5.03 ms without reuse**, and sampled process RSS was **226.49 versus 226.46 MiB**. Recall stayed **0.55**. The fixed condition order and laptop load limit causal inference. This run shows faster warm requests, while fixed condition order limits how broadly that improvement can be claimed.


The same MiniLM encoder, residual adapter and pairwise ranker family are in use. Only one meeting classifier was trained. Both passage models have the same candidate pool and differ by one cosine feature. The eight held-out retrieval questions yielded full-library Hybrid MRR@5 of 0.375 versus 0.250 for the earlier index. This is separate from the easier four-passage validation task. On ties, the first fusion offset tested (25) wins. The cosine configuration wins a reranker tie to retain paraphrase information. The earlier iteration favored simplicity; this version declares its different tie policy.

| Evaluation | Earlier | Current |
| --- | ---: | ---: |
| Meeting macro-F1 | 0.665 | 0.686 |
| Hindi character error rate | 15.31% | 0.65% |
| Public Hybrid Recall@5 | 0.55 | 0.55 |
| Public Hybrid MRR@5 | 0.525 | 0.408 |
| Public selected reranker Recall@5 | 0.65 | 0.65 |
| Public selected reranker MRR@5 | 0.433 | 0.428 |

Changing the passage windows changes which excerpts can overlap an answer. Full-library ranking did not improve on the ten public cases. Source links also displaced a useful hit on Q01. The three-case graph comparison and the fixed-order timing test are small. The graph does not improve this comparison; caching gains refer to the stated warm-request run.

## 11. Run it locally

Use a 64-bit Python 3.12 CPU environment on Windows, with 4 GB free RAM recommended. Run from the folder containing app.py and the supplied data/ directory. Keep the original file_manifest.json beside them. The submission includes the indexes needed on disk, OCR language files, pretrained encoder and trained weights. No account or API key is needed.

```powershell
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
.venv/Scripts/python -m streamlit run app.py
```

Open http://127.0.0.1:8501. On macOS or Linux use .venv/bin/python. Allow a few minutes for package downloads and first imports. The first research request creates the in-memory sparse index. Stop with Ctrl+C. Reset workspace clears the session while keeping the selected client and screen. Choose A and Review for the initial view. Restart after regenerating artifacts.

## 12. Inspect the running examples

* **Review** starts on the petition and v1. Select either amount to inspect its sentence and page. Choose response_v2.pdf and open Trace original citation. Expand Check nine claims against their sources for C03 and C04. Check M05, M07, M09 and M12 under Pending work, and M11 for the decision on the proposed letter. Raw predictions remain visible.
* Ask about INV-2026-017 in Review, switch to B and repeat. B has a private note and a reply. The search field here is a payment lookup with an optional invoice ID, not general private chat. Only the two selected accounts supply its evidence.
* **Sources** opens the public pages and the selected client's PDFs. Choose the reading language, upload a PDF, then select its filename under **Open source** to inspect the original page, extracted text and clickable entities. New files use their first page. Uploaded accounts can also be selected in Review. **Remove uploaded source** removes the selected session upload; Reset workspace clears all session uploads. Upload data/raw_pdfs/statute_contract_source_hi_duplicate.pdf to check duplicate recognition. **Try an unreadable file** is a separate, deliberate failure simulation: its expected error does not mean a normally uploaded PDF failed.
* **Research** accepts typed questions. Choose Petition for the automatically extracted issue. Compare Hybrid with the starred reranker. Choose Q01, Q02 or Q09 under Hybrid and enable Follow source links. Open a quotation or rank to inspect text offsets and mapped original statute pages. Presets load filters. Editing the question retains those filters.
* **Benchmarks** has aggregate results, pairs and training evidence. Offline JSON files are reviewer artifacts and include synthetic private examples. Do not serve this directory as a website.

To rebuild the bundled artifacts, run the following sequence from the project root with Streamlit stopped. Allow roughly 5?20 minutes on a laptop CPU; the supplied artifacts support immediate use without rebuilding. These commands also rerun both reranker configurations, their ablation, the meeting model and evaluation.

```powershell
.venv/Scripts/python evidence.py
.venv/Scripts/python engine.py
.venv/Scripts/python rank.py
.venv/Scripts/python meeting.py
.venv/Scripts/python evaluate.py
.venv/Scripts/python verify.py
```

## 13. Libraries, assets and assistance

The bundled [quantized MiniLM model and vocabulary](https://huggingface.co/Xenova/all-MiniLM-L6-v2) use onnx/model_quantized.onnx and tokenizer.json. [Tesseract tessdata_best](https://github.com/tesseract-ocr/tessdata_best) supplies eng.traineddata and hin.traineddata. Files are under assets/ with their basenames. Python dependencies are pinned in requirements.txt.  The student pack provides the data and synthetic scenarios.

**AI assistance**

Codex was used.


The [two-page technical report](Technical_Report.pdf) provides the submission summary. The archive contains the application, pinned dependencies, supplied source data, model assets, checkpoints, labelled pairs, logs and evaluation results. The original assignment PDF, dataset statistics and all supplied data-folder metadata, scenario checks and meeting documentation are retained for reference. The demo video and handwritten scan are supplied separately.

Train/dev meeting predictions are included in predictions_train.json (3,893 spans) and predictions_dev.json (316 spans). To export them from the saved checkpoint without retraining, run `.venv/Scripts/python meeting.py --export`.
