/**
 * Safe DOM renderers for all 6 endpoints.
 * Escapes untrusted strings before inserting HTML.
 */
window.WeatherUI = (function () {
  const AQI_LABELS = {
    1: "Good",
    2: "Fair",
    3: "Moderate",
    4: "Poor",
    5: "Very Poor",
  };

  function esc(val) {
    return String(val ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function unitSymbol(units) {
    return units === "imperial" ? "°F" : units === "standard" ? "K" : "°C";
  }

  function windUnit(units) {
    return units === "imperial" ? "mph" : "m/s";
  }

  function rawJsonBlock(data) {
    return `
      <details class="raw-json">
        <summary>Inspect Raw JSON Response</summary>
        <pre>${esc(JSON.stringify(data, null, 2))}</pre>
      </details>
    `;
  }

  function renderLoading(target, label) {
    target.innerHTML = `<div class="card">Loading ${esc(label)}…</div>`;
  }

  function renderError(target, err) {
    target.innerHTML = `
      <div class="error-card">
        <strong>${esc(err.code || "ERROR")} (HTTP ${esc(err.status || "?")})</strong>
        <div>${esc(err.message)}</div>
      </div>
    `;
  }

  function renderCurrent(target, data, units, cacheStatus) {
    const weather = (data.weather && data.weather[0]) || {};
    const main = data.main || {};
    const wind = data.wind || {};
    const coord = data.coord || {};
    const sym = unitSymbol(units);

    target.innerHTML = `
      <div class="card">
        <div class="panel-head">
          <div>
            <strong>${esc(data.name || "Unknown Location")}</strong>
            ${data.sys && data.sys.country ? `, ${esc(data.sys.country)}` : ""}
            <div style="font-size:0.8rem;color:var(--muted);">
              lat ${esc(coord.lat)}, lon ${esc(coord.lon)}
            </div>
          </div>
          <span class="cache-tag">X-Cache: ${esc(cacheStatus)}</span>
        </div>
        <div class="weather-hero">
          <div class="weather-temp">${esc(Math.round(main.temp ?? 0))}${sym}</div>
          <div style="text-align:right;text-transform:capitalize;">
            <strong>${esc(weather.main || "—")}</strong>
            <div style="color:var(--muted);">${esc(weather.description || "")}</div>
          </div>
        </div>
        <div class="metrics-grid">
          <div class="metric"><span>Feels Like</span><strong>${esc(main.feels_like)}${sym}</strong></div>
          <div class="metric"><span>Humidity</span><strong>${esc(main.humidity)}%</strong></div>
          <div class="metric"><span>Pressure</span><strong>${esc(main.pressure)} hPa</strong></div>
          <div class="metric"><span>Wind</span><strong>${esc(wind.speed)} ${windUnit(units)}</strong></div>
          <div class="metric"><span>Clouds</span><strong>${esc((data.clouds || {}).all ?? "—")}%</strong></div>
          <div class="metric"><span>Visibility</span><strong>${esc(data.visibility ?? "—")} m</strong></div>
        </div>
        ${rawJsonBlock(data)}
      </div>
    `;
  }

  function renderForecast(target, data, units, cacheStatus) {
    const city = data.city || {};
    const items = Array.isArray(data.list) ? data.list : [];
    const sym = unitSymbol(units);

    const cards = items
      .map((item) => {
        const w = (item.weather && item.weather[0]) || {};
        return `
          <div class="forecast-item">
            <div class="dt">${esc(item.dt_txt || item.dt)}</div>
            <div class="temp">${esc(Math.round((item.main || {}).temp ?? 0))}${sym}</div>
            <div class="desc">${esc(w.description || w.main || "")}</div>
            <div style="font-size:0.74rem;color:var(--muted);margin-top:4px;">
              RH ${esc((item.main || {}).humidity ?? "—")}%
            </div>
          </div>
        `;
      })
      .join("");

    target.innerHTML = `
      <div class="card">
        <div class="panel-head">
          <div>
            <strong>${esc(city.name || "Forecast")}</strong>
            ${city.country ? `, ${esc(city.country)}` : ""} — ${items.length} intervals
          </div>
          <span class="cache-tag">X-Cache: ${esc(cacheStatus)}</span>
        </div>
        <div class="forecast-strip">${cards || "<p>No forecast items returned.</p>"}</div>
        ${rawJsonBlock(data)}
      </div>
    `;
  }

  function renderOneCall(target, data, units, cacheStatus) {
    const current = data.current || {};
    const sym = unitSymbol(units);
    const hourlyCount = Array.isArray(data.hourly) ? data.hourly.length : 0;
    const dailyCount = Array.isArray(data.daily) ? data.daily.length : 0;
    const alertCount = Array.isArray(data.alerts) ? data.alerts.length : 0;

    target.innerHTML = `
      <div class="card">
        <div class="panel-head">
          <strong>Timezone: ${esc(data.timezone || "—")}</strong>
          <span class="cache-tag">X-Cache: ${esc(cacheStatus)}</span>
        </div>
        <div class="metrics-grid">
          <div class="metric"><span>Current Temp</span><strong>${esc(current.temp ?? "—")}${sym}</strong></div>
          <div class="metric"><span>UV Index</span><strong>${esc(current.uvi ?? "—")}</strong></div>
          <div class="metric"><span>Hourly Points</span><strong>${hourlyCount}</strong></div>
          <div class="metric"><span>Daily Points</span><strong>${dailyCount}</strong></div>
          <div class="metric"><span>Alerts</span><strong>${alertCount}</strong></div>
        </div>
        ${rawJsonBlock(data)}
      </div>
    `;
  }

  function renderAirPollution(target, data, mode, cacheStatus) {
    const items = Array.isArray(data.list) ? data.list : [];
    const first = items[0] || {};
    const aqi = (first.main || {}).aqi || 0;
    const comp = first.components || {};
    const label = AQI_LABELS[aqi] || "Unknown";

    const pollutants = Object.entries(comp)
      .map(
        ([key, val]) =>
          `<div class="metric"><span>${esc(key.toUpperCase())}</span><strong>${esc(val)} µg/m³</strong></div>`
      )
      .join("");

    target.innerHTML = `
      <div class="card">
        <div class="panel-head">
          <div>
            <strong>Mode: ${esc(mode)}</strong> (${items.length} record${items.length === 1 ? "" : "s"})
          </div>
          <span class="cache-tag">X-Cache: ${esc(cacheStatus)}</span>
        </div>
        <div style="margin-bottom:12px;">
          <span class="aqi-badge aqi-${esc(aqi)}">AQI ${esc(aqi)} — ${esc(label)}</span>
        </div>
        <div class="metrics-grid">${pollutants || "<p>No pollutant readings returned.</p>"}</div>
        ${rawJsonBlock(data)}
      </div>
    `;
  }

  function renderGeo(target, data, cacheStatus, onJump) {
    const places = Array.isArray(data) ? data : [];
    const rows = places
      .map(
        (p, idx) => `
          <div class="geo-item">
            <div>
              <strong>${esc(p.name)}</strong>${p.state ? `, ${esc(p.state)}` : ""}${p.country ? ` (${esc(p.country)})` : ""}
              <div style="font-size:0.8rem;color:var(--muted);font-family:var(--mono);">
                lat: ${esc(p.lat)}, lon: ${esc(p.lon)}
              </div>
            </div>
            <div class="geo-actions">
              <button class="btn-chip" data-jump="current" data-idx="${idx}">Current</button>
              <button class="btn-chip" data-jump="forecast" data-idx="${idx}">Forecast</button>
              <button class="btn-chip" data-jump="onecall" data-idx="${idx}">One Call</button>
              <button class="btn-chip" data-jump="air" data-idx="${idx}">Air Quality</button>
            </div>
          </div>
        `
      )
      .join("");

    target.innerHTML = `
      <div class="card">
        <div class="panel-head">
          <strong>${places.length} location${places.length === 1 ? "" : "s"} found</strong>
          <span class="cache-tag">X-Cache: ${esc(cacheStatus)}</span>
        </div>
        <div class="geo-list">${rows || "<p>No matching places found.</p>"}</div>
        ${rawJsonBlock(data)}
      </div>
    `;

    target.querySelectorAll("[data-jump]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const place = places[Number(btn.dataset.idx)];
        onJump(btn.dataset.jump, place);
      });
    });
  }

  function renderMapTiles(target, layer, z, x, y) {
    const maxCoord = 1 << z;
    if (x < 0 || y < 0 || x >= maxCoord || y >= maxCoord) {
      renderError(target, {
        code: "INVALID_PARAMETER",
        status: 400,
        message: `For zoom z=${z}, tile coordinates x and y must be between 0 and ${maxCoord - 1}.`,
      });
      return;
    }

    const coords = [[x, y]];
    if (maxCoord > 1) {
      if (x + 1 < maxCoord) coords.push([x + 1, y]);
      if (y + 1 < maxCoord) coords.push([x, y + 1]);
      if (x + 1 < maxCoord && y + 1 < maxCoord) coords.push([x + 1, y + 1]);
    }

    const boxes = coords
      .map(([tx, ty]) => {
        const url = window.WeatherAPI.mapTileUrl(layer, z, tx, ty);
        return `
          <div class="tile-box">
            <img src="${esc(url)}" alt="${esc(layer)} tile ${z}/${tx}/${ty}" loading="lazy" />
            <div class="tile-caption">${esc(layer)} / ${z} / ${tx} / ${ty}.png</div>
          </div>
        `;
      })
      .join("");

    target.innerHTML = `
      <div class="card">
        <div class="panel-head">
          <strong>Overlay: ${esc(layer)} (zoom ${z})</strong>
          <span class="cache-tag">Proxied via /api/maps</span>
        </div>
        <div class="tile-grid">${boxes}</div>
      </div>
    `;
  }

  return {
    renderLoading,
    renderError,
    renderCurrent,
    renderForecast,
    renderOneCall,
    renderAirPollution,
    renderGeo,
    renderMapTiles,
  };
})();
