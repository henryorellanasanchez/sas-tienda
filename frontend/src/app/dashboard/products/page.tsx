"use client";
import { useEffect, useState } from "react";
import api from "@/lib/api";
import toast from "react-hot-toast";
import { Plus, Search, Edit, Trash2, AlertTriangle } from "lucide-react";

interface Product {
  id: string;
  nombre: string;
  precio: number;
  stock: number;
  codigo: string | null;
  stock_minimo: number;
  activo: boolean;
  categoria?: { nombre: string } | null;
}

export default function ProductsPage() {
  const [products, setProducts] = useState<Product[]>([]);
  const [search, setSearch] = useState("");
  const [showModal, setShowModal] = useState(false);
  const [editing, setEditing] = useState<Product | null>(null);
  const [form, setForm] = useState({ nombre: "", precio: "", stock: "0", codigo: "", stock_minimo: "5" });

  const fetchProducts = async (q = "") => {
    try {
      const res = await api.get(`/products?q=${q}&solo_activos=false`);
      setProducts(res.data);
    } catch { toast.error("Error al cargar productos"); }
  };

  useEffect(() => { fetchProducts(); }, []);

  const openCreate = () => {
    setEditing(null);
    setForm({ nombre: "", precio: "", stock: "0", codigo: "", stock_minimo: "5" });
    setShowModal(true);
  };

  const openEdit = (p: Product) => {
    setEditing(p);
    setForm({ nombre: p.nombre, precio: String(p.precio), stock: String(p.stock), codigo: p.codigo || "", stock_minimo: String(p.stock_minimo) });
    setShowModal(true);
  };

  const handleSave = async () => {
    const body = { nombre: form.nombre, precio: parseFloat(form.precio), stock: parseInt(form.stock), codigo: form.codigo || null, stock_minimo: parseInt(form.stock_minimo) };
    try {
      if (editing) {
        await api.put(`/products/${editing.id}`, body);
        toast.success("Producto actualizado");
      } else {
        await api.post("/products", body);
        toast.success("Producto creado");
      }
      setShowModal(false);
      fetchProducts(search);
    } catch (e: any) { toast.error(e?.response?.data?.detail || "Error"); }
  };

  const handleDelete = async (id: string) => {
    if (!confirm("¿Desactivar este producto?")) return;
    try {
      await api.delete(`/products/${id}`);
      toast.success("Producto desactivado");
      fetchProducts(search);
    } catch { toast.error("Error al desactivar"); }
  };

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Productos</h1>
        <button onClick={openCreate} className="btn-primary flex items-center gap-2">
          <Plus size={16} /> Nuevo producto
        </button>
      </div>

      <div className="relative">
        <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
        <input
          className="input pl-9"
          placeholder="Buscar por nombre o código..."
          value={search}
          onChange={(e) => { setSearch(e.target.value); fetchProducts(e.target.value); }}
        />
      </div>

      <div className="card p-0 overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-gray-50">
            <tr>
              {["Código", "Nombre", "Precio", "Stock", "Estado", "Acciones"].map((h) => (
                <th key={h} className="text-left px-4 py-3 font-medium text-gray-600">{h}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {products.map((p) => (
              <tr key={p.id} className="border-t hover:bg-gray-50">
                <td className="px-4 py-3 text-gray-500">{p.codigo || "-"}</td>
                <td className="px-4 py-3 font-medium flex items-center gap-1">
                  {p.nombre}
                  {p.stock <= p.stock_minimo && <AlertTriangle size={14} className="text-amber-500" />}
                </td>
                <td className="px-4 py-3">${p.precio.toFixed(2)}</td>
                <td className="px-4 py-3">
                  <span className={p.stock <= p.stock_minimo ? "text-red-600 font-medium" : ""}>{p.stock}</span>
                </td>
                <td className="px-4 py-3">
                  <span className={`badge ${p.activo ? "bg-green-100 text-green-700" : "bg-gray-100 text-gray-500"}`}>
                    {p.activo ? "Activo" : "Inactivo"}
                  </span>
                </td>
                <td className="px-4 py-3">
                  <div className="flex gap-2">
                    <button onClick={() => openEdit(p)} className="p-1.5 rounded hover:bg-gray-100 text-gray-600"><Edit size={15} /></button>
                    <button onClick={() => handleDelete(p.id)} className="p-1.5 rounded hover:bg-red-50 text-red-500"><Trash2 size={15} /></button>
                  </div>
                </td>
              </tr>
            ))}
            {products.length === 0 && (
              <tr><td colSpan={6} className="text-center py-8 text-gray-400">No hay productos</td></tr>
            )}
          </tbody>
        </table>
      </div>

      {showModal && (
        <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50">
          <div className="bg-white rounded-xl p-6 w-full max-w-md shadow-xl">
            <h2 className="text-lg font-bold mb-4">{editing ? "Editar producto" : "Nuevo producto"}</h2>
            <div className="space-y-3">
              {[
                { label: "Nombre *", key: "nombre", type: "text" },
                { label: "Precio *", key: "precio", type: "number" },
                { label: "Stock", key: "stock", type: "number" },
                { label: "Código", key: "codigo", type: "text" },
                { label: "Stock mínimo", key: "stock_minimo", type: "number" },
              ].map(({ label, key, type }) => (
                <div key={key}>
                  <label className="block text-sm font-medium text-gray-700 mb-1">{label}</label>
                  <input
                    type={type}
                    className="input"
                    value={form[key as keyof typeof form]}
                    onChange={(e) => setForm({ ...form, [key]: e.target.value })}
                  />
                </div>
              ))}
            </div>
            <div className="flex gap-3 mt-5">
              <button onClick={() => setShowModal(false)} className="btn-secondary flex-1">Cancelar</button>
              <button onClick={handleSave} className="btn-primary flex-1">Guardar</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
