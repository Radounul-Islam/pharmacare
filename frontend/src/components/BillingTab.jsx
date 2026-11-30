import { useState } from "react";
import { Receipt, ShoppingCart, Trash2, AlertTriangle, Snowflake } from "lucide-react";
import { api } from "../api";

export default function BillingTab({ medicines, bills, onRefresh, onNotify }) {
  const [cart, setCart] = useState([]);
  const [discountPercent, setDiscountPercent] = useState("0");
  const [taxPercent, setTaxPercent] = useState("5");
  const [latestBill, setLatestBill] = useState(null);

  const addToCart = (med) => {
    setCart((prev) => {
      const existing = prev.find((i) => i.medicine_id === med.id);
      if (existing) {
        if (existing.quantity >= med.quantity) {
          onNotify(`Only ${med.quantity} units available for ${med.name}.`, "error");
          return prev;
        }
        return prev.map((i) =>
          i.medicine_id === med.id ? { ...i, quantity: i.quantity + 1 } : i
        );
      }
      if (med.quantity <= 0) {
        onNotify(`${med.name} is out of stock.`, "error");
        return prev;
      }
      return [
        ...prev,
        {
          medicine_id: med.id,
          name: med.name,
          unit_price: med.unit_price,
          max_qty: med.quantity,
          quantity: 1,
        },
      ];
    });
  };

  const updateCartQty = (id, qty) => {
    const num = Math.max(1, parseInt(qty || "1", 10));
    setCart((prev) =>
      prev.map((i) =>
        i.medicine_id === id ? { ...i, quantity: Math.min(num, i.max_qty) } : i
      )
    );
  };

  const removeFromCart = (id) => {
    setCart((prev) => prev.filter((i) => i.medicine_id !== id));
  };

  const subtotal = cart.reduce((sum, i) => sum + i.unit_price * i.quantity, 0);
  const discRate = parseFloat(discountPercent || "0") / 100;
  const taxRate = parseFloat(taxPercent || "0") / 100;
  const discountAmt = subtotal * discRate;
  const taxAmt = (subtotal - discountAmt) * taxRate;
  const estimatedTotal = subtotal - discountAmt + taxAmt;

  const handleCheckout = async () => {
    if (cart.length === 0) return;
    try {
      const bill = await api.createSale({
        items: cart.map((i) => ({ medicine_id: i.medicine_id, quantity: i.quantity })),
        discount_percent: parseFloat(discountPercent || "0"),
        tax_percent: parseFloat(taxPercent || "0"),
      });
      setLatestBill(bill);
      setCart([]);
      onNotify(`Bill ${bill.bill_number} generated!`, "success");
      onRefresh();
    } catch (err) {
      onNotify(err.message, "error");
    }
  };

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Available Medicines */}
        <div className="lg:col-span-2 bg-white rounded-xl border border-slate-200 p-5 shadow-xs">
          <h2 className="text-base font-semibold text-slate-800 mb-4">
            Select Medicines to Sell
          </h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            {medicines.map((med) => (
              <div
                key={med.id}
                className="flex items-center justify-between p-3 rounded-lg border border-slate-200 hover:border-emerald-300 transition"
              >
                <div>
                  <div className="font-medium text-sm text-slate-800 flex items-center gap-1.5">
                    {med.name}
                    {med.requires_refrigeration && (
                      <Snowflake className="w-3.5 h-3.5 text-sky-500" />
                    )}
                  </div>
                  <div className="text-xs text-slate-500">
                    {med.storage_unit_name} ({med.slot_code}) · Stock: {med.quantity}
                  </div>
                  <div className="text-sm font-semibold text-emerald-700 mt-0.5">
                    ${med.unit_price.toFixed(2)}
                  </div>
                </div>
                <button
                  type="button"
                  disabled={med.quantity <= 0}
                  onClick={() => addToCart(med)}
                  className="px-3 py-1.5 text-xs font-medium bg-emerald-600 hover:bg-emerald-700 disabled:bg-slate-300 text-white rounded-lg cursor-pointer"
                >
                  + Add
                </button>
              </div>
            ))}
          </div>
        </div>

        {/* Cart & Checkout */}
        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs space-y-4 h-fit">
          <h2 className="text-base font-semibold text-slate-800 flex items-center gap-2">
            <ShoppingCart className="w-4 h-4 text-emerald-600" /> Current Bill
          </h2>

          {cart.length === 0 ? (
            <p className="text-sm text-slate-400 italic py-4 text-center">
              Cart is empty. Add medicines from the left.
            </p>
          ) : (
            <div className="space-y-2.5">
              {cart.map((item) => (
                <div
                  key={item.medicine_id}
                  className="flex items-center justify-between gap-2 text-sm border-b border-slate-100 pb-2"
                >
                  <div className="min-w-0 flex-1">
                    <div className="font-medium text-slate-800 truncate">{item.name}</div>
                    <div className="text-xs text-slate-500">
                      ${item.unit_price.toFixed(2)} each
                    </div>
                  </div>
                  <input
                    type="number"
                    min="1"
                    max={item.max_qty}
                    value={item.quantity}
                    onChange={(e) => updateCartQty(item.medicine_id, e.target.value)}
                    className="w-16 px-2 py-1 text-xs border border-slate-300 rounded"
                  />
                  <div className="w-16 text-right font-medium">
                    ${(item.unit_price * item.quantity).toFixed(2)}
                  </div>
                  <button
                    type="button"
                    onClick={() => removeFromCart(item.medicine_id)}
                    className="text-slate-400 hover:text-rose-500 cursor-pointer"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              ))}

              <div className="grid grid-cols-2 gap-2 pt-2">
                <label className="text-xs text-slate-600">
                  Discount (%)
                  <input
                    type="number"
                    min="0"
                    max="50"
                    value={discountPercent}
                    onChange={(e) => setDiscountPercent(e.target.value)}
                    className="mt-1 w-full px-2 py-1 border border-slate-300 rounded text-sm"
                  />
                </label>
                <label className="text-xs text-slate-600">
                  Tax (%)
                  <input
                    type="number"
                    min="0"
                    max="30"
                    value={taxPercent}
                    onChange={(e) => setTaxPercent(e.target.value)}
                    className="mt-1 w-full px-2 py-1 border border-slate-300 rounded text-sm"
                  />
                </label>
              </div>

              <div className="space-y-1 text-sm pt-2 border-t border-slate-200">
                <div className="flex justify-between text-slate-600">
                  <span>Subtotal</span>
                  <span>${subtotal.toFixed(2)}</span>
                </div>
                <div className="flex justify-between text-slate-600">
                  <span>Discount</span>
                  <span>-${discountAmt.toFixed(2)}</span>
                </div>
                <div className="flex justify-between text-slate-600">
                  <span>Tax</span>
                  <span>+${taxAmt.toFixed(2)}</span>
                </div>
                <div className="flex justify-between font-bold text-slate-900 text-base pt-1">
                  <span>Total</span>
                  <span>${estimatedTotal.toFixed(2)}</span>
                </div>
              </div>

              <button
                type="button"
                onClick={handleCheckout}
                className="w-full py-2.5 bg-emerald-600 hover:bg-emerald-700 text-white font-medium rounded-lg transition cursor-pointer"
              >
                Complete Sale & Generate Bill
              </button>
            </div>
          )}
        </div>
      </div>

      {/* Latest Generated Bill Receipt */}
      {latestBill && (
        <div className="bg-emerald-50/70 border border-emerald-200 rounded-xl p-5 space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="font-semibold text-emerald-900 flex items-center gap-2">
              <Receipt className="w-4 h-4" /> Generated Bill: {latestBill.bill_number}
            </h3>
            <span className="text-sm font-bold text-emerald-800">
              Total Paid: ${latestBill.total_amount.toFixed(2)}
            </span>
          </div>
          {latestBill.low_stock_alerts?.length > 0 && (
            <div className="bg-amber-50 border border-amber-300 rounded-lg p-3 space-y-1">
              {latestBill.low_stock_alerts.map((alert, idx) => (
                <div
                  key={idx}
                  className="text-xs font-medium text-amber-900 flex items-center gap-1.5"
                >
                  <AlertTriangle className="w-4 h-4 text-amber-600 shrink-0" />
                  {alert}
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Recent Bills Table */}
      <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs">
        <h3 className="text-base font-semibold text-slate-800 mb-3">Recent Bills</h3>
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="text-xs text-slate-500 uppercase bg-slate-50">
              <tr>
                <th className="px-3 py-2">Bill #</th>
                <th className="px-3 py-2">Items</th>
                <th className="px-3 py-2">Subtotal</th>
                <th className="px-3 py-2">Discount</th>
                <th className="px-3 py-2">Tax</th>
                <th className="px-3 py-2">Total</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {bills.map((b) => (
                <tr key={b.id}>
                  <td className="px-3 py-2 font-medium text-slate-800">{b.bill_number}</td>
                  <td className="px-3 py-2 text-slate-600">
                    {b.items.map((i) => `${i.medicine_name} (×${i.quantity})`).join(", ")}
                  </td>
                  <td className="px-3 py-2">${b.subtotal.toFixed(2)}</td>
                  <td className="px-3 py-2">-${b.discount_amount.toFixed(2)}</td>
                  <td className="px-3 py-2">+${b.tax_amount.toFixed(2)}</td>
                  <td className="px-3 py-2 font-semibold text-emerald-700">
                    ${b.total_amount.toFixed(2)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

