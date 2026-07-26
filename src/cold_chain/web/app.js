const state = { shipments: [], selectedId: null };

const elements = {
  shipmentCount: document.querySelector("#shipment-count"),
  compliantCount: document.querySelector("#compliant-count"),
  riskCount: document.querySelector("#risk-count"),
  readingCount: document.querySelector("#reading-count"),
  table: document.querySelector("#shipment-table"),
  updated: document.querySelector("#last-updated"),
  detailTitle: document.querySelector("#detail-title"),
  detailStatus: document.querySelector("#detail-status"),
  detailFacts: document.querySelector("#detail-facts"),
  chart: document.querySelector("#temperature-chart"),
  chartEmpty: document.querySelector("#chart-empty"),
  dialog: document.querySelector("#reading-dialog"),
  form: document.querySelector("#reading-form"),
  formFeedback: document.querySelector("#form-feedback"),
  scenarioFeedback: document.querySelector("#scenario-feedback"),
};

async function request(path, options) {
  const response = await fetch(path, options);
  if (!response.ok) {
    const payload = await response.json().catch(() => ({}));
    throw new Error(payload.detail || `Request failed (${response.status})`);
  }
  return response.json();
}

async function loadDashboard(preferredId = state.selectedId) {
  elements.updated.textContent = "Refreshing…";
  try {
    const { shipments } = await request("/shipments");
    const details = await Promise.all(
      shipments.map(async (id) => {
        const [readings, compliance] = await Promise.all([
          request(`/shipments/${encodeURIComponent(id)}/readings`),
          request(`/shipments/${encodeURIComponent(id)}/compliance`),
        ]);
        return { id, readings, compliance };
      })
    );
    state.shipments = details;
    renderMetrics();
    renderTable();
    elements.updated.textContent = `Updated ${new Date().toLocaleTimeString([], {hour: "2-digit", minute: "2-digit"})}`;
    if (details.length) {
      const selection = details.find((item) => item.id === preferredId) || details[details.length - 1];
      selectShipment(selection.id);
    } else {
      clearDetail();
    }
  } catch (error) {
    elements.table.innerHTML = `<tr><td colspan="4" class="empty">${escapeHtml(error.message)}</td></tr>`;
    elements.updated.textContent = "Unable to refresh";
  }
}

function renderMetrics() {
  const compliant = state.shipments.filter((item) => item.compliance.compliant).length;
  const readings = state.shipments.reduce((total, item) => total + item.readings.length, 0);
  elements.shipmentCount.textContent = state.shipments.length;
  elements.compliantCount.textContent = compliant;
  elements.riskCount.textContent = state.shipments.length - compliant;
  elements.readingCount.textContent = readings.toLocaleString();
}

function renderTable() {
  if (!state.shipments.length) {
    elements.table.innerHTML = '<tr><td colspan="4" class="empty">No shipments yet. Generate a scenario or add a reading.</td></tr>';
    return;
  }
  elements.table.innerHTML = state.shipments.map((item) => {
    const latest = item.readings[item.readings.length - 1];
    const safe = item.compliance.compliant;
    return `
      <tr data-id="${escapeHtml(item.id)}" tabindex="0">
        <td>${escapeHtml(item.id)}</td>
        <td>${item.readings.length}</td>
        <td>${latest.temperature_c.toFixed(1)}°C</td>
        <td><span class="status-pill ${safe ? "safe" : "risk"}">${safe ? "Compliant" : "At risk"}</span></td>
      </tr>`;
  }).join("");

  elements.table.querySelectorAll("tr[data-id]").forEach((row) => {
    row.addEventListener("click", () => selectShipment(row.dataset.id));
    row.addEventListener("keydown", (event) => {
      if (event.key === "Enter" || event.key === " ") selectShipment(row.dataset.id);
    });
  });
}

function selectShipment(id) {
  const shipment = state.shipments.find((item) => item.id === id);
  if (!shipment) return;
  state.selectedId = id;
  document.querySelectorAll("tr[data-id]").forEach((row) => row.classList.toggle("selected", row.dataset.id === id));
  elements.detailTitle.textContent = id;
  elements.detailStatus.textContent = shipment.compliance.compliant ? "Compliant" : "At risk";
  elements.detailStatus.className = `status-pill ${shipment.compliance.compliant ? "safe" : "risk"}`;
  const temperatures = shipment.readings.map((item) => item.temperature_c);
  const values = [
    "2–8°C",
    `${Math.min(...temperatures).toFixed(1)}°C`,
    `${Math.max(...temperatures).toFixed(1)}°C`,
    shipment.compliance.excursions.length,
  ];
  elements.detailFacts.querySelectorAll("strong").forEach((node, index) => node.textContent = values[index]);
  drawChart(shipment.readings);
}

function clearDetail() {
  state.selectedId = null;
  elements.detailTitle.textContent = "No shipments recorded";
  elements.detailStatus.textContent = "Awaiting data";
  elements.detailStatus.className = "status-pill neutral";
  elements.chartEmpty.hidden = false;
}

function drawChart(readings) {
  const canvas = elements.chart;
  const rect = canvas.getBoundingClientRect();
  const ratio = window.devicePixelRatio || 1;
  canvas.width = rect.width * ratio;
  canvas.height = rect.height * ratio;
  const context = canvas.getContext("2d");
  context.scale(ratio, ratio);
  const width = rect.width;
  const height = rect.height;
  const padding = { top: 24, right: 24, bottom: 28, left: 38 };
  const plotWidth = width - padding.left - padding.right;
  const plotHeight = height - padding.top - padding.bottom;
  const temperatures = readings.map((item) => item.temperature_c);
  const min = Math.min(0, ...temperatures) - 1;
  const max = Math.max(10, ...temperatures) + 1;
  const y = (value) => padding.top + ((max - value) / (max - min)) * plotHeight;
  const x = (index) => padding.left + (index / Math.max(1, readings.length - 1)) * plotWidth;

  context.lineWidth = 1;
  context.font = "10px system-ui";
  context.fillStyle = "#6f8797";
  [2, 8].forEach((limit) => {
    context.strokeStyle = limit === 8 ? "rgba(255,110,115,.35)" : "rgba(75,224,209,.25)";
    context.setLineDash([5, 5]);
    context.beginPath();
    context.moveTo(padding.left, y(limit));
    context.lineTo(width - padding.right, y(limit));
    context.stroke();
    context.fillText(`${limit}°C`, 8, y(limit) + 3);
  });

  context.setLineDash([]);
  const gradient = context.createLinearGradient(0, padding.top, 0, height);
  gradient.addColorStop(0, "#65a9ff");
  gradient.addColorStop(1, "#4be0d1");
  context.strokeStyle = gradient;
  context.lineWidth = 3;
  context.lineJoin = "round";
  context.beginPath();
  readings.forEach((_, index) => {
    if (index === 0) context.moveTo(x(index), y(temperatures[index]));
    else context.lineTo(x(index), y(temperatures[index]));
  });
  context.stroke();

  const fill = context.createLinearGradient(0, padding.top, 0, height);
  fill.addColorStop(0, "rgba(101,169,255,.2)");
  fill.addColorStop(1, "rgba(75,224,209,0)");
  context.lineTo(x(readings.length - 1), height - padding.bottom);
  context.lineTo(x(0), height - padding.bottom);
  context.closePath();
  context.fillStyle = fill;
  context.fill();
  elements.chartEmpty.hidden = true;
}

document.querySelector("#refresh-button").addEventListener("click", () => loadDashboard());
document.querySelector("#new-reading-button").addEventListener("click", () => {
  elements.form.reset();
  elements.form.temperature_c.value = "4.5";
  const local = new Date(Date.now() - new Date().getTimezoneOffset() * 60000).toISOString().slice(0, 16);
  elements.form.timestamp.value = local;
  elements.formFeedback.textContent = "";
  elements.dialog.showModal();
});
document.querySelector("#close-dialog").addEventListener("click", () => elements.dialog.close());

elements.form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const data = new FormData(elements.form);
  const payload = {
    shipment_id: data.get("shipment_id").trim(),
    temperature_c: Number(data.get("temperature_c")),
    timestamp: new Date(data.get("timestamp")).toISOString(),
  };
  try {
    await request("/readings", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify(payload),
    });
    elements.dialog.close();
    await loadDashboard(payload.shipment_id);
  } catch (error) {
    elements.formFeedback.textContent = error.message;
  }
});

document.querySelectorAll("[data-scenario]").forEach((button) => {
  button.addEventListener("click", async () => {
    const scenario = button.dataset.scenario;
    const buttons = document.querySelectorAll("[data-scenario]");
    buttons.forEach((item) => item.disabled = true);
    elements.scenarioFeedback.textContent = "Generating sensor readings…";
    try {
      const result = await request(`/demo/${scenario}`, {method: "POST"});
      elements.scenarioFeedback.textContent = `${result.shipment_id} created`;
      await loadDashboard(result.shipment_id);
    } catch (error) {
      elements.scenarioFeedback.textContent = error.message;
    } finally {
      buttons.forEach((item) => item.disabled = false);
    }
  });
});

window.addEventListener("resize", () => {
  const selected = state.shipments.find((item) => item.id === state.selectedId);
  if (selected) drawChart(selected.readings);
});

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, (character) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#039;"
  })[character]);
}

loadDashboard();
