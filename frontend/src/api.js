const API_BASE = "/api";

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...options.headers },
    ...options,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: "Request failed" }));
    throw new Error(err.detail || "Request failed");
  }
  return res.json();
}

export const api = {
  getStorageUnits: () => request("/storage-units"),
  createStorageUnit: (data) =>
    request("/storage-units", { method: "POST", body: JSON.stringify(data) }),
  getMedicines: () => request("/medicines"),
  addMedicine: (data) =>
    request("/medicines", { method: "POST", body: JSON.stringify(data) }),
  restockMedicine: (id, quantityToAdd) =>
    request(`/medicines/${id}/restock`, {
      method: "POST",
      body: JSON.stringify({ quantity_to_add: quantityToAdd }),
    }),
  createSale: (data) =>
    request("/sales", { method: "POST", body: JSON.stringify(data) }),
  getBills: () => request("/bills"),
  getDailySales: () => request("/analytics/daily"),
  getSalesSummary: (period) => request(`/analytics/summary?period=${period}`),
};
