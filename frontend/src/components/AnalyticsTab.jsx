import { useEffect, useState } from "react";
import { BarChart3, TrendingUp, DollarSign, PackageCheck, AlertCircle } from "lucide-react";
import { api } from "../api";

export default function AnalyticsTab() {
  const [period, setPeriod] = useState("day");
  const [daily, setDaily] = useState(null);
  const [summary, setSummary] = useState(null);

  useEffect(() => {
    api.getDailySales().then(setDaily).catch(() => {});
  }, []);

  useEffect(() => {
    api.getSalesSummary(period).then(setSummary).catch(() => {});
  }, [period]);

  return (
    <div className="space-y-6">
      {/* Daily KPIs */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs">
          <div className="text-xs font-medium text-slate-500 flex items-center gap-1.5">
            <DollarSign className="w-4 h-4 text-emerald-600" /> Today&apos;s Revenue
          </div>
          <div className="text-2xl font-bold text-slate-900 mt-1">
            ${daily ? daily.total_revenue.toFixed(2) : "0.00"}
          </div>
          <div className="text-xs text-slate-400 mt-1">{daily?.date || "Today"}</div>
        </div>

        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs">
          <div className="text-xs font-medium text-slate-500 flex items-center gap-1.5">
            <PackageCheck className="w-4 h-4 text-indigo-600" /> Units Sold Today
          </div>
          <div className="text-2xl font-bold text-slate-900 mt-1">
            {daily ? daily.total_units_sold : 0} pcs
          </div>
          <div className="text-xs text-slate-400 mt-1">
            Across {daily ? daily.total_bills : 0} bills
          </div>
        </div>

        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs">
          <div className="text-xs font-medium text-slate-500 flex items-center gap-1.5">
            <TrendingUp className="w-4 h-4 text-amber-600" /> {period.toUpperCase()} Revenue
          </div>
          <div className="text-2xl font-bold text-slate-900 mt-1">
            ${summary ? summary.total_revenue.toFixed(2) : "0.00"}
          </div>
          <div className="text-xs text-slate-400 mt-1">
            {summary ? summary.total_units_sold : 0} units sold
          </div>
        </div>
      </div>

      {/* Most Sold Medicines (Day / Week / Month) */}
      <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-base font-semibold text-slate-800 flex items-center gap-2">
              <BarChart3 className="w-4 h-4 text-indigo-600" /> Most Sold Medicines & Restock Insights
            </h2>
            <p className="text-xs text-slate-500">
              Ranked by units sold to guide stock replenishment
            </p>
          </div>
          <div className="inline-flex rounded-lg border border-slate-200 p-1 bg-slate-50">
            {["day", "week", "month"].map((p) => (
              <button
                key={p}
                type="button"
                onClick={() => setPeriod(p)}
                className={`px-3 py-1 text-xs font-medium rounded-md capitalize transition cursor-pointer ${
                  period === p
                    ? "bg-white text-indigo-700 shadow-xs"
                    : "text-slate-600 hover:text-slate-900"
                }`}
              >
                {p}
              </button>
            ))}
          </div>
        </div>

        {!summary || summary.top_medicines.length === 0 ? (
          <div className="text-sm text-slate-400 italic py-8 text-center">
            No sales recorded for this {period} yet. Complete a sale in the Billing tab to see analytics.
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="text-xs text-slate-500 uppercase bg-slate-50">
                <tr>
                  <th className="px-3 py-2">Rank</th>
                  <th className="px-3 py-2">Medicine</th>
                  <th className="px-3 py-2">Type</th>
                  <th className="px-3 py-2">Units Sold</th>
                  <th className="px-3 py-2">Revenue</th>
                  <th className="px-3 py-2">Current Stock</th>
                  <th className="px-3 py-2">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {summary.top_medicines.map((item, idx) => (
                  <tr key={item.medicine_id}>
                    <td className="px-3 py-2 font-semibold text-slate-500">#{idx + 1}</td>
                    <td className="px-3 py-2 font-medium text-slate-800">
                      {item.medicine_name}
                    </td>
                    <td className="px-3 py-2 text-slate-600">{item.medicine_type}</td>
                    <td className="px-3 py-2 font-semibold text-indigo-700">
                      {item.total_quantity_sold} pcs
                    </td>
                    <td className="px-3 py-2 font-medium text-emerald-700">
                      ${item.total_revenue.toFixed(2)}
                    </td>
                    <td className="px-3 py-2">{item.current_stock} pcs</td>
                    <td className="px-3 py-2">
                      {item.needs_restock ? (
                        <span className="inline-flex items-center gap-1 text-xs font-medium px-2 py-0.5 rounded-full bg-rose-100 text-rose-700">
                          <AlertCircle className="w-3 h-3" /> Increase Stock
                        </span>
                      ) : (
                        <span className="inline-flex items-center text-xs font-medium px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-700">
                          Healthy
                        </span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}

