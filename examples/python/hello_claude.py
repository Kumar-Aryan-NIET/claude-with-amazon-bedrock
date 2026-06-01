"""Hello Claude — minimal Bedrock Runtime call in Python (boto3).

Run:  pip install -r requirements.txt  &&  python hello_claude.py
Reads AWS_REGION / credentials from the standard AWS chain (.env or ~/.aws).
"""
import json
import os

import boto3

REGION = os.environ.get("AWS_REGION", "us-east-1")
MODEL_ID = os.environ.get("BEDROCK_MODEL_ID", "us.anthropic.claude-sonnet-4-6")

client = boto3.client("bedrock-runtime", region_name=REGION)

body = {
    "anthropic_version": "bedrock-2023-05-31",  # required by Bedrock's Invoke API
    "max_tokens": 512,
    "messages": [
        {"role": "user", "content": "In one sentence, what is Amazon Bedrock?"}
    ],
}

resp = client.invoke_model(modelId=MODEL_ID, body=json.dumps(body))
payload = json.loads(resp["body"].read())

# Anthropic responses return a list of content blocks; print the text blocks.
print(payload["content"][0]["text"])
