/**
 * Tests for error hierarchy — matches Python test_exceptions.py patterns.
 */
import { describe, it, expect } from "vitest";
import {
  PreflightError,
  PreflightConnectionError,
  PreflightAuthError,
  PreflightCompressError,
  ConfigurationError,
  ProviderError,
  StorageError,
  TokenizationError,
  CacheError,
  ValidationError,
  TransformError,
  mapProxyError,
} from "../src/errors.js";

describe("PreflightError", () => {
  it("has correct name and message", () => {
    const err = new PreflightError("test error");
    expect(err.name).toBe("PreflightError");
    expect(err.message).toBe("test error");
    expect(err).toBeInstanceOf(Error);
  });

  it("supports details", () => {
    const err = new PreflightError("test", { key: "value" });
    expect(err.details).toEqual({ key: "value" });
  });

  it("details are optional", () => {
    const err = new PreflightError("test");
    expect(err.details).toBeUndefined();
  });
});

describe("PreflightConnectionError", () => {
  it("inherits from PreflightError", () => {
    const err = new PreflightConnectionError("connection failed");
    expect(err).toBeInstanceOf(PreflightError);
    expect(err).toBeInstanceOf(Error);
    expect(err.name).toBe("PreflightConnectionError");
  });
});

describe("PreflightAuthError", () => {
  it("inherits from PreflightError", () => {
    const err = new PreflightAuthError("unauthorized");
    expect(err).toBeInstanceOf(PreflightError);
    expect(err.name).toBe("PreflightAuthError");
  });
});

describe("PreflightCompressError", () => {
  it("includes statusCode and errorType", () => {
    const err = new PreflightCompressError(500, "compression_error", "failed");
    expect(err).toBeInstanceOf(PreflightError);
    expect(err.name).toBe("PreflightCompressError");
    expect(err.statusCode).toBe(500);
    expect(err.errorType).toBe("compression_error");
    expect(err.message).toBe("failed");
  });
});

describe("ConfigurationError", () => {
  it("inherits from PreflightError", () => {
    const err = new ConfigurationError("bad config");
    expect(err).toBeInstanceOf(PreflightError);
    expect(err.name).toBe("ConfigurationError");
  });
});

describe("ProviderError", () => {
  it("inherits from PreflightError", () => {
    const err = new ProviderError("provider failed");
    expect(err).toBeInstanceOf(PreflightError);
    expect(err.name).toBe("ProviderError");
  });
});

describe("StorageError", () => {
  it("inherits from PreflightError", () => {
    const err = new StorageError("db error");
    expect(err).toBeInstanceOf(PreflightError);
    expect(err.name).toBe("StorageError");
  });
});

describe("TokenizationError", () => {
  it("inherits from PreflightError", () => {
    const err = new TokenizationError("token count failed");
    expect(err).toBeInstanceOf(PreflightError);
    expect(err.name).toBe("TokenizationError");
  });
});

describe("CacheError", () => {
  it("inherits from PreflightError", () => {
    const err = new CacheError("cache miss");
    expect(err).toBeInstanceOf(PreflightError);
    expect(err.name).toBe("CacheError");
  });
});

describe("ValidationError", () => {
  it("inherits from PreflightError", () => {
    const err = new ValidationError("invalid setup");
    expect(err).toBeInstanceOf(PreflightError);
    expect(err.name).toBe("ValidationError");
  });
});

describe("TransformError", () => {
  it("inherits from PreflightError", () => {
    const err = new TransformError("transform failed");
    expect(err).toBeInstanceOf(PreflightError);
    expect(err.name).toBe("TransformError");
  });
});

describe("mapProxyError", () => {
  it("maps 401 to PreflightAuthError", () => {
    const err = mapProxyError(401, "auth_error", "unauthorized");
    expect(err).toBeInstanceOf(PreflightAuthError);
    expect(err.message).toBe("unauthorized");
  });

  it("maps configuration_error type", () => {
    const err = mapProxyError(400, "configuration_error", "bad config");
    expect(err).toBeInstanceOf(ConfigurationError);
  });

  it("maps provider_error type", () => {
    const err = mapProxyError(502, "provider_error", "upstream failed");
    expect(err).toBeInstanceOf(ProviderError);
  });

  it("maps storage_error type", () => {
    const err = mapProxyError(500, "storage_error", "db down");
    expect(err).toBeInstanceOf(StorageError);
  });

  it("maps tokenization_error type", () => {
    const err = mapProxyError(500, "tokenization_error", "bad tokens");
    expect(err).toBeInstanceOf(TokenizationError);
  });

  it("maps cache_error type", () => {
    const err = mapProxyError(500, "cache_error", "cache issue");
    expect(err).toBeInstanceOf(CacheError);
  });

  it("maps validation_error type", () => {
    const err = mapProxyError(422, "validation_error", "invalid");
    expect(err).toBeInstanceOf(ValidationError);
  });

  it("maps transform_error type", () => {
    const err = mapProxyError(500, "transform_error", "transform broke");
    expect(err).toBeInstanceOf(TransformError);
  });

  it("falls back to PreflightCompressError for unknown types", () => {
    const err = mapProxyError(500, "unknown_error", "something broke");
    expect(err).toBeInstanceOf(PreflightCompressError);
  });

  it.each(["constructor", "toString", "__proto__", "hasOwnProperty"])(
    "ignores inherited object keys such as %s",
    (type) => {
      const err = mapProxyError(400, type, "bad");
      expect(err).toBeInstanceOf(PreflightCompressError);
      expect((err as PreflightCompressError).errorType).toBe(type);
    },
  );
});
