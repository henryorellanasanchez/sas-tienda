"use client";
import { useEffect, useState } from "react";
import api from "@/lib/api";
import toast from "react-hot-toast";
import { Plus, Search, Edit, Trash2 } from "lucide-react";

interface Client {
  id: string; nombre: string; cedula_ruc: string | null;
  telefono: string | null; email: string | null; activo: boolean;
}

export default function ClientsPage() {
  const [clients, setClients] = useState<Client[]>([]);
  const [search, setSearch] = useState("");
  const [showModal, setShowModal] = useState(false);
  const [editing, setEditing] = useState<Client | null>(null);
  const [form, setForm] = useState({ nombre: "", cedula_ruc: "", telefono: "", email: "" });

  const fetchClients = async (q = "") => {
    try { const res = await api.get(`/clients?q=${q}`); setClients(res.data); }
    catch { toast.error("Error al cargar clientes"); }
  };

  useEffect(() => { fetchClients(); }, []);

  const openCreate = () => {
    setEditing(null);
    setForm({ nombre: "", cedula_ruc: "", telefono: "", email: "" });
    setShowModal(true);
  };

  const openEdit = (c: Client) => {
    setEditing(c);
    setForm({ nombre: c.nombre, cedula_ruc: c.cedula_ruc || "", telefono: c.telefono || "", email: c.email || "" });
    setShowModal(true);
  };

  const handleSave = async () => {
    const body = { nombre: form.nombre, cedula_ruc: form.cedula_ruc || null, telefono: form.telefono || null, email: form.email || null };
    try {
      if (editing) { await api.put(`/clients/${editing.id}`, body); toast.success("Cliente actualizado"); }
      else { await api.post("/clients", body); toast.success("Cliente creado"); }
      setShowModal(false); fetchClients(search);
    } catch (e: any) { toast.error(e?.response?.data?.detail || "Error"); }
  };

  const handleDelete = async (id: string) => {
    if (!confirm("¿Desactivar cliente?")) return;
    try { await api.delete(`/clients/${id}`); toast.success("Cliente desactivado"); fetchClients(search); }
    catch { toast.error("Error"); }
  };

  const fields = [
    { label: "Nombre *", key: "nombre" }, { label: "Cédula / RUC", key: "cedula_ruc" },
    { label: "Teléfono", key: "telefono" }, { label: "Email", key: "email" },
  ];

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Clientes</h1>
        <button onClick={openCreate} className="btn-primary flex items-center gap-2"><Plus size={16} /> Nuevo cliente</button>
      </div>
      <div className="relative">
        <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
        <input className="input pl-9" placeholder="Buscar..." value={search} onChange={(e) => { setSearch(e.target.value); fetchClients(e.target.value); }} />
      </div>
      <div className="card p-0 overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-gray-50">
            <tr>{["Nombre", "Cédula/RUC", "Teléfono", "Email", "Acciones"].map((h) => (
              <th key={h} className="text-left px-4 py-3 font-medium text-gray-600">{h}</th>
            ))}</tr>
          </thead>
          <tbody>
            {clients.map((c) => (
              <tr key={c.id} className="border-t hover:bg-gray-50">
                <td className="px-4 py-3 font-medium">{c.nombre}</td>
                <td className="px-4 py-3 text-gray-500">{c.cedula_ruc || "-"}</td>
                <td className="px-4 py-3 text-gray-500">{c.telefono || "-"}</td>
                <td className="px-4 py-3 text-gray-500">{c.email || "-"}</td>
                <td className="px-4 py-3">
                  <div className="flex gap-2">
                    <button onClick={() => openEdit(c)} className="p-1.5 rounded hover:bg-gray-100"><Edit size={15} /></button>
                    <button onClick={() => handleDelete(c.id)} className="p-1.5 rounded hover:bg-red-50 text-red-500"><Trash2 size={15} /></button>
                  </div>
                </td>
              </tr>
            ))}
            {clients.length === 0 && <tr><td colSpan={5} className="text-center py-8 text-gray-400">No hay clientes</td></tr>}
          </tbody>
        </table>
      </div>
      {showModal && (
        <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50">
          <div className="bg-white rounded-xl p-6 w-full max-w-md shadow-xl">
            <h2 className="text-lg font-bold mb-4">{editing ? "Editar cliente" : "Nuevo cliente"}</h2>
            <div className="space-y-3">
              {fields.map(({ label, key }) => (
                <div key={key}>
                  <label className="block text-sm font-medium text-gray-700 mb-1">{label}</label>
                  <input className="input" value={form[key as keyof typeof form]} onChange={(e) => setForm({ ...form, [key]: e.target.value })} />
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
