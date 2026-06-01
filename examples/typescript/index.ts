// Hello Claude — minimal Bedrock Runtime call in TypeScript (AWS SDK v3).
// Run:  npm install && npm start
import {
  BedrockRuntimeClient,
  InvokeModelCommand,
} from "@aws-sdk/client-bedrock-runtime";

const REGION = process.env.AWS_REGION ?? "us-east-1";
const MODEL_ID =
  process.env.BEDROCK_MODEL_ID ?? "us.anthropic.claude-sonnet-4-6";

const client = new BedrockRuntimeClient({ region: REGION });

const body = {
  anthropic_version: "bedrock-2023-05-31", // required by Bedrock's Invoke API
  max_tokens: 512,
  messages: [{ role: "user", content: "In one sentence, what is Amazon Bedrock?" }],
};

const resp = await client.send(
  new InvokeModelCommand({
    modelId: MODEL_ID,
    body: JSON.stringify(body),
    contentType: "application/json",
  }),
);

const payload = JSON.parse(new TextDecoder().decode(resp.body));
console.log(payload.content[0].text);
