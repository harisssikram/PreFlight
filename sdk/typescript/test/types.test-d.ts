import { describe, it, expectTypeOf } from "vitest";
import type {
  TextContentPart,
  ImageContentPart,
  ContentPart,
  ToolCall,
  SystemMessage,
  UserMessage,
  AssistantMessage,
  ToolMessage,
  OpenAIMessage,
  CompressOptions,
  CompressResult,
  PreflightClientOptions,
  PreflightClientInterface,
  ProxyCompressResponse,
  ProxyErrorResponse,
  ProviderOptions,
  ReasoningContentPart,
  PassthroughContentPart,
} from "../src/types.js";
import type { CompressRequestConfig } from "../src/types/config.js";
import {
  PreflightError,
  PreflightConnectionError,
  PreflightAuthError,
  PreflightCompressError,
} from "../src/types.js";

describe("Message types", () => {
  it("TextContentPart has correct shape", () => {
    expectTypeOf<TextContentPart>().toMatchTypeOf<{ type: "text"; text: string }>();
  });

  it("ImageContentPart has correct shape", () => {
    expectTypeOf<ImageContentPart>().toHaveProperty("type");
    expectTypeOf<ImageContentPart>().toHaveProperty("image_url");
    expectTypeOf<ImageContentPart["image_url"]>().toHaveProperty("url");
    expectTypeOf<ImageContentPart["image_url"]["detail"]>().toEqualTypeOf<
      "auto" | "low" | "high" | undefined
    >();
  });

  it("ContentPart is union of Text and Image", () => {
    expectTypeOf<TextContentPart>().toMatchTypeOf<ContentPart>();
    expectTypeOf<ImageContentPart>().toMatchTypeOf<ContentPart>();
  });

  it("ToolCall has correct shape", () => {
    expectTypeOf<ToolCall>().toHaveProperty("id");
    expectTypeOf<ToolCall>().toHaveProperty("type");
    expectTypeOf<ToolCall>().toHaveProperty("function");
    expectTypeOf<ToolCall["type"]>().toEqualTypeOf<"function">();
    expectTypeOf<ToolCall["function"]>().toEqualTypeOf<{
      name: string;
      arguments: string;
    }>();
  });

  it("SystemMessage has role system and string content", () => {
    expectTypeOf<SystemMessage["role"]>().toEqualTypeOf<"system">();
    expectTypeOf<SystemMessage["content"]>().toBeString();
  });

  it("UserMessage content can be string or ContentPart[]", () => {
    expectTypeOf<UserMessage["role"]>().toEqualTypeOf<"user">();
    expectTypeOf<UserMessage["content"]>().toEqualTypeOf<
      string | ContentPart[]
    >();
  });

  it("AssistantMessage content can be a string, content parts, or null", () => {
    expectTypeOf<AssistantMessage["role"]>().toEqualTypeOf<"assistant">();
    expectTypeOf<AssistantMessage["content"]>().toEqualTypeOf<string | ContentPart[] | null>();
  });

  it("AssistantMessage tool_calls is optional", () => {
    expectTypeOf<AssistantMessage["tool_calls"]>().toEqualTypeOf<
      ToolCall[] | undefined
    >();
  });

  it("ToolMessage has tool_call_id", () => {
    expectTypeOf<ToolMessage["role"]>().toEqualTypeOf<"tool">();
    expectTypeOf<ToolMessage>().toHaveProperty("tool_call_id");
    expectTypeOf<ToolMessage["tool_call_id"]>().toBeString();
  });

  it("OpenAIMessage is union of all message types", () => {
    expectTypeOf<SystemMessage>().toMatchTypeOf<OpenAIMessage>();
    expectTypeOf<UserMessage>().toMatchTypeOf<OpenAIMessage>();
    expectTypeOf<AssistantMessage>().toMatchTypeOf<OpenAIMessage>();
    expectTypeOf<ToolMessage>().toMatchTypeOf<OpenAIMessage>();
  });
});

describe("CompressOptions", () => {
  it("all fields are optional", () => {
    expectTypeOf<CompressOptions>().toMatchTypeOf<{}>();
  });

  it("has expected optional fields", () => {
    expectTypeOf<CompressOptions["model"]>().toEqualTypeOf<
      string | undefined
    >();
    expectTypeOf<CompressOptions["baseUrl"]>().toEqualTypeOf<
      string | undefined
    >();
    expectTypeOf<CompressOptions["apiKey"]>().toEqualTypeOf<
      string | undefined
    >();
    expectTypeOf<CompressOptions["timeout"]>().toEqualTypeOf<
      number | undefined
    >();
    expectTypeOf<CompressOptions["fallback"]>().toEqualTypeOf<
      boolean | undefined
    >();
    expectTypeOf<CompressOptions["retries"]>().toEqualTypeOf<
      number | undefined
    >();
    expectTypeOf<CompressOptions["client"]>().toEqualTypeOf<
      PreflightClientInterface | undefined
    >();
  });
});

describe("CompressResult", () => {
  it("has all required fields with correct types", () => {
    expectTypeOf<CompressResult>().toHaveProperty("messages");
    // Intentionally `any[]`: the universal compress() returns messages in the
    // input format (via fromOpenAI), so this field is not OpenAI-shaped in
    // general — asserting OpenAIMessage[] would misrepresent non-OpenAI results.
    expectTypeOf<CompressResult["messages"]>().toEqualTypeOf<any[]>();
    expectTypeOf<CompressResult["tokensBefore"]>().toBeNumber();
    expectTypeOf<CompressResult["tokensAfter"]>().toBeNumber();
    expectTypeOf<CompressResult["tokensSaved"]>().toBeNumber();
    expectTypeOf<CompressResult["compressionRatio"]>().toBeNumber();
    expectTypeOf<CompressResult["transformsApplied"]>().toEqualTypeOf<
      string[]
    >();
    expectTypeOf<CompressResult["ccrHashes"]>().toEqualTypeOf<string[]>();
    expectTypeOf<CompressResult["compressed"]>().toBeBoolean();
  });
});

describe("PreflightClientOptions", () => {
  it("all fields are optional", () => {
    expectTypeOf<PreflightClientOptions>().toMatchTypeOf<{}>();
  });

  it("has expected optional fields", () => {
    expectTypeOf<PreflightClientOptions["baseUrl"]>().toEqualTypeOf<
      string | undefined
    >();
    expectTypeOf<PreflightClientOptions["apiKey"]>().toEqualTypeOf<
      string | undefined
    >();
    expectTypeOf<PreflightClientOptions["timeout"]>().toEqualTypeOf<
      number | undefined
    >();
    expectTypeOf<PreflightClientOptions["fallback"]>().toEqualTypeOf<
      boolean | undefined
    >();
    expectTypeOf<PreflightClientOptions["retries"]>().toEqualTypeOf<
      number | undefined
    >();
  });
});

describe("PreflightClientInterface", () => {
  it("has compress method", () => {
    expectTypeOf<PreflightClientInterface>().toHaveProperty("compress");
  });

  it("compress returns Promise<CompressResult>", () => {
    expectTypeOf<PreflightClientInterface["compress"]>().returns.toEqualTypeOf<
      Promise<CompressResult>
    >();
  });

  it("compress accepts messages and optional options", () => {
    expectTypeOf<PreflightClientInterface["compress"]>().parameters.toEqualTypeOf<
      [
        OpenAIMessage[],
        ({ model?: string; tokenBudget?: number; config?: CompressRequestConfig } | undefined)?,
      ]
    >();
  });
});

describe("Error classes", () => {
  it("PreflightError extends Error", () => {
    expectTypeOf<PreflightError>().toMatchTypeOf<Error>();
  });

  it("PreflightConnectionError extends PreflightError", () => {
    expectTypeOf<PreflightConnectionError>().toMatchTypeOf<PreflightError>();
  });

  it("PreflightAuthError extends PreflightError", () => {
    expectTypeOf<PreflightAuthError>().toMatchTypeOf<PreflightError>();
  });

  it("PreflightCompressError extends PreflightError", () => {
    expectTypeOf<PreflightCompressError>().toMatchTypeOf<PreflightError>();
  });

  it("PreflightCompressError has statusCode and errorType", () => {
    expectTypeOf<PreflightCompressError>().toHaveProperty("statusCode");
    expectTypeOf<PreflightCompressError["statusCode"]>().toBeNumber();
    expectTypeOf<PreflightCompressError>().toHaveProperty("errorType");
    expectTypeOf<PreflightCompressError["errorType"]>().toBeString();
  });

  it("error classes are constructable", () => {
    const err = new PreflightError("test");
    expectTypeOf(err).toMatchTypeOf<Error>();

    const connErr = new PreflightConnectionError("test");
    expectTypeOf(connErr).toMatchTypeOf<PreflightError>();

    const authErr = new PreflightAuthError("test");
    expectTypeOf(authErr).toMatchTypeOf<PreflightError>();

    const compressErr = new PreflightCompressError(500, "server_error", "test");
    expectTypeOf(compressErr).toMatchTypeOf<PreflightError>();
    expectTypeOf(compressErr.statusCode).toBeNumber();
    expectTypeOf(compressErr.errorType).toBeString();
  });
});

describe("Proxy response types (internal)", () => {
  it("ProxyCompressResponse uses snake_case", () => {
    expectTypeOf<ProxyCompressResponse>().toHaveProperty("tokens_before");
    expectTypeOf<ProxyCompressResponse>().toHaveProperty("tokens_after");
    expectTypeOf<ProxyCompressResponse>().toHaveProperty("tokens_saved");
    expectTypeOf<ProxyCompressResponse>().toHaveProperty("compression_ratio");
    expectTypeOf<ProxyCompressResponse>().toHaveProperty("transforms_applied");
    expectTypeOf<ProxyCompressResponse>().toHaveProperty("ccr_hashes");
    expectTypeOf<ProxyCompressResponse>().toHaveProperty("messages");
    expectTypeOf<ProxyCompressResponse["tokens_before"]>().toBeNumber();
    expectTypeOf<ProxyCompressResponse["messages"]>().toEqualTypeOf<
      OpenAIMessage[]
    >();
  });

  it("ProxyErrorResponse has error with type and message", () => {
    expectTypeOf<ProxyErrorResponse>().toHaveProperty("error");
    expectTypeOf<ProxyErrorResponse["error"]>().toEqualTypeOf<{
      type: string;
      message: string;
    }>();
  });
});

describe("Provider carriers (Vercel reasoning state)", () => {
  it("ProviderOptions is a two-level record", () => {
    expectTypeOf<ProviderOptions>().toEqualTypeOf<Record<string, Record<string, unknown>>>();
  });

  it("TextContentPart carries optional providerOptions", () => {
    expectTypeOf<TextContentPart["providerOptions"]>().toEqualTypeOf<ProviderOptions | undefined>();
  });

  it("ReasoningContentPart is a ContentPart", () => {
    expectTypeOf<ReasoningContentPart["type"]>().toEqualTypeOf<"reasoning">();
    expectTypeOf<ReasoningContentPart["text"]>().toBeString();
    expectTypeOf<ReasoningContentPart>().toMatchTypeOf<ContentPart>();
  });

  it("PassthroughContentPart is a ContentPart with literal types", () => {
    expectTypeOf<PassthroughContentPart["type"]>().toEqualTypeOf<"reasoning-file" | "custom" | "tool-result" | "tool-approval-request">();
    expectTypeOf<PassthroughContentPart>().toMatchTypeOf<ContentPart>();
  });

  it("ToolCall carries optional providerOptions and providerExecuted", () => {
    expectTypeOf<ToolCall["providerOptions"]>().toEqualTypeOf<ProviderOptions | undefined>();
    expectTypeOf<ToolCall["providerExecuted"]>().toEqualTypeOf<boolean | undefined>();
  });

  it("every message type carries optional providerOptions", () => {
    expectTypeOf<SystemMessage["providerOptions"]>().toEqualTypeOf<ProviderOptions | undefined>();
    expectTypeOf<UserMessage["providerOptions"]>().toEqualTypeOf<ProviderOptions | undefined>();
    expectTypeOf<AssistantMessage["providerOptions"]>().toEqualTypeOf<ProviderOptions | undefined>();
    expectTypeOf<ToolMessage["providerOptions"]>().toEqualTypeOf<ProviderOptions | undefined>();
  });
});
