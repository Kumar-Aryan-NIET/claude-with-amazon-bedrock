package com.example;

import software.amazon.awssdk.core.SdkBytes;
import software.amazon.awssdk.regions.Region;
import software.amazon.awssdk.services.bedrockruntime.BedrockRuntimeClient;
import software.amazon.awssdk.services.bedrockruntime.model.InvokeModelRequest;
import software.amazon.awssdk.services.bedrockruntime.model.InvokeModelResponse;

import org.json.JSONArray;
import org.json.JSONObject;

/**
 * Hello Claude — minimal Bedrock Runtime call in Java (AWS SDK v2).
 * Run:  mvn package && mvn exec:java
 */
public class HelloClaude {
    public static void main(String[] args) {
        String region = System.getenv().getOrDefault("AWS_REGION", "us-east-1");
        String modelId = System.getenv()
                .getOrDefault("BEDROCK_MODEL_ID", "us.anthropic.claude-sonnet-4-6");

        JSONObject body = new JSONObject()
                .put("anthropic_version", "bedrock-2023-05-31") // required by Invoke API
                .put("max_tokens", 512)
                .put("messages", new JSONArray()
                        .put(new JSONObject()
                                .put("role", "user")
                                .put("content", "In one sentence, what is Amazon Bedrock?")));

        try (BedrockRuntimeClient client = BedrockRuntimeClient.builder()
                .region(Region.of(region))
                .build()) {

            InvokeModelResponse resp = client.invokeModel(InvokeModelRequest.builder()
                    .modelId(modelId)
                    .contentType("application/json")
                    .body(SdkBytes.fromUtf8String(body.toString()))
                    .build());

            JSONObject payload = new JSONObject(resp.body().asUtf8String());
            System.out.println(payload.getJSONArray("content").getJSONObject(0).getString("text"));
        }
    }
}
