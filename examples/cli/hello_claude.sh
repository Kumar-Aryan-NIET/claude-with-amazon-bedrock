#!/usr/bin/env bash
# Hello Claude — minimal Bedrock Runtime call via the AWS CLI.
# Run:  bash hello_claude.sh
set -euo pipefail

REGION="${AWS_REGION:-us-east-1}"
MODEL_ID="${BEDROCK_MODEL_ID:-us.anthropic.claude-sonnet-4-6}"

BODY=$(cat <<'JSON'
{
  "anthropic_version": "bedrock-2023-05-31",
  "max_tokens": 512,
  "messages": [{ "role": "user", "content": "In one sentence, what is Amazon Bedrock?" }]
}
JSON
)

aws bedrock-runtime invoke-model \
  --region "$REGION" \
  --model-id "$MODEL_ID" \
  --content-type application/json \
  --body "$(echo "$BODY" | base64)" \
  /dev/stdout | jq -r '.content[0].text'
