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

// Swagger UI's displayRequestDuration only measures successful (2xx) responses; for 4xx/5xx
// it drops the timing. This times every executed request and fills in the missing duration.
const RequestDurationPlugin = () => {
  const startedAt = new Map();
  const key = (path, method) => `${String(method).toLowerCase()} ${path}`;

  return {
    statePlugins: {
      spec: {
        wrapActions: {
          executeRequest: (original) => (request) => {
            startedAt.set(key(request.pathName, request.method), Date.now());
            return original(request);
          },
          setResponse: (original) => (path, method, res) => {
            const started = startedAt.get(key(path, method));
            const errorResponse = res && res.error && res.err && res.err.response;
            if (started !== undefined && errorResponse && errorResponse.duration == null) {
              errorResponse.duration = Date.now() - started;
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
