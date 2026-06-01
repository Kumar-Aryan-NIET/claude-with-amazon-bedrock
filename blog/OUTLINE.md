# Blog outline & drafting status

**Title:** Claude with Amazon Bedrock: From Zero to a Real-World App
**Audience:** Developers, beginner-friendly · **Render targets:** GitHub + Medium
**Code in:** Python · TypeScript · Java · CLI (shown side-by-side via collapsible blocks)

| # | Part | Status | Notes |
| --- | --- | --- | --- |
| 0 | Hook + what you'll build | ✅ drafted | sets the journey |
| 1 | Why Claude *on Bedrock*? | ✅ drafted | data-in-your-AWS, IAM, billing, no extra vendor |
| 2 | Core concepts & architecture | ✅ drafted | Bedrock, foundation models, inference profiles, model IDs, Invoke vs Converse |
| 3 | AWS prerequisites | ✅ drafted | model access form, IAM, credentials |
| 4 | Set up Claude Code CLI on Bedrock | ✅ drafted | wizard + manual env, pinning, /status |
| 5 | Your first call via the SDK | ✅ drafted | hello_claude in all 4 languages |
| 6 | Build a real-world app: **PDF Q&A (RAG-lite)** | ⏳ **interactive, step-by-step** | stages: architecture → extract → chunk → retrieve → prompt → call → parse → polish |
| 7 | Production concerns | ✅ drafted | caching, guardrails, service tiers, cost/quotas, CloudWatch monitoring |
| 8 | Publish to Medium + GitHub | ✅ drafted | export checklist |

## Co-authoring protocol for Part 6+
The author (you) tells Claude the real-world use case and your current understanding; Claude
drafts the section in all four languages, flags any misconceptions, and iterates. Candidate use
cases to pick from: support-ticket classifier · document summarizer · PDF Q&A (RAG-lite) ·
code reviewer · structured-data extractor.
