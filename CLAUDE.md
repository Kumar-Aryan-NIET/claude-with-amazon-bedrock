# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repository is

This is a **content/blog project**, not a deployable application. Its deliverable is a
beginner-friendly, hands-on blog — *"Claude with Amazon Bedrock"* — published to **Medium**
and **GitHub**. The runnable code under `examples/` exists to support the blog's tutorial and
to be copy-pasteable by readers; it is illustrative, not a product.

The blog tells one journey in two halves:
1. **Configure the Claude Code CLI to run on Amazon Bedrock** (env vars, IAM, model pinning).
2. **Build a small real-world app** that calls Claude through the Bedrock Runtime SDK.

Source material the content is grounded in:
- Anthropic Skilljar course "Claude with Amazon Bedrock" (anthropic.skilljar.com)
- Official docs: https://code.claude.com/docs/en/amazon-bedrock

## Repository layout

```
.
├── SETUP.md                 # Step-by-step "where to change what" setup guide (start here)
├── README.md                # GitHub landing page
├── blog/
│   ├── claude-with-amazon-bedrock.md   # The blog (GitHub-flavored Markdown)
│   ├── OUTLINE.md           # Section-by-section plan + drafting status
│   └── assets/              # Diagrams/images referenced by the blog
└── examples/                # Runnable, copy-pasteable code for each blog code block
    ├── python/              # boto3 bedrock-runtime
    ├── typescript/          # @aws-sdk/client-bedrock-runtime
    ├── java/                # software.amazon.awssdk:bedrockruntime
    └── cli/                 # aws bedrock-runtime + claude CLI snippets
```

## Working agreement (how to collaborate here)

- **Build the blog interactively.** The setup-focused sections (Parts 1–4) are grounded in the
  official docs and can be drafted directly. The real-world app sections (Parts 5+) are
  co-authored: ask the user for their understanding and target use case, then weave it in and
  correct misconceptions rather than inventing the use case.
- **Multi-language parity.** Every app-level code example should be shown in Python, TypeScript,
  Java, and CLI/shell. Use collapsible `<details>` blocks so the rendered blog stays readable.
- **Two render targets.** GitHub renders `<details>`, mermaid, and callout blockquotes; Medium
  does not. When a section relies on GitHub-only features, keep a Medium-friendly fallback in
  mind (flatten collapsibles, replace mermaid with an image).

## Accuracy rules (Bedrock specifics that are easy to get wrong)

- `CLAUDE_CODE_USE_BEDROCK=1` and `AWS_REGION` are **both required**; Claude Code does **not**
  read the region from `~/.aws/config`.
- Bedrock model IDs use **cross-region inference profile** form with a `us.` prefix, e.g.
  `us.anthropic.claude-sonnet-4-6`. Plain on-demand IDs may fail with "on-demand throughput
  isn't supported" — use an inference profile ID.
- Claude Code on Bedrock uses the **Invoke API**, not the Converse API.
- Never commit AWS credentials. Real secrets go in `.env` or `.claude/settings.local.json`
  (both gitignored), never in `blog/` or tracked `examples/`.

## Verifying setup claims before publishing

Before stating that a setup step works, confirm against the live doc when possible:
`aws bedrock list-inference-profiles --region <region>` lists models actually available in an
account/region; `/status` inside Claude Code shows the active provider (`Amazon Bedrock`).