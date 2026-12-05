// Replaces Swagger UI's default tag-only filter: a phrase matches tag names, paths,
// HTTP methods, summaries, descriptions and operationIds. Every whitespace-separated
// term must match (e.g. "post users" -> POST endpoints under Users).
const EndpointSearchPlugin = () => ({
  fn: {
    opsFilter: (taggedOps, phrase) => {
      const terms = String(phrase || "").toLowerCase().split(/\s+/).filter(Boolean);
      if (terms.length === 0) return taggedOps;

      const matches = (text) => terms.every((term) => text.includes(term));

      return taggedOps
        .map((tagObj, tag) => {
          const operations = tagObj.get("operations").filter((op) => {
            const operation = op.get("operation");
            const text = [
              tag,
              op.get("path"),
              op.get("method"),
              operation.get("summary"),
              operation.get("description"),
              operation.get("operationId"),
            ].join(" ").toLowerCase();
            return matches(text);
          });
          return tagObj.set("operations", operations);
        })
        .filter((tagObj) => tagObj.get("operations").size > 0);
    },
  },
});

// Fixes Swagger UI's "Request duration":
// - upstream times with Date.now() from the click until it has processed the response, so its own
//   work (and a hidden or busy tab, where the browser slows timers) is counted: 12 ms requests showed
//   100+ ms. Here the duration is the browser's network timing of that request (Resource Timing:
//   request start to last byte), the same figure the Network tab shows.
// - upstream drops the duration for 4xx/5xx responses; this sets it for every response.
// Falls back to the clock when no timing entry is found.
const RequestDurationPlugin = () => {
  const startedAt = new Map();
  const key = (path, method) => `${String(method).toLowerCase()} ${path}`;
  // the browser keeps 250 entries by default; drop old ones instead of losing new ones
  performance.addEventListener("resourcetimingbufferfull", () => performance.clearResourceTimings());

  const networkDuration = (url, started) => {
    if (!url) return null;
    const href = new URL(url, window.location.href).href;
    const entry = performance.getEntriesByType("resource")
      .filter((e) => e.name === href && e.startTime >= started - 1 && e.responseEnd > 0)
      .pop();
    return entry ? Math.round(entry.responseEnd - entry.startTime) : null;
  };

  return {
    statePlugins: {
      spec: {
        wrapActions: {
          executeRequest: (original) => (request) => {
            startedAt.set(key(request.pathName, request.method), performance.now());
            return original(request);
          },
          setResponse: (original) => (path, method, res) => {
            const started = startedAt.get(key(path, method));
            const response = res && res.error ? res.err && res.err.response : res;
            if (started !== undefined && response) {
              response.duration = networkDuration(response.url, started)
                ?? Math.round(performance.now() - started);
            }
            return original(path, method, res);
          },
        },
      },
    },
  };
};

window.onload = function () {
  window.ui = SwaggerUIBundle({
    // live spec from the API (GET /openapi.json, built from the code's annotations) rather than the
    // committed swagger/openapi.json file. Resolved to an absolute URL (e.g. http://localhost:8000/openapi.json)
    // so the top bar and the link under the title show the full address; "../" keeps it working
    // when the app is deployed under a sub-path.
    url: new URL("../openapi.json", window.location.href).href,
    dom_id: "#swagger-ui",
    deepLinking: true,
    displayRequestDuration: true, // shows "Request duration: N ms" under each executed request
    filter: true,                 // search box, backed by EndpointSearchPlugin above
    presets: [
      SwaggerUIBundle.presets.apis,
      SwaggerUIStandalonePreset,
    ],
    plugins: [
      SwaggerUIBundle.plugins.DownloadUrl,
      EndpointSearchPlugin,
      RequestDurationPlugin,
    ],
    layout: "StandaloneLayout",
    onComplete: () => {
      const input = document.querySelector(".operation-filter-input");
      if (input) input.placeholder = "Search endpoints: path, method, summary, description...";
    },
  });
};
