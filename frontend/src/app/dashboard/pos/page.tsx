"use client";
import { useEffect, useState } from "react";
import api from "@/lib/api";
import { useCartStore } from "@/store/cart";
import toast from "react-hot-toast";
import { Search, Plus, Minus, Trash2, ShoppingCart, CreditCard } from "lucide-react";

interface Product { id: string; nombre: string; precio: number; stock: number; codigo: string | null; }
interface Client { id: string; nombre: string; cedula_ruc: string | null; }

export default function POSPage() {
  const [products, setProducts] = useState<Product[]>([]);
  const [clients, setClients] = useState<Client[]>([]);
  const [search, setSearch] = useState("");
  const [montoRecibido, setMontoRecibido] = useState("");
  const [loading, setLoading] = useState(false);
  const { items, clienteId, metodoPago, addItem, removeItem, updateQuantity, setCliente, setMetodoPago, clearCart, subtotal, total } = useCartStore();

  useEffect(() => {
    api.get("/products").then((r) => setProducts(r.data));
    api.get("/clients").then((r) => setClients(r.data));
  }, []);

  const filtered = products.filter((p) =>
    p.nombre.toLowerCase().includes(search.toLowerCase()) ||
    (p.codigo && p.codigo.toLowerCase().includes(search.toLowerCase()))
  );

  const handleCheckout = async () => {
    if (items.length === 0) { toast.error("El carrito está vacío"); return; }
    setLoading(true);
    try {
      const saleData = {
        cliente_id: clienteId || null,
        metodo_pago: metodoPago,
        monto_recibido: montoRecibido ? parseFloat(montoRecibido) : null,
        detalles: items.map((i) => ({
          producto_id: i.producto_id,
          cantidad: i.cantidad,
          precio_unitario: i.precio_unitario,
        })),
      };
      const res = await api.post("/sales", saleData);
      toast.success(`Venta completada. Total: $${parseFloat(res.data.total).toFixed(2)}`);
      if (res.data.vuelto) toast.success(`Vuelto: $${parseFloat(res.data.vuelto).toFixed(2)}`);
      clearCart();
      setMontoRecibido("");
      // Refrescar productos
      api.get("/products").then((r) => setProducts(r.data));
    } catch (e: any) {
      toast.error(e?.response?.data?.detail || "Error al procesar venta");
    } finally {
      setLoading(false);
    }
  };

  const impuestoPct = 12;
  const sub = subtotal();
  const imp = sub * impuestoPct / 100;
  const tot = sub + imp;
  const vuelto = montoRecibido ? parseFloat(montoRecibido) - tot : null;

  return (
    <div className="flex flex-col lg:flex-row gap-4 h-full">
      {/* Panel izquierdo: productos */}
      <div className="flex-1 space-y-3">
        <h1 className="text-xl font-bold flex items-center gap-2"><ShoppingCart size={22} /> Punto de Venta</h1>
        <div className="relative">
          <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
          <input className="input pl-9" placeholder="Buscar producto o código..." value={search} onChange={(e) => setSearch(e.target.value)} />
        </div>
        <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 max-h-[60vh] overflow-y-auto">
          {filtered.map((p) => (
            <button
              key={p.id}
              onClick={() => { if (p.stock > 0) addItem(p); else toast.error("Sin stock"); }}
              className="card text-left hover:shadow-md transition-shadow p-3 border-2 hover:border-primary-300"
            >
              <p className="font-medium text-sm truncate">{p.nombre}</p>
              <p className="text-primary-600 font-bold">${p.precio.toFixed(2)}</p>
              <p className={`text-xs ${p.stock <= 5 ? "text-red-500" : "text-gray-400"}`}>Stock: {p.stock}</p>
            </button>
          ))}
        </div>
      </div>

      {/* Panel derecho: carrito */}
      <div className="w-full lg:w-80 space-y-3">
        <div className="card p-4 space-y-3">
          <h2 className="font-bold text-gray-700">Carrito</h2>

          {items.length === 0 ? (
            <p className="text-gray-400 text-sm text-center py-4">Vacío</p>
          ) : (
            <div className="space-y-2 max-h-48 overflow-y-auto">
              {items.map((item) => (
                <div key={item.producto_id} className="flex items-center gap-2 text-sm">
                  <div className="flex-1 min-w-0">
                    <p className="truncate font-medium">{item.nombre}</p>
                    <p className="text-gray-500">${item.precio_unitario.toFixed(2)}</p>
                  </div>
                  <div className="flex items-center gap-1">
                    <button onClick={() => updateQuantity(item.producto_id, item.cantidad - 1)} className="p-0.5 rounded hover:bg-gray-100"><Minus size={12} /></button>
                    <span className="w-6 text-center">{item.cantidad}</span>
                    <button onClick={() => updateQuantity(item.producto_id, item.cantidad + 1)} className="p-0.5 rounded hover:bg-gray-100"><Plus size={12} /></button>
                  </div>
                  <span className="text-primary-700 font-medium w-16 text-right">${item.subtotal.toFixed(2)}</span>
                  <button onClick={() => removeItem(item.producto_id)} className="text-red-400 hover:text-red-600"><Trash2 size={13} /></button>
                </div>
              ))}
            </div>
          )}

          <div className="border-t pt-3 space-y-1 text-sm">
            <div className="flex justify-between text-gray-600"><span>Subtotal:</span><span>${sub.toFixed(2)}</span></div>
            <div className="flex justify-between text-gray-600"><span>IVA (12%):</span><span>${imp.toFixed(2)}</span></div>
            <div className="flex justify-between font-bold text-lg"><span>Total:</span><span className="text-primary-700">${tot.toFixed(2)}</span></div>
          </div>

          {/* Cliente */}
          <div>
            <label className="block text-xs font-medium text-gray-600 mb-1">Cliente (opcional)</label>
            <select className="input text-sm" value={clienteId || ""} onChange={(e) => setCliente(e.target.value || null)}>
              <option value="">Consumidor final</option>
              {clients.map((c) => <option key={c.id} value={c.id}>{c.nombre}</option>)}
            </select>
          </div>

          {/* Método de pago */}
          <div>
            <label className="block text-xs font-medium text-gray-600 mb-1">Método de pago</label>
            <div className="flex gap-2">
              {(["efectivo", "tarjeta", "transferencia"] as const).map((m) => (
                <button
                  key={m}
                  onClick={() => setMetodoPago(m)}
                  className={`flex-1 py-1.5 text-xs rounded-lg border capitalize transition-colors ${metodoPago === m ? "bg-primary-600 text-white border-primary-600" : "hover:border-primary-300"}`}
                >
                  {m}
                </button>
              ))}
            </div>
          </div>

          {metodoPago === "efectivo" && (
            <div>
              <label className="block text-xs font-medium text-gray-600 mb-1">Monto recibido</label>
              <input type="number" className="input text-sm" value={montoRecibido} onChange={(e) => setMontoRecibido(e.target.value)} placeholder={`$${tot.toFixed(2)}`} />
              {vuelto !== null && vuelto >= 0 && (
                <p className="text-green-600 text-sm font-medium mt-1">Vuelto: ${vuelto.toFixed(2)}</p>
              )}
            </div>
          )}

          <button onClick={handleCheckout} disabled={loading || items.length === 0} className="btn-primary w-full flex items-center justify-center gap-2">
            <CreditCard size={16} />
            {loading ? "Procesando..." : "Cobrar"}
          </button>

          {items.length > 0 && (
            <button onClick={clearCart} className="btn-secondary w-full text-sm">Limpiar carrito</button>
          )}
        </div>
      </div>
    </div>
  );
}
