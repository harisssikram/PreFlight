import { installPreflightTransport } from "../dist/index.js";

const proxyUrl = process.env.PREFLIGHT_OPENCODE_TRANSPORT_PROXY_URL;
if (!proxyUrl) {
  throw new Error("Preflight OpenCode transport shim loaded without PREFLIGHT_OPENCODE_TRANSPORT_PROXY_URL");
}

installPreflightTransport({ proxyUrl });
