# Claude with Amazon Bedrock 🪨🤖

> A beginner-friendly, hands-on guide to running **Claude on Amazon Bedrock** — first by
> configuring the **Claude Code CLI** to use Bedrock, then by **building a real-world app**
> that calls Claude through the Bedrock Runtime SDK.

[![Made with Claude](https://img.shields.io/badge/Made%20with-Claude-d97757)](https://claude.com)
[![Amazon Bedrock](https://img.shields.io/badge/Amazon-Bedrock-FF9900?logo=amazonaws&logoColor=white)](https://aws.amazon.com/bedrock/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](#license)

---

## 📖 What's inside

| File | What it's for |
| --- | --- |
| **[SETUP.md](./SETUP.md)** | Step-by-step setup — exactly where to change what to get Claude Code running on Bedrock and the SDK examples working. **Start here.** |
| **[blog/claude-with-amazon-bedrock.md](./blog/claude-with-amazon-bedrock.md)** | The full blog post (GitHub-flavored Markdown), ready to publish. |
| **[blog/OUTLINE.md](./blog/OUTLINE.md)** | The section-by-section plan and drafting status. |
| **[examples/](./examples/)** | Copy-pasteable code for every snippet in the blog — Python, TypeScript, Java, and CLI. |

## 🚀 Quick start

```bash
# 1. Read the setup guide
open SETUP.md           # macOS  (use `xdg-open` on Linux, `start` on Windows)

# 2. Enable Bedrock for Claude Code, then verify
export CLAUDE_CODE_USE_BEDROCK=1
export AWS_REGION=us-east-1
claude            # then run /status — it should show "Amazon Bedrock"
```

## 🗺️ The journey

```mermaid
flowchart LR
    A[AWS account<br/>+ model access] --> B[IAM policy<br/>+ credentials]
    B --> C[Claude Code CLI<br/>on Bedrock]
    C --> D[First call<br/>via SDK]
    D --> E[Real-world app]
    E --> F[Publish to<br/>Medium + GitHub]
```

## 📝 Publishing

This blog is written to render well on **GitHub** (collapsible sections, mermaid diagrams,
badges) and to be adaptable for **Medium**. See the *"Publishing this blog"* section at the
end of [the blog](./blog/claude-with-amazon-bedrock.md) for the export checklist.

## License

MIT — see notes in this README. Code samples are provided as-is for learning.
