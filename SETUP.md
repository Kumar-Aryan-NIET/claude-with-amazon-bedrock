# Setup Guide — Claude Code on Amazon Bedrock + the SDK examples

This guide tells you **exactly where to make what changes** to get everything in this repo
working. Follow it top to bottom the first time. It has two tracks:

- **Track A — Claude Code CLI on Bedrock** (Steps 1–7): run the `claude` tool through Bedrock.
- **Track B — SDK examples** (Step 8): run the Python / TypeScript / Java / CLI samples.

> ℹ️ **Grounded in:** https://code.claude.com/docs/en/amazon-bedrock — exact variable names and
> model IDs are taken from there. Model IDs change over time; verify against your account with
> `aws bedrock list-inference-profiles --region <your-region>`.

---

## 0. Repository layout (orient yourself first)

```
.
├── .claude/
│   ├── settings.json          # ← committed project settings (Track A, Step 6)
│   └── settings.local.json    # ← YOUR machine's env block; GITIGNORED (create in Step 6)
├── .env                       # ← YOUR AWS creds for SDK examples; GITIGNORED (Step 8)
├── SETUP.md                   # ← you are here
├── blog/
└── examples/{python,typescript,java,cli}/
```

**Two places hold configuration, and they serve different tools:**

| File | Used by | Commit it? |
| --- | --- | --- |
| `.claude/settings.json` | Claude Code CLI (shared, safe defaults) | ✅ yes |
| `.claude/settings.local.json` | Claude Code CLI (your machine, may hold profile names) | ❌ no (gitignored) |
| `.env` | The SDK examples in `examples/` | ❌ no (gitignored) |

---

## Track A — Claude Code CLI on Bedrock

### 1. Enable Anthropic models in your AWS account (once per account)

First-time users must submit a use-case form before any Claude model can be invoked.

1. Open the **[Amazon Bedrock console](https://console.aws.amazon.com/bedrock/)**.
2. Go to **Model catalog** → pick an Anthropic model (e.g. *Claude Sonnet 4.6*).
3. Complete the **use case form**. Access is granted **immediately** after submission.

> 🏢 **AWS Organizations:** submit once from the management account via the
> `PutUseCaseForModelAccess` API (needs the `bedrock:PutUseCaseForModelAccess` permission).
> Approval cascades to child accounts.

### 2. Create the IAM policy

Create an IAM policy with the permissions Claude Code needs, and attach it to the user/role
you'll authenticate as. In the IAM console: **Policies → Create policy → JSON**, paste:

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
    },
    {
      "Sid": "AllowMarketplaceSubscription",
      "Effect": "Allow",
      "Action": ["aws-marketplace:ViewSubscriptions", "aws-marketplace:Subscribe"],
      "Resource": "*",
      "Condition": { "StringEquals": { "aws:CalledViaLast": "bedrock.amazonaws.com" } }
    }
  ]
}
```

> 🔒 `bedrock:GetInferenceProfile` lets Claude Code resolve application-inference-profile ARNs
> without an extra round-trip. For tighter security, narrow `Resource` to specific ARNs.

### 3. Configure AWS credentials (pick ONE)

Claude Code uses the **default AWS SDK credential chain**. Choose the option that fits you:

| Option | When to use | Command |
| --- | --- | --- |
| **A. AWS CLI** | Long-lived IAM user on your laptop | `aws configure` |
| **B. Access keys (env)** | CI / scripts | `export AWS_ACCESS_KEY_ID=… AWS_SECRET_ACCESS_KEY=… AWS_SESSION_TOKEN=…` |
| **C. SSO profile** | Corporate SSO | `aws sso login --profile <name>` then `export AWS_PROFILE=<name>` |
| **D. Console login** | Federated console creds | `aws login` |
| **E. Bedrock API key** | Simplest, no full AWS creds | `export AWS_BEARER_TOKEN_BEDROCK=<key>` |

### 4. Install Claude Code (if you haven't)

```bash
# npm
npm install -g @anthropic-ai/claude-code
# or native installer (macOS/Linux)
curl -fsSL https://claude.com/install.sh | bash

claude --version        # confirm v2.1.94+ for startup model checks / Mantle
```

### 5. Connect Claude Code to Bedrock — the EASY way (wizard)

```bash
claude
```

At the login prompt choose **3rd-party platform → Amazon Bedrock**. The wizard:
detects AWS profiles in `~/.aws`, picks up your region, verifies which Claude models you can
invoke, lets you **pin** them, and writes the result to the **`env` block of your user
settings file** automatically. Re-run anytime with **`/setup-bedrock`**.

> ✅ If the wizard works, you can skip Step 6's manual env vars. Go to **Step 7 (verify)**.

### 6. Connect Claude Code to Bedrock — the MANUAL way (env vars)

Use this for CI, scripted rollouts, or if you prefer explicit config.

**6a. Where to put the variables.** Two choices:

- **Shell** (quick, per-session) — add to `~/.zshrc` / `~/.bashrc`:
- **Project settings** (recommended for this repo) — edit `.claude/settings.local.json` so the
  values don't leak to other processes and aren't committed.

**6b. Edit `.claude/settings.local.json`** (create it — it's gitignored). This repo already has
`.claude/settings.json` for the plugin; the `local` file adds your private Bedrock env:

```json
{
  "awsAuthRefresh": "aws sso login --profile myprofile",
  "env": {
    "CLAUDE_CODE_USE_BEDROCK": "1",
    "AWS_REGION": "us-east-1",
    "AWS_PROFILE": "myprofile",
    "ANTHROPIC_DEFAULT_OPUS_MODEL": "us.anthropic.claude-opus-4-8",
    "ANTHROPIC_DEFAULT_SONNET_MODEL": "us.anthropic.claude-sonnet-4-6",
    "ANTHROPIC_DEFAULT_HAIKU_MODEL": "us.anthropic.claude-haiku-4-5-20251001-v1:0"
  }
}
```

Equivalent shell form (Option for `~/.zshrc`):

```bash
export CLAUDE_CODE_USE_BEDROCK=1
export AWS_REGION=us-east-1            # REQUIRED — Claude Code does NOT read region from ~/.aws/config
# Optional small/fast-model region override (needs a HAIKU model pinned to take effect):
# export ANTHROPIC_SMALL_FAST_MODEL_AWS_REGION=us-west-2
```

> ⚠️ **Two gotchas:**
> 1. `AWS_REGION` is **required** and is **not** read from `~/.aws/config`.
> 2. `/logout` is unavailable on Bedrock — auth is handled by AWS credentials.

**6c. Pin model versions** (the three `ANTHROPIC_DEFAULT_*_MODEL` lines above). Pinning matters
on teams: without it, `opus`/`sonnet` aliases resolve to the latest version, which may not yet
be enabled in your account. Defaults when unset:

| Model type | Default |
| --- | --- |
| Primary | `us.anthropic.claude-sonnet-4-5-20250929-v1:0` |
| Small/fast | same as primary (Haiku may not be enabled everywhere) |

> 🧠 **1M-token context:** Opus 4.6+ and Sonnet 4.6 support it on Bedrock. Append `[1m]` to a
> pinned model ID, or let the wizard offer the 1M option.

### 7. Verify

```bash
claude          # start it
/status         # provider line should read: Amazon Bedrock
```

If not, jump to **[Troubleshooting](#troubleshooting)**.

---

## Track B — Run the SDK examples (`examples/`)

The blog's app code calls Claude through the **Bedrock Runtime Invoke API** directly (not via
the `claude` CLI). These need their own credentials.

### 8. Create `.env` (gitignored) at the repo root

```dotenv
AWS_REGION=us-east-1
# Use ONE auth method, matching Step 3:
AWS_PROFILE=myprofile
# --- or ---
# AWS_ACCESS_KEY_ID=...
# AWS_SECRET_ACCESS_KEY=...
# AWS_SESSION_TOKEN=...

# Model used by the examples (cross-region inference profile ID):
BEDROCK_MODEL_ID=us.anthropic.claude-sonnet-4-6
```

Then follow the per-language README inside each folder:

| Language | Folder | Install | Run |
| --- | --- | --- | --- |
| Python | `examples/python/` | `pip install -r requirements.txt` | `python hello_claude.py` |
| TypeScript | `examples/typescript/` | `npm install` | `npm start` |
| Java | `examples/java/` | `mvn package` | `mvn exec:java` |
| CLI | `examples/cli/` | (aws cli only) | `bash hello_claude.sh` |

---

## Troubleshooting

| Symptom | Fix |
| --- | --- |
| `/status` doesn't show Bedrock | `CLAUDE_CODE_USE_BEDROCK` not reaching the process — export it in the shell that launched `claude`, or set it in `.claude/settings.local.json`'s `env` block. |
| "on-demand throughput isn't supported" | Use an **inference profile ID** (the `us.`-prefixed form), not a plain model ID. |
| Region / model-not-found errors | `aws bedrock list-inference-profiles --region <region>` to see what's available; or `export AWS_REGION=us-east-1`. |
| SSO opens browser tabs in a loop | Remove `awsAuthRefresh` from settings (VPN/TLS proxies break the SSO flow); run `aws sso login` manually before `claude`. |
| Prompt-cache token counts stay 0 | Caching may be unavailable in your region — check Bedrock's supported-regions list. |

**More:** [Bedrock pricing](https://aws.amazon.com/bedrock/pricing/) ·
[Token burndown & quotas](https://docs.aws.amazon.com/bedrock/latest/userguide/quotas-token-burndown.html) ·
[Official setup doc](https://code.claude.com/docs/en/amazon-bedrock)
