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
  if (res.status === 204) {
    return null;
  }
  return res.json();
}

export const api = {
  getStorageUnits: () => request("/storage-units"),
  createStorageUnit: (data) =>
    request("/storage-units", { method: "POST", body: JSON.stringify(data) }),
  deleteStorageUnit: (unitId) =>
    request(`/storage-units/${unitId}`, { method: "DELETE" }),
  addSlot: (unitId, slotCode) =>
    request(`/storage-units/${unitId}/slots`, {
      method: "POST",
      body: JSON.stringify({ slot_code: slotCode }),
    }),
  deleteSlot: (slotId) => request(`/slots/${slotId}`, { method: "DELETE" }),
  getMedicines: () => request("/medicines"),
  addMedicine: (data) =>
    request("/medicines", { method: "POST", body: JSON.stringify(data) }),
  updateMedicine: (id, data) =>
    request(`/medicines/${id}`, { method: "PUT", body: JSON.stringify(data) }),
  deleteMedicine: (id) => request(`/medicines/${id}`, { method: "DELETE" }),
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
