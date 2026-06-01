# Examples

Copy-pasteable code for every snippet in the blog. Each calls Claude through the **Amazon
Bedrock Runtime Invoke API** using the Anthropic Messages body shape:

```json
{ "anthropic_version": "bedrock-2023-05-31", "max_tokens": 512, "messages": [ … ] }
```

All four read `AWS_REGION` and `BEDROCK_MODEL_ID` from the environment (see the repo-root
`.env`, set up in [SETUP.md](../SETUP.md) Step 8) and resolve AWS credentials from the standard
AWS credential chain.

| Language | Setup | Run |
| --- | --- | --- |
| **Python** (`python/`) | `pip install -r requirements.txt` | `python hello_claude.py` |
| **TypeScript** (`typescript/`) | `npm install` | `npm start` |
| **Java** (`java/`) | `mvn package` | `mvn exec:java` |
| **CLI** (`cli/`) | needs `aws` + `jq` | `bash hello_claude.sh` |

> 💡 `hello_claude` is the "first call" from Part 5 of the blog. Later parts (the real-world
> app) are co-authored interactively and will land here as they're written.
