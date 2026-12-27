/**
 * Application state, tab switching, health polling, and form wiring.
 */
(function () {
  const api = window.WeatherAPI;
  const ui = window.WeatherUI;

  let currentUnits = "metric";

  function switchTab(tabName) {
    document.querySelectorAll(".tab").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.tab === tabName);
    });
    document.querySelectorAll(".panel").forEach((panel) => {
      panel.classList.toggle("active", panel.id === "panel-" + tabName);
    });
  }

  // Tabs
  document.querySelectorAll(".tab").forEach((btn) => {
    btn.addEventListener("click", () => switchTab(btn.dataset.tab));
  });

  // Unit toggle
  document.querySelectorAll(".unit-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      currentUnits = btn.dataset.unit;
      document.querySelectorAll(".unit-btn").forEach((b) => {
        b.classList.toggle("active", b === btn);
      });
    });
  });

  // Health check
  async function checkHealth() {
    const pill = document.getElementById("healthPill");
    try {
      const { data } = await api.health();
      if (data.api_key_configured) {
        pill.textContent = "API Ready";
        pill.className = "health-pill ok";
      } else {
        pill.textContent = "API Key Missing";
        pill.className = "health-pill warn";
      }
    } catch (_err) {
      pill.textContent = "Backend Offline";
      pill.className = "health-pill error";
    }
  }

  // Current weather mode switcher
  const currentModeSelect = document.getElementById("current-mode");
  function syncCurrentModeFields() {
    const mode = currentModeSelect.value;
    const toggle = (key, show) => {
      const el = document.querySelector(`[data-for="${key}"]`);
      if (el) el.classList.toggle("hidden", !show);
    };
    toggle("current-q", mode === "q");
    toggle("current-zip", mode === "zip");
    toggle("current-id", mode === "id");
    toggle("current-lat", mode === "coords");
    toggle("current-lon", mode === "coords");
  }
  currentModeSelect.addEventListener("change", syncCurrentModeFields);
  syncCurrentModeFields();

  // Air pollution mode switcher
  const airModeSelect = document.getElementById("air-mode");
  function syncAirModeFields() {
    const showHistory = airModeSelect.value === "history";
    document.querySelector('[data-for="air-start"]').classList.toggle("hidden", !showHistory);
    document.querySelector('[data-for="air-end"]').classList.toggle("hidden", !showHistory);
  }
  airModeSelect.addEventListener("change", syncAirModeFields);
  syncAirModeFields();

  // Quick-jump from Geocoding results
  function handleGeoJump(targetTab, place) {
    if (targetTab === "current") {
      currentModeSelect.value = "coords";
      syncCurrentModeFields();
      document.getElementById("current-lat").value = place.lat;
      document.getElementById("current-lon").value = place.lon;
      switchTab("current");
      document.getElementById("form-current").requestSubmit();
    } else if (targetTab === "forecast") {
      document.getElementById("forecast-q").value = "";
      document.getElementById("forecast-lat").value = place.lat;
      document.getElementById("forecast-lon").value = place.lon;
      switchTab("forecast");
      document.getElementById("form-forecast").requestSubmit();
    } else if (targetTab === "onecall") {
      document.getElementById("onecall-lat").value = place.lat;
      document.getElementById("onecall-lon").value = place.lon;
      switchTab("onecall");
      document.getElementById("form-onecall").requestSubmit();
    } else if (targetTab === "air") {
      document.getElementById("air-lat").value = place.lat;
      document.getElementById("air-lon").value = place.lon;
      switchTab("air");
      document.getElementById("form-air").requestSubmit();
    }
  }

  // Form 1: Current Weather
  document.getElementById("form-current").addEventListener("submit", async (e) => {
    e.preventDefault();
    const out = document.getElementById("result-current");
    const mode = currentModeSelect.value;
    const params = { units: currentUnits };
    if (mode === "q") params.q = document.getElementById("current-q").value;
    if (mode === "zip") params.zip = document.getElementById("current-zip").value;
    if (mode === "id") params.id = document.getElementById("current-id").value;
    if (mode === "coords") {
      params.lat = document.getElementById("current-lat").value;
      params.lon = document.getElementById("current-lon").value;
    }

    ui.renderLoading(out, "current weather");
    try {
      const { data, cacheStatus } = await api.currentWeather(params);
      ui.renderCurrent(out, data, currentUnits, cacheStatus);
    } catch (err) {
      ui.renderError(out, err);
    }
  });

  // Form 2: Forecast
  document.getElementById("form-forecast").addEventListener("submit", async (e) => {
    e.preventDefault();
    const out = document.getElementById("result-forecast");
    const lat = document.getElementById("forecast-lat").value.trim();
    const lon = document.getElementById("forecast-lon").value.trim();
    const q = document.getElementById("forecast-q").value.trim();
    const params = {
      units: currentUnits,
      cnt: document.getElementById("forecast-cnt").value,
    };
    if (lat && lon) {
      params.lat = lat;
      params.lon = lon;
    } else {
      params.q = q;
    }

    ui.renderLoading(out, "5-day forecast");
    try {
      const { data, cacheStatus } = await api.forecast(params);
      ui.renderForecast(out, data, currentUnits, cacheStatus);
    } catch (err) {
      ui.renderError(out, err);
    }
  });

  // Form 3: One Call 3.0
  document.getElementById("form-onecall").addEventListener("submit", async (e) => {
    e.preventDefault();
    const out = document.getElementById("result-onecall");
    const params = {
      lat: document.getElementById("onecall-lat").value,
      lon: document.getElementById("onecall-lon").value,
      exclude: document.getElementById("onecall-exclude").value,
      units: currentUnits,
    };

    ui.renderLoading(out, "One Call 3.0");
    try {
      const { data, cacheStatus } = await api.oneCall(params);
      ui.renderOneCall(out, data, currentUnits, cacheStatus);
    } catch (err) {
      ui.renderError(out, err);
    }
  });

  // Form 4: Air Pollution
  document.getElementById("form-air").addEventListener("submit", async (e) => {
    e.preventDefault();
    const out = document.getElementById("result-air");
    const mode = airModeSelect.value;
    const params = {
      mode,
      lat: document.getElementById("air-lat").value,
      lon: document.getElementById("air-lon").value,
    };
    if (mode === "history") {
      params.start = document.getElementById("air-start").value;
      params.end = document.getElementById("air-end").value;
    }

    ui.renderLoading(out, "air quality");
    try {
      const { data, cacheStatus } = await api.airPollution(params);
      ui.renderAirPollution(out, data, mode, cacheStatus);
    } catch (err) {
      ui.renderError(out, err);
    }
  });

  // Form 5a: Geocoding Direct
  document.getElementById("form-geo-direct").addEventListener("submit", async (e) => {
    e.preventDefault();
    const out = document.getElementById("result-geo");
    ui.renderLoading(out, "city coordinates");
    try {
      const { data, cacheStatus } = await api.geoDirect({
        q: document.getElementById("geo-q").value,
        limit: document.getElementById("geo-direct-limit").value,
      });
      ui.renderGeo(out, data, cacheStatus, handleGeoJump);
    } catch (err) {
      ui.renderError(out, err);
    }
  });

  // Form 5b: Geocoding Reverse
  document.getElementById("form-geo-reverse").addEventListener("submit", async (e) => {
    e.preventDefault();
    const out = document.getElementById("result-geo");
    ui.renderLoading(out, "reverse geocoding");
    try {
      const { data, cacheStatus } = await api.geoReverse({
        lat: document.getElementById("geo-lat").value,
        lon: document.getElementById("geo-lon").value,
        limit: document.getElementById("geo-reverse-limit").value,
      });
      ui.renderGeo(out, data, cacheStatus, handleGeoJump);
    } catch (err) {
      ui.renderError(out, err);
    }
  });

  // Form 6: Weather Maps
  document.getElementById("form-maps").addEventListener("submit", (e) => {
    e.preventDefault();
    const out = document.getElementById("result-maps");
    const layer = document.getElementById("map-layer").value;
    const z = Number(document.getElementById("map-z").value);
    const x = Number(document.getElementById("map-x").value);
    const y = Number(document.getElementById("map-y").value);
    ui.renderMapTiles(out, layer, z, x, y);
  });

  checkHealth();
})();
