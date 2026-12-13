import { BENCHMARK_RESULTS, OPENAPI_SPEC, INDEX_HTML } from "./benchmark_data.js";

const CORS_HEADERS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "GET, HEAD, OPTIONS",
  "Access-Control-Allow-Headers": "Content-Type",
};

export default {
  async fetch(request) {
    try {
      const url = new URL(request.url);

      if (request.method === "OPTIONS") {
        return new Response(null, { status: 204, headers: CORS_HEADERS });
      }

      if (url.pathname === "/api/benchmark.json") {
        return new Response(JSON.stringify(BENCHMARK_RESULTS, null, 2), {
          status: 200,
          headers: {
            "Content-Type": "application/json; charset=utf-8",
            "Cache-Control": "public, max-age=3600",
            ...CORS_HEADERS,
          },
        });
      }

      if (url.pathname === "/openapi.json") {
        return new Response(JSON.stringify(OPENAPI_SPEC, null, 2), {
          status: 200,
          headers: {
            "Content-Type": "application/json; charset=utf-8",
            "Cache-Control": "public, max-age=3600",
            ...CORS_HEADERS,
          },
        });
      }

      if (url.pathname === "/health") {
        return new Response(
          JSON.stringify({
            status: "ok",
            service: "arabic-token-tax-bench",
            version: BENCHMARK_RESULTS.metadata.version,
            tiktoken_version: BENCHMARK_RESULTS.metadata.tiktoken_version,
            corpus_pairs: BENCHMARK_RESULTS.metadata.corpus_pairs,
          }),
          {
            status: 200,
            headers: {
              "Content-Type": "application/json; charset=utf-8",
              ...CORS_HEADERS,
            },
          }
        );
      }

      return new Response(INDEX_HTML, {
        status: 200,
        headers: {
          "Content-Type": "text/html; charset=utf-8",
          "Cache-Control": "public, max-age=600",
          "X-Content-Type-Options": "nosniff",
        },
      });
    } catch (err) {
      console.error(JSON.stringify({ event: "worker_error", message: String(err) }));
      return new Response(
        JSON.stringify({ error: "internal_server_error", message: "Unexpected Worker error" }),
        {
          status: 500,
          headers: { "Content-Type": "application/json; charset=utf-8", ...CORS_HEADERS },
        }
      );
    }
  },
};
