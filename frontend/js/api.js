/**
 * Thin fetch wrapper talking only to our local Python backend (/api/*).
 * Never stores or transmits an API key in the browser.
 */
window.WeatherAPI = (function () {
  function buildQuery(params) {
    const search = new URLSearchParams();
    Object.entries(params).forEach(([key, value]) => {
      if (value !== undefined && value !== null && String(value).trim() !== "") {
        search.set(key, String(value).trim());
      }
    });
    const str = search.toString();
    return str ? "?" + str : "";
  }

  async function request(path, params = {}) {
    const url = path + buildQuery(params);
    const response = await fetch(url);
    const cacheStatus = response.headers.get("X-Cache") || "NONE";
    let body = null;
    try {
      body = await response.json();
    } catch (_err) {
      body = null;
    }

    if (!response.ok) {
      const err = (body && body.error) || {
        code: "HTTP_" + response.status,
        message: "Request failed with status " + response.status,
      };
      const errorObj = new Error(err.message);
      errorObj.code = err.code;
      errorObj.status = response.status;
      errorObj.payload = body;
      throw errorObj;
    }

    return { data: body, cacheStatus, url };
  }

  return {
    health: () => request("/api/health"),
    currentWeather: (params) => request("/api/weather/current", params),
    forecast: (params) => request("/api/weather/forecast", params),
    oneCall: (params) => request("/api/weather/onecall", params),
    airPollution: (params) => request("/api/air-pollution", params),
    geoDirect: (params) => request("/api/geo/direct", params),
    geoReverse: (params) => request("/api/geo/reverse", params),
    mapTileUrl: (layer, z, x, y) =>
      `/api/maps/${encodeURIComponent(layer)}/${z}/${x}/${y}.png`,
  };
})();
