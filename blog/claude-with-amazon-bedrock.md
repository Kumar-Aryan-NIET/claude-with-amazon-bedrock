# Claude with Amazon Bedrock: From Zero to a Real-World App

> **TL;DR** — You'll go from an empty AWS account to (1) the **Claude Code CLI running on
> Amazon Bedrock** and (2) a **small real-world app** that calls Claude through the Bedrock SDK,
> with copy-paste code in **Python, TypeScript, Java, and the AWS CLI**. No prior Bedrock
> experience assumed.

<sub>🏷️ *Tags: Amazon Bedrock · Claude · Anthropic · AWS · LLM · Generative AI · Tutorial*</sub>

---

## Table of contents

- [Part 0 — What you'll build](#part-0--what-youll-build)
- [Part 1 — Why run Claude *on Bedrock*?](#part-1--why-run-claude-on-bedrock)
- [Part 2 — Core concepts in 5 minutes](#part-2--core-concepts-in-5-minutes)
- [Part 3 — AWS prerequisites](#part-3--aws-prerequisites)
- [Part 4 — Run the Claude Code CLI on Bedrock](#part-4--run-the-claude-code-cli-on-bedrock)
- [Part 5 — Your first API call to Claude](#part-5--your-first-api-call-to-claude)
- [Part 6 — Build a real-world app: PDF Q&A](#part-6--build-a-real-world-app)
- [Part 7 — Make it production-ready](#part-7--make-it-production-ready)
- [Part 8 — Publish to Medium & GitHub](#part-8--publish-to-medium--github)

---

## Part 0 — What you'll build

This is a journey in two halves:

```mermaid
flowchart LR
    subgraph Half 1 — Tooling
      A[AWS account<br/>+ model access] --> B[Claude Code CLI<br/>on Bedrock]
    end
    subgraph Half 2 — Building
      C[First SDK call] --> D[Real-world app]
    end
    B --> C
    D --> E[Publish 🚀]
```

By the end you'll understand **what Bedrock actually is**, have Claude answering you both from
your terminal *and* from your own code, and have a template you can extend into a production
feature.

> 🧭 **Follow along.** Every command in this post is meant to be run. Look for the
> **✅ Checkpoint** callouts — if yours matches, you're on track.

---

## Part 1 — Why run Claude *on Bedrock*?

You can call Claude three ways: the **Anthropic API** directly, **Amazon Bedrock**, or **Google
Vertex AI**. They serve the same models — so why pick Bedrock?

| If you care about… | Bedrock gives you… |
| --- | --- |
| 🔐 **Data governance** | Requests stay inside *your* AWS account and region; no separate vendor to vet. |
| 🧾 **Billing** | Claude usage shows up on your existing AWS bill, under AWS budgets/tags. |
| 👮 **Access control** | You gate access with **IAM** — the same system you already use for S3, Lambda, etc. |
| 🧱 **Integration** | Claude sits next to your other AWS services (Lambda, Step Functions, Bedrock Guardrails). |
| 🌍 **Region residency** | Choose which AWS region serves the model. |

> 💡 **Beginner translation:** "On Bedrock" means *Claude is delivered to you as an AWS service*.
> You authenticate with AWS credentials instead of an Anthropic API key, and the model runs
> within AWS's managed infrastructure.

<details>
<summary>🤔 When would you <em>not</em> use Bedrock?</summary>

If you're a solo developer prototyping quickly and don't already live in AWS, the Anthropic API
is the shortest path (one API key, done). Bedrock shines once **AWS is your home** — your data,
identity, and billing already live there.
</details>

---

## Part 2 — Core concepts in 5 minutes

Five terms unlock everything else:

1. **Amazon Bedrock** — a fully managed AWS service that serves *foundation models* (including
   Claude) behind one API. You don't manage servers or GPUs.
2. **Foundation model** — the underlying model (e.g. *Claude Sonnet 4.6*). In Bedrock each has
   an ID like `anthropic.claude-sonnet-4-6`.
3. **Inference profile** — a routing wrapper that lets a request run in one of several regions
   for capacity/resilience. Its ID is **prefixed with a region group**, e.g.
   `us.anthropic.claude-sonnet-4-6`. **This is usually the ID you actually use.**
4. **Invoke API** — the Bedrock endpoint you call to run a model
   (`InvokeModel` / `InvokeModelWithResponseStream` for streaming).
5. **The request body** — for Claude, a small JSON object using Anthropic's **Messages** shape:

   ```json
   {
     "anthropic_version": "bedrock-2023-05-31",
     "max_tokens": 512,
     "messages": [{ "role": "user", "content": "Hello, Claude!" }]
   }
   ```

```mermaid
flowchart LR
    You[Your code / CLI] -->|InvokeModel + IAM creds| BR[Bedrock Runtime]
    BR -->|routes via| IP[Inference profile<br/>us.anthropic.claude-…]
    IP --> M[(Claude<br/>foundation model)]
    M --> BR --> You
```

> ⚠️ **Two facts that save you an hour of debugging:**
> 1. If you call a *plain* model ID and see **"on-demand throughput isn't supported"**, switch to
>    the **inference-profile ID** (the `us.`-prefixed one).
> 2. Claude Code on Bedrock uses the **Invoke API**, *not* the Converse API.

<details>
<summary>📋 What model IDs should I use? (current, as of writing)</summary>

| Family | Inference-profile ID |
| --- | --- |
| Opus | `us.anthropic.claude-opus-4-8` |
| Sonnet | `us.anthropic.claude-sonnet-4-6` |
| Haiku | `us.anthropic.claude-haiku-4-5-20251001-v1:0` |

IDs change as new models ship. Verify what *your* account can call with:
`aws bedrock list-inference-profiles --region us-east-1`.
</details>

---

## Part 3 — AWS prerequisites

You need three things: **model access**, an **IAM policy**, and **credentials**.

### 3.1 Enable Anthropic models (once per account)

1. Open the **[Bedrock console](https://console.aws.amazon.com/bedrock/)** → **Model catalog**.
2. Pick an Anthropic model (e.g. *Claude Sonnet 4.6*).
3. Fill in the short **use-case form**. ✅ Access is granted **immediately**.

### 3.2 Create an IAM policy

Create this policy and attach it to your user/role (IAM → Policies → Create → JSON):

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AllowModelAndInferenceProfileAccess",
      "Effect": "Allow",
      "Action": [
        "bedrock:InvokeModel",
        "bedrock:InvokeModelWithResponseStream",
        "bedrock:ListInferenceProfiles",
        "bedrock:GetInferenceProfile"
      ],
      "Resource": [
        "arn:aws:bedrock:*:*:inference-profile/*",
        "arn:aws:bedrock:*:*:application-inference-profile/*",
        "arn:aws:bedrock:*:*:foundation-model/*"
      ]
    }
  ]
}
```

### 3.3 Give yourself credentials

Pick whichever matches your setup:

| Method | Command |
| --- | --- |
| IAM user on a laptop | `aws configure` |
| Corporate SSO | `aws sso login --profile <name>` then `export AWS_PROFILE=<name>` |
| Bedrock API key (simplest) | `export AWS_BEARER_TOKEN_BEDROCK=<key>` |

> ✅ **Checkpoint:** `aws bedrock list-inference-profiles --region us-east-1` returns a JSON list
> that includes Claude models. If so, your account + IAM + credentials all work.

📎 *Full detail, including AWS Organizations and the exact env-var forms, is in
[SETUP.md](../SETUP.md).*

---

## Part 4 — Run the Claude Code CLI on Bedrock

This is the "AI in your terminal" half. Two paths:

### 4.1 The easy path — the wizard

```bash
claude
```

Choose **3rd-party platform → Amazon Bedrock**. The wizard detects your AWS profile and region,
checks which Claude models you can invoke, lets you **pin** versions, and saves everything to
your user settings. Re-run anytime with **`/setup-bedrock`**.

### 4.2 The manual path — environment variables

For CI or explicit control:

```bash
export CLAUDE_CODE_USE_BEDROCK=1
export AWS_REGION=us-east-1        # REQUIRED — not read from ~/.aws/config!

# Pin model versions (recommended on teams):
export ANTHROPIC_DEFAULT_OPUS_MODEL='us.anthropic.claude-opus-4-8'
export ANTHROPIC_DEFAULT_SONNET_MODEL='us.anthropic.claude-sonnet-4-6'
export ANTHROPIC_DEFAULT_HAIKU_MODEL='us.anthropic.claude-haiku-4-5-20251001-v1:0'
```

> ⚠️ **Top two beginner mistakes:**
> - Forgetting `AWS_REGION` (it is **required** and **not** taken from your `.aws` config).
> - Expecting `/logout` to work — on Bedrock, auth is your AWS credentials, so it's disabled.

### 4.3 Verify

```text
claude
/status        →  provider should read:  Amazon Bedrock
```

> ✅ **Checkpoint:** `/status` says **Amazon Bedrock**. You now have Claude in your terminal,
> billed through AWS. 🎉

<details>
<summary>🧠 Bonus: the 1M-token context window</summary>

Opus 4.6+ and Sonnet 4.6 support a **1-million-token** context on Bedrock. Append `[1m]` to a
pinned model ID (or accept the wizard's 1M option) to load very large codebases/documents in one
shot.
</details>

---

## Part 5 — Your first API call to Claude

Now the "AI in your code" half. Same model, called directly through the Bedrock **Invoke API**.
Set these once (see [SETUP.md](../SETUP.md) Step 8 for the `.env`):

```dotenv
AWS_REGION=us-east-1
BEDROCK_MODEL_ID=us.anthropic.claude-sonnet-4-6
```

Then pick your language — all four send the *same* JSON body and read the *same* response shape:

<details open>
<summary><strong>🐍 Python</strong> (boto3)</summary>

```python
import json, os, boto3

client = boto3.client("bedrock-runtime", region_name=os.environ["AWS_REGION"])
body = {
    "anthropic_version": "bedrock-2023-05-31",
    "max_tokens": 512,
    "messages": [{"role": "user", "content": "In one sentence, what is Amazon Bedrock?"}],
}
resp = client.invoke_model(modelId=os.environ["BEDROCK_MODEL_ID"], body=json.dumps(body))
print(json.loads(resp["body"].read())["content"][0]["text"])
```
</details>

<details>
<summary><strong>🟦 TypeScript</strong> (AWS SDK v3)</summary>

```ts
import { BedrockRuntimeClient, InvokeModelCommand } from "@aws-sdk/client-bedrock-runtime";

const client = new BedrockRuntimeClient({ region: process.env.AWS_REGION });
const body = {
  anthropic_version: "bedrock-2023-05-31",
  max_tokens: 512,
  messages: [{ role: "user", content: "In one sentence, what is Amazon Bedrock?" }],
};
const resp = await client.send(new InvokeModelCommand({
  modelId: process.env.BEDROCK_MODEL_ID, body: JSON.stringify(body), contentType: "application/json",
}));
console.log(JSON.parse(new TextDecoder().decode(resp.body)).content[0].text);
```
</details>

<details>
<summary><strong>☕ Java</strong> (AWS SDK v2)</summary>

```java
var client = BedrockRuntimeClient.builder().region(Region.of(System.getenv("AWS_REGION"))).build();
var body = new JSONObject()
    .put("anthropic_version", "bedrock-2023-05-31")
    .put("max_tokens", 512)
    .put("messages", new JSONArray().put(new JSONObject()
        .put("role", "user").put("content", "In one sentence, what is Amazon Bedrock?")));
var resp = client.invokeModel(InvokeModelRequest.builder()
    .modelId(System.getenv("BEDROCK_MODEL_ID"))
    .contentType("application/json")
    .body(SdkBytes.fromUtf8String(body.toString())).build());
System.out.println(new JSONObject(resp.body().asUtf8String())
    .getJSONArray("content").getJSONObject(0).getString("text"));
```
</details>

<details>
<summary><strong>🖥️ AWS CLI</strong></summary>

```bash
aws bedrock-runtime invoke-model \
  --region "$AWS_REGION" --model-id "$BEDROCK_MODEL_ID" \
  --content-type application/json \
  --body "$(echo '{"anthropic_version":"bedrock-2023-05-31","max_tokens":512,
            "messages":[{"role":"user","content":"In one sentence, what is Amazon Bedrock?"}]}' | base64)" \
  /dev/stdout | jq -r '.content[0].text'
```
</details>

> ✅ **Checkpoint:** all four print a one-sentence answer. Notice the response is a **list of
> content blocks** — `content[0].text` is the first text block. Real apps may receive several
> blocks (text, tool calls, etc.).

📂 Full runnable versions live in [`examples/`](../examples/).

---

## Part 6 — Build a real-world app

We'll build a **PDF Q&A** app: ask plain-English questions about your own PDF and get answers
grounded in its contents. This is the "Hello World" of **RAG (Retrieval-Augmented Generation)**.

### What problem are we solving?

Claude doesn't know what's in *your* PDF. You *could* paste the whole document into every
prompt — but a long manual costs a lot of tokens and burying the answer in 200 pages of
irrelevant text actually *lowers* accuracy. **RAG** fixes this: fetch only the relevant pieces
and send *those*.

> 📖 **New to RAG?** The name says it: we **Retrieve** the relevant text, then **Augment** the
> prompt with it, so Claude can **Generate** a grounded answer. That's the whole idea.

```mermaid
flowchart LR
    PDF[📄 Your PDF] -->|1 extract| TXT[Plain text]
    TXT -->|2 chunk| CH[Chunks]
    Q[❓ Question] -->|3 retrieve<br/>keyword score| CH
    CH -->|top matches| P[4 Build prompt:<br/>context + question]
    Q --> P
    P -->|5 InvokeModel| CL[(Claude on Bedrock)]
    CL -->|6 grounded answer| A[✅ Answer + sources]
```

**Our six stages:**

| # | Stage | What it does |
| --- | --- | --- |
| 1 | **Extract** | Pull raw text out of the PDF |
| 2 | **Chunk** | Split text into paragraph-sized pieces |
| 3 | **Retrieve** | Score chunks by keyword overlap, keep the top matches |
| 4 | **Build prompt** | Combine top chunks + question + a "answer only from this context" rule |
| 5 | **Call** | `InvokeModel` on Bedrock — the Part 5 pattern |
| 6 | **Answer** | Return Claude's grounded reply, citing which chunks it used |

> 🪶 **Why "lite"?** Production RAG ranks chunks with *embeddings* and stores them in a *vector
> database*. We use plain **keyword scoring** held **in memory** — no extra services, ~20 lines,
> and it teaches the exact same RAG *shape*. We'll point out where you'd swap in embeddings.

---

### Stage 1 — Extract text from the PDF

Claude needs **text**, not the PDF's binary format. Each language has a battle-tested library
for this; the CLI uses `pdftotext` from poppler. We'll expose one function, `extract_text(path)
→ str`, that the later stages build on.

<details open>
<summary><strong>🐍 Python</strong> — <code>pip install pypdf</code></summary>

```python
from pypdf import PdfReader

def extract_text(path: str) -> str:
    """Return all text from a PDF as one string (pages joined by blank lines)."""
    reader = PdfReader(path)
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n\n".join(pages)
```
</details>

<details>
<summary><strong>🟦 TypeScript</strong> — <code>npm i pdf-parse</code></summary>

```ts
import { readFile } from "node:fs/promises";
import pdfParse from "pdf-parse";

export async function extractText(path: string): Promise<string> {
  const buffer = await readFile(path);
  const data = await pdfParse(buffer);
  return data.text; // pdf-parse already joins pages for us
}
```
</details>

<details>
<summary><strong>☕ Java</strong> — Apache PDFBox (<code>org.apache.pdfbox:pdfbox</code>)</summary>

```java
import org.apache.pdfbox.Loader;
import org.apache.pdfbox.pdmodel.PDDocument;
import org.apache.pdfbox.text.PDFTextStripper;
import java.io.File;

static String extractText(String path) throws Exception {
    try (PDDocument doc = Loader.loadPDF(new File(path))) {
        return new PDFTextStripper().getText(doc);
    }
}
```
</details>

<details>
<summary><strong>🖥️ CLI</strong> — <code>pdftotext</code> (poppler-utils)</summary>

```bash
# Outputs plain text to stdout; "-" means "write to stdout"
pdftotext mydoc.pdf -          # the later stages read this text
# Tip: -layout preserves columns/tables better for some PDFs
```
</details>

> ⚠️ **Reality check:** these handle *text-based* PDFs. A scanned/image-only PDF returns empty
> text — that needs **OCR** (e.g. Amazon Textract) first. We'll assume a normal text PDF.

> ✅ **Checkpoint:** calling `extract_text("yourfile.pdf")` prints a wall of readable text. If
> it's empty, your PDF is likely scanned images → you'd need OCR.

---

### Stage 2 — Chunk the text

We have one giant string. Now we cut it into **chunks** — small, self-contained pieces of text
that can be ranked independently in Stage 3.

> 📖 **Why chunk?** Claude can answer from a 300-word excerpt much better than from a random
> slice of 50,000 words. Smaller chunks also make scoring (Stage 3) accurate: the right answer
> stands out when it's the *only* thing in its chunk, not buried with unrelated paragraphs.

**Design decisions baked in:**
- **Size:** ~500 characters per chunk. Small enough to be specific, large enough to have context.
  (Production systems often use ~256–512 *tokens* instead; characters are close enough for us.)
- **Overlap:** 100 characters. The tail of one chunk is repeated at the head of the next —
  so an answer that straddles a boundary still appears in full in at least one chunk.
- **Record shape:** each chunk carries an `index` (its position in the document) so we can cite
  it in the answer.

```
┌──────── chunk 0 ─────────┐
│ ...text text text text...│
│               ┌──────────│── chunk 1 ──────────┐
└───────────────│───────────┘  ← 100-char overlap │
                │ text text text text text text...│
                └─────────────────────────────────┘
```

<details open>
<summary><strong>🐍 Python</strong></summary>

```python
def chunk_text(text: str, size: int = 500, overlap: int = 100) -> list[dict]:
    """Split text into overlapping chunks; each chunk is {"index": int, "text": str}."""
    chunks, start = [], 0
    while start < len(text):
        end = min(start + size, len(text))
        chunks.append({"index": len(chunks), "text": text[start:end].strip()})
        start += size - overlap
    return chunks
```
</details>

<details>
<summary><strong>🟦 TypeScript</strong></summary>

```ts
interface Chunk { index: number; text: string }

export function chunkText(text: string, size = 500, overlap = 100): Chunk[] {
  const chunks: Chunk[] = [];
  for (let start = 0; start < text.length; start += size - overlap) {
    const slice = text.slice(start, start + size).trim();
    if (slice) chunks.push({ index: chunks.length, text: slice });
  }
  return chunks;
}
```
</details>

<details>
<summary><strong>☕ Java</strong></summary>

```java
record Chunk(int index, String text) {}

static List<Chunk> chunkText(String text, int size, int overlap) {
    var chunks = new ArrayList<Chunk>();
    for (int start = 0; start < text.length(); start += size - overlap) {
        int end = Math.min(start + size, text.length());
        String slice = text.substring(start, end).strip();
        if (!slice.isEmpty()) chunks.add(new Chunk(chunks.size(), slice));
    }
    return chunks;
}
```
</details>

<details>
<summary><strong>🖥️ CLI</strong></summary>

```bash
# split the extracted text into 500-char chunks (saved as chunk_000.txt, chunk_001.txt, …)
# fold outputs one 500-char line per chunk; awk writes each line to its own numbered file
fold -w500 extracted.txt | \
  awk '{print > sprintf("chunk_%03d.txt", NR)}'
# (CLI retrieval in Stage 3 will grep across these files)
```
</details>

> ✅ **Checkpoint:** `chunk_text(extract_text("yourfile.pdf"))` returns a list of dicts/objects.
> A 10-page PDF should produce roughly 50–150 chunks. Print `len(chunks)` to confirm.

> 💡 **Where production differs:** real systems chunk by *token count* (using the model's
> tokenizer), not characters, because Claude's context is measured in tokens. They also respect
> *paragraph/section boundaries* so chunks don't split mid-sentence. Both are refinements on
> the same idea.

---

### Stage 3 — Retrieve the relevant chunks

We have dozens (or hundreds) of chunks. Now we find the **few that actually answer the
question**. This is the "R" in RAG — and it's where the magic happens.

> 📖 **How keyword scoring works:** split both the question and each chunk into individual words,
> count how many words they share, and rank chunks by that overlap count. The top-N chunks are
> "probably relevant"; everything else is discarded. Simple, fast, zero extra services.

**Step by step:**
1. Normalise: lowercase everything, strip punctuation.
2. Tokenise: split on whitespace → a set of words.
3. Intersect: `question_words ∩ chunk_words` → the shared words.
4. Score: the size of that intersection.
5. Sort chunks by score, descending.
6. Return the top-N (we'll use top-3 by default).

```
question: "What is the refund policy?"
   words: {what, is, the, refund, policy}

chunk 42: "…our refund policy states 30 days…"
   words: {our, refund, policy, states, 30, days}
 overlap: {refund, policy}  → score 2  ✅

chunk 7:  "…contact us at support@example.com…"
   words: {contact, us, at, support@example.com}
 overlap: {}                → score 0  ❌
```

<details open>
<summary><strong>🐍 Python</strong></summary>

```python
import re

def retrieve(question: str, chunks: list[dict], top_n: int = 3) -> list[dict]:
    """Return the top_n chunks most relevant to the question by keyword overlap."""
    def words(text: str) -> set[str]:
        return set(re.sub(r"[^\w\s]", "", text.lower()).split())

    q_words = words(question)
    scored = sorted(chunks, key=lambda c: len(words(c["text"]) & q_words), reverse=True)
    return scored[:top_n]
```
</details>

<details>
<summary><strong>🟦 TypeScript</strong></summary>

```ts
function words(text: string): Set<string> {
  return new Set(text.toLowerCase().replace(/[^\w\s]/g, "").split(/\s+/));
}

export function retrieve(question: string, chunks: Chunk[], topN = 3): Chunk[] {
  const qWords = words(question);
  return [...chunks]
    .sort((a, b) => {
      const score = (c: Chunk) => [...words(c.text)].filter(w => qWords.has(w)).length;
      return score(b) - score(a);
    })
    .slice(0, topN);
}
```
</details>

<details>
<summary><strong>☕ Java</strong></summary>

```java
static List<Chunk> retrieve(String question, List<Chunk> chunks, int topN) {
    Set<String> qWords = words(question);
    return chunks.stream()
        .sorted(Comparator.comparingInt((Chunk c) ->
            (int) words(c.text()).stream().filter(qWords::contains).count()).reversed())
        .limit(topN)
        .toList();
}

private static Set<String> words(String text) {
    // Set.of() throws on duplicates; use HashSet to handle repeated words safely
    return new HashSet<>(Arrays.asList(
        text.toLowerCase().replaceAll("[^\\w\\s]", "").split("\\s+")));
}
```
</details>

<details>
<summary><strong>🖥️ CLI</strong></summary>

```bash
# Score each chunk file by keyword matches, print top 3
QUESTION="what is the refund policy"
for f in chunk_*.txt; do
  score=$(grep -ioF "$(echo "$QUESTION" | tr ' ' '\n')" "$f" 2>/dev/null | wc -l)
  echo "$score $f"
done | sort -rn | head -3 | awk '{print $2}'
# pipe these filenames to Stage 4 to build the prompt
```
</details>

> ✅ **Checkpoint:** `retrieve("What is the refund policy?", chunks)` returns 3 chunks whose text
> visibly contains refund/policy-related words. If all scores are 0, check that your PDF
> actually contains text (Stage 1 checkpoint) and that the question shares words with it.

> 💡 **Where production differs:** real systems replace keyword overlap with **embedding
> similarity** — each chunk and the question are encoded as vectors by a model (e.g. Amazon
> Titan Embeddings on Bedrock), and similarity is measured as the angle between those vectors.
> Embeddings understand *synonyms* ("refund" ≈ "money back") while keyword scoring misses them.
> Same retrieve function signature — just swap the scoring logic.

---

### Stage 4 — Build the prompt

We have 3 relevant chunks. Now we **assemble the message** Claude will actually receive.
This stage has two parts: a **system prompt** (instructions) and a **user message** (context + question).

> 📖 **Why a system prompt?** Without one, Claude will answer from its training data if it
> doesn't know the answer from the context — which looks like a helpful answer but may be
> completely wrong for *your* document. The system prompt says: *"stay in your lane; if the
> answer isn't in the provided context, say so."* This is what makes the app trustworthy.

**The structure we'll build:**

```
SYSTEM:
  You are a helpful assistant that answers questions about a document.
  Answer ONLY from the context below. If the answer is not in the context, say
  "I don't have enough information in the provided document to answer that."
  Cite the chunk index (e.g. [chunk 3]) after each claim.

USER:
  Context:
  --- chunk 0 ---
  <text of chunk 0>
  --- chunk 1 ---
  <text of chunk 1>
  --- chunk 2 ---
  <text of chunk 2>

  Question: <user's question>
```

The chunk separators (`--- chunk N ---`) give Claude an anchor to cite, and give the reader
a way to verify the answer against the source.

<details open>
<summary><strong>🐍 Python</strong></summary>

```python
def build_prompt(question: str, top_chunks: list[dict]) -> tuple[str, str]:
    """Return (system_prompt, user_message) ready for the Bedrock Messages API."""
    system = (
        "You are a helpful assistant that answers questions about a document.\n"
        "Answer ONLY from the context below. If the answer is not in the context, "
        "say \"I don't have enough information in the provided document to answer that.\"\n"
        "Cite the chunk index (e.g. [chunk 3]) after each claim."
    )
    context_blocks = "\n".join(
        f"--- chunk {c['index']} ---\n{c['text']}" for c in top_chunks
    )
    user_message = f"Context:\n{context_blocks}\n\nQuestion: {question}"
    return system, user_message
```
</details>

<details>
<summary><strong>🟦 TypeScript</strong></summary>

```ts
export function buildPrompt(question: string, topChunks: Chunk[]): { system: string; user: string } {
  const system =
    "You are a helpful assistant that answers questions about a document.\n" +
    "Answer ONLY from the context below. If the answer is not in the context, " +
    "say \"I don't have enough information in the provided document to answer that.\"\n" +
    "Cite the chunk index (e.g. [chunk 3]) after each claim.";

  const context = topChunks.map(c => `--- chunk ${c.index} ---\n${c.text}`).join("\n");
  return { system, user: `Context:\n${context}\n\nQuestion: ${question}` };
}
```
</details>

<details>
<summary><strong>☕ Java</strong></summary>

```java
record Prompt(String system, String user) {}

static Prompt buildPrompt(String question, List<Chunk> topChunks) {
    String system = """
        You are a helpful assistant that answers questions about a document.
        Answer ONLY from the context below. If the answer is not in the context, \
        say "I don't have enough information in the provided document to answer that."
        Cite the chunk index (e.g. [chunk 3]) after each claim.""";

    String context = topChunks.stream()
        .map(c -> "--- chunk " + c.index() + " ---\n" + c.text())
        .collect(Collectors.joining("\n"));

    return new Prompt(system, "Context:\n" + context + "\n\nQuestion: " + question);
}
```
</details>

<details>
<summary><strong>🖥️ CLI</strong> — assemble the body JSON inline</summary>

```bash
# $TOP_CHUNKS is a newline-separated list of filenames from Stage 3
# Build context block
CONTEXT=""
for f in $TOP_CHUNKS; do
  IDX=$(echo "$f" | grep -o '[0-9]*')
  CONTEXT+=$'\n'"--- chunk $IDX ---"$'\n'"$(cat "$f")"
done

SYSTEM="You are a helpful assistant. Answer ONLY from the context. \
If the answer is not there, say so. Cite [chunk N] after each claim."

# Outputs ready-to-use JSON (piped to Stage 5)
jq -n --arg sys "$SYSTEM" --arg ctx "$CONTEXT" --arg q "$QUESTION" '{
  anthropic_version: "bedrock-2023-05-31",
  max_tokens: 1024,
  system: $sys,
  messages: [{ role: "user", content: ("Context:\n" + $ctx + "\n\nQuestion: " + $q) }]
}'
```
</details>

> ✅ **Checkpoint:** print the assembled user message. You should see the 3 chunk blocks followed
> by your question. The total should be well under 4,000 characters for a typical query — a
> fraction of what sending the whole document would cost.

> 💡 **The grounding contract:** the phrase *"Answer ONLY from the context"* is doing a lot of
> work. Without it Claude will helpfully fill gaps from training data — which can look right but
> be wrong for *your* specific document (e.g. your company's custom refund window vs. the
> industry norm it was trained on). Always include it in document-QA prompts.

---

### Stage 5 — Call Bedrock (with streaming)

This is the Part 5 `InvokeModel` pattern again — but with two upgrades:

1. **`system` field added** to the request body (that's the grounding instruction from Stage 4).
2. **Streaming** via `InvokeModelWithResponseStream` — Claude sends tokens as it generates them,
   so the user sees words appearing instead of waiting for the full response. Much better UX for
   answers longer than a sentence.

> 📖 **How streaming works on Bedrock:** instead of one big response body, the API returns a
> stream of small `chunk` events. Each event contains a JSON delta with the next piece of text.
> You accumulate the deltas; at the end you have the full answer.

<details open>
<summary><strong>🐍 Python</strong></summary>

```python
import json, os, boto3

def call_claude(system: str, user_message: str) -> str:
    """Stream a response from Claude on Bedrock and return the full text."""
    client = boto3.client("bedrock-runtime", region_name=os.environ["AWS_REGION"])
    body = {
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 1024,
        "system": system,
        "messages": [{"role": "user", "content": user_message}],
    }
    resp = client.invoke_model_with_response_stream(
        modelId=os.environ["BEDROCK_MODEL_ID"],
        body=json.dumps(body),
    )
    full_text = ""
    for event in resp["body"]:
        delta = json.loads(event["chunk"]["bytes"])
        if delta.get("type") == "content_block_delta":
            piece = delta["delta"].get("text", "")
            print(piece, end="", flush=True)  # stream to terminal in real time
            full_text += piece
    print()  # newline after stream ends
    return full_text
```
</details>

<details>
<summary><strong>🟦 TypeScript</strong></summary>

```ts
import {
  BedrockRuntimeClient,
  InvokeModelWithResponseStreamCommand,
} from "@aws-sdk/client-bedrock-runtime";

export async function callClaude(system: string, userMessage: string): Promise<string> {
  const client = new BedrockRuntimeClient({ region: process.env.AWS_REGION });
  const body = {
    anthropic_version: "bedrock-2023-05-31",
    max_tokens: 1024,
    system,
    messages: [{ role: "user", content: userMessage }],
  };
  const resp = await client.send(new InvokeModelWithResponseStreamCommand({
    modelId: process.env.BEDROCK_MODEL_ID,
    body: JSON.stringify(body),
    contentType: "application/json",
  }));

  let fullText = "";
  for await (const event of resp.body!) {
    if (event.chunk?.bytes) {
      const delta = JSON.parse(new TextDecoder().decode(event.chunk.bytes));
      if (delta.type === "content_block_delta") {
        const piece = delta.delta?.text ?? "";
        process.stdout.write(piece);
        fullText += piece;
      }
    }
  }
  console.log();
  return fullText;
}
```
</details>

<details>
<summary><strong>☕ Java</strong></summary>

```java
import software.amazon.awssdk.services.bedrockruntime.BedrockRuntimeAsyncClient;
import software.amazon.awssdk.services.bedrockruntime.model.*;

static String callClaude(String system, String userMessage) throws Exception {
    var client = BedrockRuntimeAsyncClient.builder()
        .region(Region.of(System.getenv("AWS_REGION"))).build();

    var body = new JSONObject()
        .put("anthropic_version", "bedrock-2023-05-31")
        .put("max_tokens", 1024)
        .put("system", system)
        .put("messages", new JSONArray().put(
            new JSONObject().put("role", "user").put("content", userMessage)));

    var sb = new StringBuilder();
    var handler = InvokeModelWithResponseStreamResponseHandler.builder()
        .subscriber(InvokeModelWithResponseStreamResponseHandler.Visitor.builder()
            .onChunk(chunk -> {
                var delta = new JSONObject(chunk.bytes().asUtf8String());
                if ("content_block_delta".equals(delta.optString("type"))) {
                    var piece = delta.optJSONObject("delta", new JSONObject()).optString("text");
                    System.out.print(piece);
                    sb.append(piece);
                }
            }).build())
        .build();

    client.invokeModelWithResponseStream(
        InvokeModelWithResponseStreamRequest.builder()
            .modelId(System.getenv("BEDROCK_MODEL_ID"))
            .contentType("application/json")
            .body(SdkBytes.fromUtf8String(body.toString()))
            .build(),
        handler).get();
    System.out.println();
    return sb.toString();
}
```
</details>

<details>
<summary><strong>🖥️ CLI</strong> — streaming via SSE output piped through jq</summary>

```bash
# Bedrock CLI streaming: each SSE event is a JSON line; jq extracts text deltas
aws bedrock-runtime invoke-model-with-response-stream \
  --region "$AWS_REGION" \
  --model-id "$BEDROCK_MODEL_ID" \
  --content-type application/json \
  --body "$(base64 < prompt.json)" \
  /dev/stdout \
| jq -rj 'select(.chunk) | .chunk.bytes | @base64d | fromjson
          | select(.type == "content_block_delta") | .delta.text // empty'
```
</details>

---

### Stage 6 — The complete app (put it all together)

All five stages are functions. Now wire them into one `ask(pdf_path, question)` call:

<details open>
<summary><strong>🐍 Python</strong> — complete <code>rag.py</code> (all stages in one file)</summary>

```python
# Full file: examples/python/rag.py  — copy-paste and run directly
# All six stages are in this one file for clarity; no extra modules needed.
import json, os, re, sys
import boto3
from pypdf import PdfReader

def extract_text(path):        # Stage 1
    return "\n\n".join(p.extract_text() or "" for p in PdfReader(path).pages)

def chunk_text(text, size=500, overlap=100):   # Stage 2
    chunks, start = [], 0
    while start < len(text):
        end = min(start + size, len(text))
        chunks.append({"index": len(chunks), "text": text[start:end].strip()})
        start += size - overlap
    return chunks

def retrieve(question, chunks, top_n=3):       # Stage 3
    def words(t): return set(re.sub(r"[^\w\s]", "", t.lower()).split())
    q = words(question)
    return sorted(chunks, key=lambda c: len(words(c["text"]) & q), reverse=True)[:top_n]

def build_prompt(question, top_chunks):        # Stage 4
    system = ("You are a helpful assistant. Answer ONLY from the context below. "
              "If not in context, say so. Cite [chunk N] after each claim.")
    ctx = "\n".join(f"--- chunk {c['index']} ---\n{c['text']}" for c in top_chunks)
    return system, f"Context:\n{ctx}\n\nQuestion: {question}"

def call_claude(system, user_message):         # Stage 5 (streaming)
    client = boto3.client("bedrock-runtime", region_name=os.environ["AWS_REGION"])
    body = {"anthropic_version": "bedrock-2023-05-31", "max_tokens": 1024,
            "system": system, "messages": [{"role": "user", "content": user_message}]}
    resp = client.invoke_model_with_response_stream(
        modelId=os.environ["BEDROCK_MODEL_ID"], body=json.dumps(body))
    full = ""
    for event in resp["body"]:
        d = json.loads(event["chunk"]["bytes"])
        if d.get("type") == "content_block_delta":
            piece = d["delta"].get("text", "")
            print(piece, end="", flush=True)
            full += piece
    print(); return full

def ask(pdf_path, question):                   # Stage 6 — wire it all together
    print(f"\n📄 Loading {pdf_path}…")
    chunks = chunk_text(extract_text(pdf_path))
    top    = retrieve(question, chunks)
    print(f"🔍 Retrieved {len(top)} chunks (indices: {[c['index'] for c in top]})")
    print("\n💬 Answer:\n")
    call_claude(*build_prompt(question, top))

if __name__ == "__main__":
    ask(sys.argv[1], " ".join(sys.argv[2:]))
```

```bash
export AWS_REGION=us-east-1
export BEDROCK_MODEL_ID=us.anthropic.claude-sonnet-4-6
python rag.py annual_report.pdf "What was the total revenue in Q3?"
```
</details>

<details>
<summary><strong>🟦 TypeScript</strong> — complete <code>rag.ts</code></summary>

```ts
import { extractText } from "./extract.js";
import { chunkText }   from "./chunk.js";
import { retrieve }    from "./retrieve.js";
import { buildPrompt } from "./prompt.js";
import { callClaude }  from "./call.js";

async function ask(pdfPath: string, question: string) {
  console.log(`\n📄 Loading ${pdfPath}…`);
  const text   = await extractText(pdfPath);
  const chunks = chunkText(text);
  const top    = retrieve(question, chunks);

  console.log(`🔍 Retrieved ${top.length} chunks (indices: ${top.map(c => c.index)})`);
  const { system, user } = buildPrompt(question, top);

  console.log("\n💬 Answer:\n");
  await callClaude(system, user);
}

const [,, pdfPath, ...qWords] = process.argv;
ask(pdfPath, qWords.join(" "));
```
</details>

<details>
<summary><strong>☕ Java</strong> — complete <code>RagApp.java</code></summary>

```java
public class RagApp {
    public static void main(String[] args) throws Exception {
        String pdfPath = args[0], question = args[1];

        System.out.println("\n📄 Loading " + pdfPath + "…");
        String        text   = extractText(pdfPath);
        List<Chunk>   chunks = chunkText(text, 500, 100);
        List<Chunk>   top    = retrieve(question, chunks, 3);

        System.out.println("🔍 Retrieved " + top.size() + " chunks");
        Prompt p = buildPrompt(question, top);

        System.out.println("\n💬 Answer:\n");
        callClaude(p.system(), p.user());
    }
}
```

```bash
mvn package
AWS_REGION=us-east-1 BEDROCK_MODEL_ID=us.anthropic.claude-sonnet-4-6 \
  mvn exec:java -Dexec.args="annual_report.pdf 'What was the total revenue in Q3?'"
```
</details>

<details>
<summary><strong>🖥️ CLI</strong> — one-liner pipeline</summary>

```bash
export PDF=annual_report.pdf
export QUESTION="What was the total revenue in Q3?"
export AWS_REGION=us-east-1
export BEDROCK_MODEL_ID=us.anthropic.claude-sonnet-4-6

pdftotext "$PDF" - \
  | fold -w500 \
  | awk '{f=sprintf("chunk_%03d.txt",NR); print > f}' \
  && TOP=$(for f in chunk_*.txt; do
       echo "$(grep -ioFf <(echo "$QUESTION"|tr ' ' '\n') "$f"|wc -l) $f"
     done | sort -rn | head -3 | awk '{print $2}') \
  && CONTEXT=$(for f in $TOP; do
       echo "--- chunk $(echo $f|grep -o '[0-9]*') ---"; cat "$f"; done) \
  && jq -n \
       --arg sys "Answer ONLY from the context. Cite [chunk N]. If not in context, say so." \
       --arg ctx "$CONTEXT" --arg q "$QUESTION" \
       '{anthropic_version:"bedrock-2023-05-31",max_tokens:1024,system:$sys,
         messages:[{role:"user",content:("Context:\n"+$ctx+"\n\nQuestion: "+$q)}]}' \
       > prompt.json \
  && aws bedrock-runtime invoke-model-with-response-stream \
       --region "$AWS_REGION" --model-id "$BEDROCK_MODEL_ID" \
       --content-type application/json \
       --body "$(base64 < prompt.json)" /dev/stdout \
     | jq -rj 'select(.chunk)|.chunk.bytes|@base64d|fromjson
               |select(.type=="content_block_delta")|.delta.text // empty'
```
</details>

> ✅ **Final checkpoint:** running the complete app against a real PDF prints:
> ```
> 📄 Loading annual_report.pdf…
> 🔍 Retrieved 3 chunks (indices: [12, 15, 16])
>
> 💬 Answer:
>
> According to the document, total Q3 revenue was $4.2B [chunk 12], a 14% increase
> year-over-year [chunk 15].
> ```
> The `[chunk N]` citations are the grounding contract in action — the reader can look up
> exactly what text Claude used.

---

## Part 7 — Make it production-ready

The PDF Q&A app works. Now we layer on the five concerns that separate a demo from something
you'd actually ship on Bedrock.

---

### 7.1 Prompt caching — stop paying for repeated context

Every time a user asks a question our app sends the same system prompt plus up to 3 chunks to
Claude. If those chunks are identical across calls (e.g. a shared FAQ document), you're paying
full input-token price every time.

**Prompt caching** lets Bedrock reuse the KV cache from a previous request for up to 5 minutes
(default) or 1 hour (optional, higher rate). The parts of the prompt that don't change — the
system prompt, boilerplate instructions — are the ideal cache targets.

**Enable it with one env var:**

```bash
# 5-minute cache (default, no extra config needed — just don't disable it)
# 1-hour cache (billed at a higher rate, but saves more on slow-moving documents):
export ENABLE_PROMPT_CACHING_1H=1
```

**To verify it's working:** the Bedrock response includes a `usage` block. Watch for
`cache_read_input_tokens > 0` on the second and subsequent calls with the same context.

> ⚠️ **Regional availability:** prompt caching is not available in all Bedrock regions. If
> `cache_read_input_tokens` stays at 0 across repeated identical calls, check
> [Bedrock's supported models & regions list](https://docs.aws.amazon.com/bedrock/latest/userguide/prompt-caching.html#prompt-caching-models)
> and consider switching to `us-east-1` or `us-west-2`.

> 💡 For our RAG app, cache the **system prompt** (it never changes) and consider pre-loading
> a fixed set of frequently-queried chunks into a warm cache call before the first user query.

---

### 7.2 Bedrock Guardrails — content filtering at the API layer

Guardrails let you enforce content policies on every request and response *before* your code
sees them — at the Bedrock layer, not in your app logic. Use cases: block PII in answers,
filter harmful content, deny off-topic questions.

**Setup (one-time, in the AWS console):**
1. Bedrock console → **Guardrails** → **Create guardrail**.
2. Configure filters (content, topic denial, PII, grounding checks).
3. **Publish a version** (Guardrails need a published version to be called by API).
4. Note your **Guardrail ID** and **version number**.

**Wire it into your code via custom headers.** Add to `.claude/settings.local.json` for
Claude Code, or set the header directly in SDK calls:

```json
{
  "env": {
    "ANTHROPIC_CUSTOM_HEADERS": "X-Amzn-Bedrock-GuardrailIdentifier: <your-guardrail-id>\nX-Amzn-Bedrock-GuardrailVersion: 1"
  }
}
```

For **SDK calls**, pass the headers in the `invoke_model` / `InvokeModelCommand` request:

<details open>
<summary><strong>🐍 Python</strong></summary>

```python
resp = client.invoke_model_with_response_stream(
    modelId=os.environ["BEDROCK_MODEL_ID"],
    body=json.dumps(body),
    # Guardrail headers:
    guardrailIdentifier=os.environ.get("BEDROCK_GUARDRAIL_ID", ""),
    guardrailVersion=os.environ.get("BEDROCK_GUARDRAIL_VERSION", "DRAFT"),
)
```
</details>

<details>
<summary><strong>🟦 TypeScript</strong></summary>

```ts
const resp = await client.send(new InvokeModelWithResponseStreamCommand({
  modelId: process.env.BEDROCK_MODEL_ID,
  body: JSON.stringify(body),
  contentType: "application/json",
  // Guardrail params (Bedrock passes these as request headers internally):
  guardrailIdentifier: process.env.BEDROCK_GUARDRAIL_ID,
  guardrailVersion: process.env.BEDROCK_GUARDRAIL_VERSION ?? "DRAFT",
}));
```
</details>

<details>
<summary><strong>☕ Java</strong></summary>

```java
client.invokeModelWithResponseStream(
    InvokeModelWithResponseStreamRequest.builder()
        .modelId(System.getenv("BEDROCK_MODEL_ID"))
        .contentType("application/json")
        .body(SdkBytes.fromUtf8String(body.toString()))
        .guardrailIdentifier(System.getenv("BEDROCK_GUARDRAIL_ID"))
        .guardrailVersion(System.getenv().getOrDefault("BEDROCK_GUARDRAIL_VERSION", "DRAFT"))
        .build(),
    handler);
```
</details>

<details>
<summary><strong>🖥️ CLI</strong></summary>

```bash
aws bedrock-runtime invoke-model-with-response-stream \
  --region "$AWS_REGION" \
  --model-id "$BEDROCK_MODEL_ID" \
  --content-type application/json \
  --guardrail-identifier "$BEDROCK_GUARDRAIL_ID" \
  --guardrail-version "${BEDROCK_GUARDRAIL_VERSION:-DRAFT}" \
  --body "$(base64 < prompt.json)" /dev/stdout \
| jq -rj 'select(.chunk)|.chunk.bytes|@base64d|fromjson
          |select(.type=="content_block_delta")|.delta.text // empty'
```
</details>

> 💡 **Enable Cross-Region inference** on your Guardrail if you're using cross-region inference
> profiles (the `us.`-prefixed model IDs). Without it, the guardrail and the profile may land
> in different regions and the call will fail.

---

### 7.3 Service tiers — trade cost for latency

Bedrock offers three **service tiers** that let you choose how aggressively AWS routes your
requests:

| Tier | Behaviour | Best for |
| --- | --- | --- |
| `default` | Standard on-demand, shared capacity | Development, low-traffic |
| `flex` | More capacity headroom, slightly higher cost | Medium-traffic production |
| `priority` | Prioritised routing, lowest latency | Latency-sensitive, high-traffic |

```bash
export ANTHROPIC_BEDROCK_SERVICE_TIER=priority   # or: default, flex
```

Claude Code sends this as the `X-Amzn-Bedrock-Service-Tier` header on each request. For very
high, predictable throughput, **provisioned throughput** (a dedicated capacity unit via a
`ProvisionedModelArn`) is the next step — you'd replace `BEDROCK_MODEL_ID` with the ARN.

> ℹ️ Tier availability varies by model and region. `priority` may not be available for all
> models; fall back to `flex` if you get a `ValidationException` naming the tier.

---

### 7.4 Cost & quotas — what actually drives your bill

**Three numbers to watch:**

| Line item | What it is | How to control it |
| --- | --- | --- |
| **Input tokens** | Everything in the prompt (system + context + question) | Smaller chunks, fewer top-N, prompt caching |
| **Output tokens** | Claude's answer | `max_tokens` cap |
| **Cache write tokens** | Tokens written to the prompt cache (billed at ~1.25× normal) | Only cache what's reused often |

**Practical tips:**
- A 10-page PDF with our 500-char chunks generates ~100 chunks × ~100 tokens = ~10k tokens
  *available* to retrieve from. We send 3 chunks (~300 tokens of context) per query — cheap.
- Set an **AWS Budget** on the Bedrock service line to get email alerts before costs spike.
- Use a **dedicated AWS account** for Claude Code / Bedrock workloads — it isolates costs,
  makes IAM simpler, and keeps Claude traffic off your production account's quotas.

**Quotas** are measured in **tokens per minute (TPM)** per model per region. If you hit a
throttle (`ThrottlingException`), either:
- Implement **exponential backoff** (boto3's `botocore.config.Config(retries={"max_attempts": 5})` handles this automatically).
- Request a quota increase via **Service Quotas** in the AWS console.
- Spread load across regions using cross-region inference profiles (already baked in with `us.`-prefixed IDs).

---

### 7.5 Monitoring — know when things go wrong

**CloudWatch (automatic):** Bedrock publishes metrics to CloudWatch automatically — no setup
needed. Key ones to dashboard:

| Metric | What it tells you |
| --- | --- |
| `InvocationLatency` | P50/P99 latency per model |
| `InvocationThrottles` | How often you're hitting quota |
| `InvocationClientErrors` | 4xx errors (bad requests, auth failures) |
| `InputTokenCount` / `OutputTokenCount` | Token burn rate → cost proxy |

**Alarm to add on day 1:**
```bash
aws cloudwatch put-metric-alarm \
  --alarm-name bedrock-throttles \
  --namespace AWS/Bedrock \
  --metric-name InvocationThrottles \
  --statistic Sum --period 300 --threshold 5 \
  --comparison-operator GreaterThanThreshold \
  --evaluation-periods 1 \
  --alarm-actions arn:aws:sns:<region>:<account>:<your-sns-topic>
```

**For Claude Code specifically**, the
[Bedrock Monitoring Implementation guide](https://github.com/aws-solutions-library-samples/guidance-for-claude-code-with-amazon-bedrock/blob/main/assets/docs/MONITORING.md)
walks through a full CloudWatch dashboard for Claude Code usage across a team.

---

### Part 7 recap — the production checklist

- [ ] `ENABLE_PROMPT_CACHING_1H=1` for repeated-context workflows; verify cache hits in `usage`
- [ ] Create and publish a Guardrail; add `guardrailIdentifier` + `guardrailVersion` to calls
- [ ] Set `ANTHROPIC_BEDROCK_SERVICE_TIER` to match your latency/cost needs
- [ ] Add retry config (exponential backoff) for `ThrottlingException`
- [ ] Set a CloudWatch Budget + the throttle alarm from day 1
- [ ] Use a dedicated AWS account for isolation

---

## Part 8 — Publish to Medium & GitHub

### GitHub (this repo)
Push as-is — GitHub renders the `<details>` collapsibles, mermaid diagrams, badges, and callout
blockquotes natively.

```bash
git add . && git commit -m "Add Claude on Bedrock blog" && git push
```

### Medium
Medium does **not** render `<details>`, mermaid, or shields.io badges. Before importing:

- [ ] **Flatten collapsibles** — turn each `<details>` into a normal `### heading` + code block.
- [ ] **Replace mermaid** — export each diagram to a PNG and insert as an image.
- [ ] **Drop the badges** (or screenshot them).
- [ ] Use Medium's **Import a story** (paste the GitHub URL) or paste the rendered HTML, then
      re-check code-block language highlighting.
- [ ] Add a canonical link back to the GitHub version for SEO.

> 💡 Keep the GitHub Markdown as the **source of truth**; generate the Medium version from it so
> edits don't drift.

---

<sub>Built while learning from the Anthropic "Claude with Amazon Bedrock" course and the
[official Claude Code on Bedrock docs](https://code.claude.com/docs/en/amazon-bedrock).</sub>
