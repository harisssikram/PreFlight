/**
 * Error hierarchy matching Python preflight.exceptions.
 */

export class PreflightError extends Error {
  details?: Record<string, any>;

  constructor(message: string, details?: Record<string, any>) {
    super(message);
    this.name = "PreflightError";
    this.details = details;
  }
}

export class PreflightConnectionError extends PreflightError {
  constructor(message: string, details?: Record<string, any>) {
    super(message, details);
    this.name = "PreflightConnectionError";
  }
}

export class PreflightAuthError extends PreflightError {
  constructor(message: string, details?: Record<string, any>) {
    super(message, details);
    this.name = "PreflightAuthError";
  }
}

export class PreflightCompressError extends PreflightError {
  statusCode: number;
  errorType: string;

  constructor(statusCode: number, errorType: string, message: string, details?: Record<string, any>) {
    super(message, details);
    this.name = "PreflightCompressError";
    this.statusCode = statusCode;
    this.errorType = errorType;
  }
}

export class ConfigurationError extends PreflightError {
  constructor(message: string, details?: Record<string, any>) {
    super(message, details);
    this.name = "ConfigurationError";
  }
}

export class ProviderError extends PreflightError {
  constructor(message: string, details?: Record<string, any>) {
    super(message, details);
    this.name = "ProviderError";
  }
}

export class StorageError extends PreflightError {
  constructor(message: string, details?: Record<string, any>) {
    super(message, details);
    this.name = "StorageError";
  }
}

export class TokenizationError extends PreflightError {
  constructor(message: string, details?: Record<string, any>) {
    super(message, details);
    this.name = "TokenizationError";
  }
}

export class CacheError extends PreflightError {
  constructor(message: string, details?: Record<string, any>) {
    super(message, details);
    this.name = "CacheError";
  }
}

export class ValidationError extends PreflightError {
  constructor(message: string, details?: Record<string, any>) {
    super(message, details);
    this.name = "ValidationError";
  }
}

export class TransformError extends PreflightError {
  constructor(message: string, details?: Record<string, any>) {
    super(message, details);
    this.name = "TransformError";
  }
}

// --- Proxy error mapping ---

const ERROR_TYPE_MAP: Record<string, new (message: string, details?: Record<string, any>) => PreflightError> = {
  configuration_error: ConfigurationError,
  provider_error: ProviderError,
  storage_error: StorageError,
  tokenization_error: TokenizationError,
  cache_error: CacheError,
  validation_error: ValidationError,
  transform_error: TransformError,
};

/**
 * Map a proxy error response to the correct PreflightError subclass.
 */
export function mapProxyError(
  status: number,
  type: string,
  message: string,
): PreflightError {
  if (status === 401) return new PreflightAuthError(message);
  // `type` comes from the proxy response; ignore inherited keys like "constructor".
  const ErrorClass = Object.hasOwn(ERROR_TYPE_MAP, type) ? ERROR_TYPE_MAP[type] : undefined;
  if (ErrorClass) return new ErrorClass(message, { statusCode: status, errorType: type });
  return new PreflightCompressError(status, type, message);
}
