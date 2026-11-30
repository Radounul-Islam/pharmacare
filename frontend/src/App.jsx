import { useCallback, useEffect, useState } from "react";
import { Pill, Archive, Receipt, BarChart3 } from "lucide-react";
import { api } from "./api";
import InventoryTab from "./components/InventoryTab";
import BillingTab from "./components/BillingTab";
import AnalyticsTab from "./components/AnalyticsTab";

export default function App() {
  const [activeTab, setActiveTab] = useState("inventory");
  const [storageUnits, setStorageUnits] = useState([]);
  const [medicines, setMedicines] = useState([]);
  const [bills, setBills] = useState([]);
  const [toast, setToast] = useState(null);

  const notify = useCallback((message, type = "success") => {
    setToast({ message, type });
    setTimeout(() => setToast(null), 4000);
  }, []);

  const refreshAll = useCallback(async () => {
    try {
      const [units, meds, billList] = await Promise.all([
        api.getStorageUnits(),
        api.getMedicines(),
        api.getBills(),
      ]);
      setStorageUnits(units);
      setMedicines(meds);
      setBills(billList);
    } catch (err) {
      notify(err.message, "error");
    }
  }, [notify]);

  useEffect(() => {
    refreshAll();
  }, [refreshAll]);

  const tabs = [
    { id: "inventory", label: "Inventory & Slots", icon: Archive },
    { id: "billing", label: "Sell & Billing", icon: Receipt },
    { id: "analytics", label: "Daily & Top Sales", icon: BarChart3 },
  ];

  return (
    <div className="min-h-screen bg-slate-50">
      {/* Header */}
      <header className="bg-white border-b border-slate-200 sticky top-0 z-30">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="w-9 h-9 rounded-lg bg-emerald-600 text-white flex items-center justify-center">
              <Pill className="w-5 h-5" />
            </div>
            <div>
              <h1 className="text-lg font-bold text-slate-900 leading-tight">PharmaCare</h1>
              <p className="text-xs text-slate-500">Inventory, Cold-Chain & Billing</p>
            </div>
          </div>

          <nav className="flex items-center gap-1.5">
            {tabs.map((t) => {
              const Icon = t.icon;
              const active = activeTab === t.id;
              return (
                <button
                  key={t.id}
                  type="button"
                  onClick={() => setActiveTab(t.id)}
                  className={`flex items-center gap-1.5 px-3.5 py-2 rounded-lg text-sm font-medium transition cursor-pointer ${
                    active
                      ? "bg-emerald-50 text-emerald-700"
                      : "text-slate-600 hover:bg-slate-100"
                  }`}
                >
                  <Icon className="w-4 h-4" />
                  <span className="hidden sm:inline">{t.label}</span>
                </button>
              );
            })}
          </nav>
        </div>
      </header>

      {/* Toast Notification */}
      {toast && (
        <div className="max-w-7xl mx-auto px-4 sm:px-6 pt-4">
          <div
            className={`px-4 py-2.5 rounded-lg text-sm font-medium border ${
              toast.type === "error"
                ? "bg-rose-50 border-rose-200 text-rose-800"
                : "bg-emerald-50 border-emerald-200 text-emerald-800"
            }`}
          >
            {toast.message}
          </div>
        </div>
      )}

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 py-6">
        {activeTab === "inventory" && (
          <InventoryTab
            storageUnits={storageUnits}
            medicines={medicines}
            onRefresh={refreshAll}
            onNotify={notify}
          />
        )}
        {activeTab === "billing" && (
          <BillingTab
            medicines={medicines}
            bills={bills}
            onRefresh={refreshAll}
            onNotify={notify}
          />
        )}
        {activeTab === "analytics" && <AnalyticsTab />}
      </main>
    </div>
  );
}

