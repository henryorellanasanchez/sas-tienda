"use client";
import { useEffect, useState } from "react";
import api from "@/lib/api";
import toast from "react-hot-toast";
import { Plus, ArrowUp, ArrowDown, RefreshCw } from "lucide-react";

interface Movement {
  id: string;
  producto_id: string;
  tipo: "entrada" | "salida" | "ajuste";
  cantidad: number;
  stock_anterior: number;
  stock_nuevo: number;
  motivo: string | null;
  fecha: string;
}

interface Product { id: string; nombre: string; stock: number; }

export default function InventoryPage() {
  const [movements, setMovements] = useState<Movement[]>([]);
  const [products, setProducts] = useState<Product[]>([]);
  const [showModal, setShowModal] = useState(false);
  const [form, setForm] = useState({ producto_id: "", tipo: "entrada", cantidad: "1", motivo: "" });

  const loadData = async () => {
    try {
      const [mov, prod] = await Promise.all([
        api.get("/inventory"),
        api.get("/products"),
      ]);
      setMovements(mov.data);
      setProducts(prod.data);
    } catch { toast.error("Error al cargar datos"); }
  };

  useEffect(() => { loadData(); }, []);

  const handleRegister = async () => {
    try {
      await api.post("/inventory", {
        producto_id: form.producto_id,
        tipo: form.tipo,
        cantidad: parseInt(form.cantidad),
        motivo: form.motivo || null,
      });
      toast.success("Movimiento registrado");
      setShowModal(false);
      loadData();
    } catch (e: any) { toast.error(e?.response?.data?.detail || "Error"); }
  };

  const tipoStyles: Record<string, string> = {
    entrada: "bg-green-100 text-green-700",
    salida: "bg-red-100 text-red-700",
    ajuste: "bg-yellow-100 text-yellow-700",
  };

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Inventario (Kardex)</h1>
        <button onClick={() => setShowModal(true)} className="btn-primary flex items-center gap-2">
          <Plus size={16} /> Registrar movimiento
        </button>
      </div>

      <div className="card p-0 overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-gray-50">
            <tr>
              {["Fecha", "Tipo", "Cantidad", "Stock Ant.", "Stock Nuevo", "Motivo"].map((h) => (
                <th key={h} className="text-left px-4 py-3 font-medium text-gray-600">{h}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {movements.map((m) => (
              <tr key={m.id} className="border-t hover:bg-gray-50">
                <td className="px-4 py-3 text-gray-500">{new Date(m.fecha).toLocaleString("es-EC")}</td>
                <td className="px-4 py-3">
                  <span className={`badge ${tipoStyles[m.tipo]}`}>{m.tipo}</span>
                </td>
                <td className="px-4 py-3 flex items-center gap-1">
                  {m.tipo === "entrada" ? <ArrowUp size={14} className="text-green-600" /> : <ArrowDown size={14} className="text-red-600" />}
                  {m.cantidad}
                </td>
                <td className="px-4 py-3">{m.stock_anterior}</td>
                <td className="px-4 py-3 font-medium">{m.stock_nuevo}</td>
                <td className="px-4 py-3 text-gray-500">{m.motivo || "-"}</td>
              </tr>
            ))}
            {movements.length === 0 && (
              <tr><td colSpan={6} className="text-center py-8 text-gray-400">Sin movimientos</td></tr>
            )}
          </tbody>
        </table>
      </div>

      {showModal && (
        <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50">
          <div className="bg-white rounded-xl p-6 w-full max-w-md shadow-xl">
            <h2 className="text-lg font-bold mb-4">Registrar movimiento</h2>
            <div className="space-y-3">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Producto *</label>
                <select className="input" value={form.producto_id} onChange={(e) => setForm({ ...form, producto_id: e.target.value })}>
                  <option value="">Seleccionar producto...</option>
                  {products.map((p) => <option key={p.id} value={p.id}>{p.nombre} (stock: {p.stock})</option>)}
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Tipo *</label>
                <select className="input" value={form.tipo} onChange={(e) => setForm({ ...form, tipo: e.target.value })}>
                  <option value="entrada">Entrada</option>
                  <option value="salida">Salida</option>
                  <option value="ajuste">Ajuste</option>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Cantidad *</label>
                <input type="number" className="input" min="1" value={form.cantidad} onChange={(e) => setForm({ ...form, cantidad: e.target.value })} />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Motivo</label>
                <input className="input" value={form.motivo} onChange={(e) => setForm({ ...form, motivo: e.target.value })} placeholder="Opcional" />
              </div>
            </div>
            <div className="flex gap-3 mt-5">
              <button onClick={() => setShowModal(false)} className="btn-secondary flex-1">Cancelar</button>
              <button onClick={handleRegister} className="btn-primary flex-1">Registrar</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
