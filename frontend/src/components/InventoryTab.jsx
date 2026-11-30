import { useState } from "react";
import {
  Archive,
  Plus,
  Snowflake,
  AlertTriangle,
  PackagePlus,
  Trash2,
  Pencil,
} from "lucide-react";
import { api } from "../api";

const MEDICINE_TYPES = [
  "Tablet",
  "Capsule",
  "Syrup",
  "Injection",
  "Insulin",
  "Ointment",
  "Drops",
];

export default function InventoryTab({ storageUnits, medicines, onRefresh, onNotify }) {
  const [unitForm, setUnitForm] = useState({
    name: "",
    unit_type: "RACK",
    slot_codes: "C1, C2, C3",
  });
  const [medForm, setMedForm] = useState({
    name: "",
    medicine_type: "Tablet",
    requires_refrigeration: false,
    unit_price: "",
    quantity: "",
    low_stock_threshold: "10",
    slot_id: "",
  });
  const [restockTarget, setRestockTarget] = useState(null);
  const [restockQty, setRestockQty] = useState("20");
  const [editMed, setEditMed] = useState(null);
  const [newSlotByUnit, setNewSlotByUnit] = useState({});

  const allSlots = storageUnits.flatMap((u) =>
    u.slots.map((s) => ({
      ...s,
      unitName: u.name,
      unitType: u.unit_type,
      temp: u.temperature_range,
    }))
  );

  const handleCreateUnit = async (e) => {
    e.preventDefault();
    try {
      const codes = unitForm.slot_codes
        .split(",")
        .map((s) => s.trim())
        .filter(Boolean);
      await api.createStorageUnit({
        name: unitForm.name,
        unit_type: unitForm.unit_type,
        slot_codes: codes,
      });
      setUnitForm({ name: "", unit_type: "RACK", slot_codes: "C1, C2" });
      onNotify("Storage unit created successfully.", "success");
      onRefresh();
    } catch (err) {
      onNotify(err.message, "error");
    }
  };

  const handleDeleteUnit = async (unit) => {
    try {
      await api.deleteStorageUnit(unit.id);
      onNotify(`Removed ${unit.name}.`, "success");
      onRefresh();
    } catch (err) {
      onNotify(err.message, "error");
    }
  };

  const handleAddSlot = async (unitId) => {
    const code = (newSlotByUnit[unitId] || "").trim();
    if (!code) return;
    try {
      await api.addSlot(unitId, code);
      setNewSlotByUnit((prev) => ({ ...prev, [unitId]: "" }));
      onNotify(`Added slot ${code}.`, "success");
      onRefresh();
    } catch (err) {
      onNotify(err.message, "error");
    }
  };

  const handleDeleteSlot = async (slot) => {
    try {
      await api.deleteSlot(slot.id);
      onNotify(`Removed slot ${slot.slot_code}.`, "success");
      onRefresh();
    } catch (err) {
      onNotify(err.message, "error");
    }
  };

  const handleAddMedicine = async (e) => {
    e.preventDefault();
    try {
      await api.addMedicine({
        name: medForm.name,
        medicine_type: medForm.medicine_type,
        requires_refrigeration: medForm.requires_refrigeration,
        unit_price: parseFloat(medForm.unit_price),
        quantity: parseInt(medForm.quantity, 10),
        low_stock_threshold: parseInt(medForm.low_stock_threshold, 10),
        slot_id: parseInt(medForm.slot_id, 10),
      });
      setMedForm({
        name: "",
        medicine_type: "Tablet",
        requires_refrigeration: false,
        unit_price: "",
        quantity: "",
        low_stock_threshold: "10",
        slot_id: "",
      });
      onNotify("Medicine added to slot.", "success");
      onRefresh();
    } catch (err) {
      onNotify(err.message, "error");
    }
  };

  const handleUpdateMedicine = async (e) => {
    e.preventDefault();
    if (!editMed) return;
    try {
      await api.updateMedicine(editMed.id, {
        name: editMed.name,
        medicine_type: editMed.medicine_type,
        requires_refrigeration: editMed.requires_refrigeration,
        unit_price: parseFloat(editMed.unit_price),
        quantity: parseInt(editMed.quantity, 10),
        low_stock_threshold: parseInt(editMed.low_stock_threshold, 10),
        slot_id: parseInt(editMed.slot_id, 10),
      });
      onNotify(`Updated ${editMed.name}.`, "success");
      setEditMed(null);
      onRefresh();
    } catch (err) {
      onNotify(err.message, "error");
    }
  };

  const handleDeleteMedicine = async (med) => {
    try {
      await api.deleteMedicine(med.id);
      onNotify(`Removed ${med.name}.`, "success");
      onRefresh();
    } catch (err) {
      onNotify(err.message, "error");
    }
  };

  const handleRestock = async (e) => {
    e.preventDefault();
    if (!restockTarget) return;
    try {
      await api.restockMedicine(restockTarget.id, parseInt(restockQty, 10));
      onNotify(`Restocked ${restockTarget.name} (+${restockQty}).`, "success");
      setRestockTarget(null);
      onRefresh();
    } catch (err) {
      onNotify(err.message, "error");
    }
  };

  return (
    <div className="space-y-6">
      {/* Forms Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Add Medicine to Slot */}
        <form
          onSubmit={handleAddMedicine}
          className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs space-y-4"
        >
          <div className="flex items-center justify-between">
            <h2 className="text-base font-semibold text-slate-800 flex items-center gap-2">
              <Plus className="w-4 h-4 text-emerald-600" /> Add Medicine to Slot
            </h2>
            <span className="text-xs text-slate-500">Validates cold-chain rules</span>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <input
              type="text"
              required
              placeholder="Medicine Name (e.g. Insulin)"
              value={medForm.name}
              onChange={(e) => setMedForm({ ...medForm, name: e.target.value })}
              className="px-3 py-2 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-emerald-500"
            />
            <select
              value={medForm.medicine_type}
              onChange={(e) => setMedForm({ ...medForm, medicine_type: e.target.value })}
              className="px-3 py-2 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-emerald-500"
            >
              {MEDICINE_TYPES.map((t) => (
                <option key={t} value={t}>
                  {t}
                </option>
              ))}
            </select>
            <input
              type="number"
              step="0.01"
              min="0.01"
              required
              placeholder="Unit Price ($)"
              value={medForm.unit_price}
              onChange={(e) => setMedForm({ ...medForm, unit_price: e.target.value })}
              className="px-3 py-2 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-emerald-500"
            />
            <input
              type="number"
              min="0"
              required
              placeholder="Initial Quantity"
              value={medForm.quantity}
              onChange={(e) => setMedForm({ ...medForm, quantity: e.target.value })}
              className="px-3 py-2 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-emerald-500"
            />
            <select
              required
              value={medForm.slot_id}
              onChange={(e) => setMedForm({ ...medForm, slot_id: e.target.value })}
              className="px-3 py-2 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-emerald-500 sm:col-span-2"
            >
              <option value="">Select Storage Slot...</option>
              {allSlots.map((s) => (
                <option key={s.id} value={s.id}>
                  [{s.unitType === "REFRIGERATOR" ? "FRIDGE" : "RACK"}] {s.unitName} → Slot{" "}
                  {s.slot_code}
                </option>
              ))}
            </select>
          </div>

          <div className="flex flex-wrap items-center justify-between gap-3 pt-1">
            <label className="flex items-center gap-2 text-sm text-slate-700 cursor-pointer">
              <input
                type="checkbox"
                checked={medForm.requires_refrigeration}
                onChange={(e) =>
                  setMedForm({ ...medForm, requires_refrigeration: e.target.checked })
                }
                className="rounded border-slate-300 text-sky-600 focus:ring-sky-500"
              />
              <Snowflake className="w-4 h-4 text-sky-500" />
              Requires Refrigeration (2°C–8°C)
            </label>
            <button
              type="submit"
              className="px-4 py-2 bg-emerald-600 hover:bg-emerald-700 text-white text-sm font-medium rounded-lg transition cursor-pointer"
            >
              Save Medicine
            </button>
          </div>
        </form>

        {/* Add Storage Unit (Rack or Refrigerator) */}
        <form
          onSubmit={handleCreateUnit}
          className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs space-y-4"
        >
          <h2 className="text-base font-semibold text-slate-800 flex items-center gap-2">
            <Archive className="w-4 h-4 text-indigo-600" /> Add Rack or Refrigerator
          </h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <input
              type="text"
              required
              placeholder="Unit Name (e.g. Fridge 2)"
              value={unitForm.name}
              onChange={(e) => setUnitForm({ ...unitForm, name: e.target.value })}
              className="px-3 py-2 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
            />
            <select
              value={unitForm.unit_type}
              onChange={(e) => setUnitForm({ ...unitForm, unit_type: e.target.value })}
              className="px-3 py-2 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
            >
              <option value="RACK">Rack (Room Temp 15°C–25°C)</option>
              <option value="REFRIGERATOR">Refrigerator (Cold Chain 2°C–8°C)</option>
            </select>
            <input
              type="text"
              required
              placeholder="Slot codes (comma-separated, e.g. C1, C2, C3)"
              value={unitForm.slot_codes}
              onChange={(e) => setUnitForm({ ...unitForm, slot_codes: e.target.value })}
              className="px-3 py-2 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500 sm:col-span-2"
            />
          </div>
          <div className="flex justify-end">
            <button
              type="submit"
              className="px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-medium rounded-lg transition cursor-pointer"
            >
              Create Storage Unit
            </button>
          </div>
        </form>
      </div>

      {/* Storage Units & Slots Grid */}
      <div className="space-y-4">
        <h2 className="text-lg font-semibold text-slate-800">Racks & Refrigerators</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
          {storageUnits.map((unit) => {
            const isFridge = unit.unit_type === "REFRIGERATOR";
            return (
              <div
                key={unit.id}
                className={`rounded-xl border p-4 bg-white shadow-xs flex flex-col justify-between ${
                  isFridge ? "border-sky-200" : "border-slate-200"
                }`}
              >
                <div>
                  <div className="flex items-start justify-between mb-3 gap-2">
                    <div>
                      <h3 className="font-semibold text-slate-800 flex items-center gap-1.5">
                        {isFridge ? (
                          <Snowflake className="w-4 h-4 text-sky-500" />
                        ) : (
                          <Archive className="w-4 h-4 text-amber-600" />
                        )}
                        {unit.name}
                      </h3>
                      <p className="text-xs text-slate-500">{unit.temperature_range}</p>
                    </div>
                    <div className="flex items-center gap-1.5">
                      <span
                        className={`text-xs font-medium px-2 py-0.5 rounded-full ${
                          isFridge
                            ? "bg-sky-100 text-sky-700"
                            : "bg-amber-100 text-amber-700"
                        }`}
                      >
                        {unit.unit_type}
                      </span>
                      <button
                        type="button"
                        onClick={() => handleDeleteUnit(unit)}
                        title="Remove Rack / Refrigerator"
                        className="p-1 text-slate-400 hover:text-rose-600 cursor-pointer"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </div>
                  </div>

                  <div className="space-y-2">
                    {unit.slots.map((slot) => {
                      const slotMeds = medicines.filter((m) => m.slot_id === slot.id);
                      return (
                        <div
                          key={slot.id}
                          className="p-2.5 rounded-lg bg-slate-50 border border-slate-200/80"
                        >
                          <div className="flex items-center justify-between mb-1.5">
                            <span className="text-xs font-semibold text-slate-600">
                              Slot {slot.slot_code}
                            </span>
                            <button
                              type="button"
                              onClick={() => handleDeleteSlot(slot)}
                              title="Remove Slot"
                              className="p-0.5 text-slate-400 hover:text-rose-600 cursor-pointer"
                            >
                              <Trash2 className="w-3.5 h-3.5" />
                            </button>
                          </div>

                          {slotMeds.length === 0 ? (
                            <div className="text-xs text-slate-400 italic">Empty slot</div>
                          ) : (
                            <div className="space-y-1.5">
                              {slotMeds.map((med) => {
                                const isLow = med.quantity <= med.low_stock_threshold;
                                return (
                                  <div
                                    key={med.id}
                                    className="flex items-center justify-between text-xs bg-white p-2 rounded border border-slate-100 gap-2"
                                  >
                                    <div className="min-w-0">
                                      <div className="font-medium text-slate-800 flex items-center gap-1 truncate">
                                        {med.name}
                                        {isLow && (
                                          <AlertTriangle
                                            className="w-3.5 h-3.5 text-rose-500 shrink-0"
                                            title="Low stock"
                                          />
                                        )}
                                      </div>
                                      <div className="text-slate-500">
                                        {med.medicine_type} · ${med.unit_price.toFixed(2)}
                                      </div>
                                    </div>
                                    <div className="flex items-center gap-1 shrink-0">
                                      <span
                                        className={`font-semibold px-2 py-0.5 rounded ${
                                          isLow
                                            ? "bg-rose-100 text-rose-700"
                                            : "bg-emerald-100 text-emerald-700"
                                        }`}
                                      >
                                        {med.quantity} pcs
                                      </span>
                                      <button
                                        type="button"
                                        onClick={() => setRestockTarget(med)}
                                        className="p-1 text-slate-400 hover:text-emerald-600 cursor-pointer"
                                        title="Quick Restock"
                                      >
                                        <PackagePlus className="w-3.5 h-3.5" />
                                      </button>
                                      <button
                                        type="button"
                                        onClick={() =>
                                          setEditMed({
                                            id: med.id,
                                            name: med.name,
                                            medicine_type: med.medicine_type,
                                            requires_refrigeration: med.requires_refrigeration,
                                            unit_price: String(med.unit_price),
                                            quantity: String(med.quantity),
                                            low_stock_threshold: String(med.low_stock_threshold),
                                            slot_id: String(med.slot_id),
                                          })
                                        }
                                        className="p-1 text-slate-400 hover:text-indigo-600 cursor-pointer"
                                        title="Edit Medicine"
                                      >
                                        <Pencil className="w-3.5 h-3.5" />
                                      </button>
                                      <button
                                        type="button"
                                        onClick={() => handleDeleteMedicine(med)}
                                        className="p-1 text-slate-400 hover:text-rose-600 cursor-pointer"
                                        title="Remove Medicine"
                                      >
                                        <Trash2 className="w-3.5 h-3.5" />
                                      </button>
                                    </div>
                                  </div>
                                );
                              })}
                            </div>
                          )}
                        </div>
                      );
                    })}
                  </div>
                </div>

                {/* Add Slot inline */}
                <div className="mt-3 pt-3 border-t border-slate-100 flex gap-2">
                  <input
                    type="text"
                    placeholder="New slot code (e.g. A4)"
                    value={newSlotByUnit[unit.id] || ""}
                    onChange={(e) =>
                      setNewSlotByUnit((prev) => ({ ...prev, [unit.id]: e.target.value }))
                    }
                    className="flex-1 px-2.5 py-1 text-xs border border-slate-300 rounded-lg"
                  />
                  <button
                    type="button"
                    onClick={() => handleAddSlot(unit.id)}
                    className="px-2.5 py-1 text-xs font-medium bg-slate-800 hover:bg-slate-900 text-white rounded-lg cursor-pointer"
                  >
                    + Slot
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Restock Modal */}
      {restockTarget && (
        <div className="fixed inset-0 bg-slate-900/40 flex items-center justify-center z-50 p-4">
          <form
            onSubmit={handleRestock}
            className="bg-white rounded-xl p-5 w-full max-w-sm shadow-xl space-y-4"
          >
            <h3 className="font-semibold text-slate-800">
              Restock {restockTarget.name}
            </h3>
            <p className="text-xs text-slate-500">
              Current stock: {restockTarget.quantity} pcs
            </p>
            <input
              type="number"
              min="1"
              required
              value={restockQty}
              onChange={(e) => setRestockQty(e.target.value)}
              className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
            />
            <div className="flex justify-end gap-2">
              <button
                type="button"
                onClick={() => setRestockTarget(null)}
                className="px-3 py-1.5 text-sm text-slate-600 hover:bg-slate-100 rounded-lg cursor-pointer"
              >
                Cancel
              </button>
              <button
                type="submit"
                className="px-4 py-1.5 text-sm bg-emerald-600 text-white rounded-lg hover:bg-emerald-700 cursor-pointer"
              >
                Add Stock
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Edit Medicine Modal */}
      {editMed && (
        <div className="fixed inset-0 bg-slate-900/40 flex items-center justify-center z-50 p-4">
          <form
            onSubmit={handleUpdateMedicine}
            className="bg-white rounded-xl p-5 w-full max-w-md shadow-xl space-y-4"
          >
            <h3 className="font-semibold text-slate-800">Update Medicine</h3>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <label className="text-xs text-slate-600">
                Name
                <input
                  type="text"
                  required
                  value={editMed.name}
                  onChange={(e) => setEditMed({ ...editMed, name: e.target.value })}
                  className="mt-1 w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
                />
              </label>
              <label className="text-xs text-slate-600">
                Type
                <select
                  value={editMed.medicine_type}
                  onChange={(e) =>
                    setEditMed({ ...editMed, medicine_type: e.target.value })
                  }
                  className="mt-1 w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
                >
                  {MEDICINE_TYPES.map((t) => (
                    <option key={t} value={t}>
                      {t}
                    </option>
                  ))}
                </select>
              </label>
              <label className="text-xs text-slate-600">
                Unit Price ($)
                <input
                  type="number"
                  step="0.01"
                  min="0.01"
                  required
                  value={editMed.unit_price}
                  onChange={(e) =>
                    setEditMed({ ...editMed, unit_price: e.target.value })
                  }
                  className="mt-1 w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
                />
              </label>
              <label className="text-xs text-slate-600">
                Quantity
                <input
                  type="number"
                  min="0"
                  required
                  value={editMed.quantity}
                  onChange={(e) => setEditMed({ ...editMed, quantity: e.target.value })}
                  className="mt-1 w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
                />
              </label>
              <label className="text-xs text-slate-600">
                Low Stock Threshold
                <input
                  type="number"
                  min="0"
                  required
                  value={editMed.low_stock_threshold}
                  onChange={(e) =>
                    setEditMed({ ...editMed, low_stock_threshold: e.target.value })
                  }
                  className="mt-1 w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
                />
              </label>
              <label className="text-xs text-slate-600">
                Slot
                <select
                  value={editMed.slot_id}
                  onChange={(e) => setEditMed({ ...editMed, slot_id: e.target.value })}
                  className="mt-1 w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
                >
                  {allSlots.map((s) => (
                    <option key={s.id} value={s.id}>
                      [{s.unitType === "REFRIGERATOR" ? "FRIDGE" : "RACK"}] {s.unitName} →{" "}
                      {s.slot_code}
                    </option>
                  ))}
                </select>
              </label>
            </div>
            <label className="flex items-center gap-2 text-sm text-slate-700 cursor-pointer">
              <input
                type="checkbox"
                checked={editMed.requires_refrigeration}
                onChange={(e) =>
                  setEditMed({ ...editMed, requires_refrigeration: e.target.checked })
                }
                className="rounded border-slate-300 text-sky-600"
              />
              <Snowflake className="w-4 h-4 text-sky-500" />
              Requires Refrigeration (2°C–8°C)
            </label>
            <div className="flex justify-end gap-2">
              <button
                type="button"
                onClick={() => setEditMed(null)}
                className="px-3 py-1.5 text-sm text-slate-600 hover:bg-slate-100 rounded-lg cursor-pointer"
              >
                Cancel
              </button>
              <button
                type="submit"
                className="px-4 py-1.5 text-sm bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 cursor-pointer"
              >
                Save Changes
              </button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
}
