"use client";
import { useEffect, useState } from "react";
import api from "@/lib/api";
import toast from "react-hot-toast";
import { Plus, Edit, Trash2 } from "lucide-react";

interface User {
  id: string; nombre: string; email: string; rol: string; activo: boolean;
}

export default function UsersPage() {
  const [users, setUsers] = useState<User[]>([]);
  const [showModal, setShowModal] = useState(false);
  const [editing, setEditing] = useState<User | null>(null);
  const [form, setForm] = useState({ nombre: "", email: "", password: "", rol: "cajero" });

  const fetchUsers = async () => {
    try { const r = await api.get("/users"); setUsers(r.data); }
    catch { toast.error("Error al cargar usuarios"); }
  };

  useEffect(() => { fetchUsers(); }, []);

  const openCreate = () => { setEditing(null); setForm({ nombre: "", email: "", password: "", rol: "cajero" }); setShowModal(true); };
  const openEdit = (u: User) => { setEditing(u); setForm({ nombre: u.nombre, email: u.email, password: "", rol: u.rol }); setShowModal(true); };

  const handleSave = async () => {
    try {
      if (editing) { await api.put(`/users/${editing.id}`, { nombre: form.nombre, rol: form.rol }); toast.success("Usuario actualizado"); }
      else { await api.post("/users", form); toast.success("Usuario creado"); }
      setShowModal(false); fetchUsers();
    } catch (e: any) { toast.error(e?.response?.data?.detail || "Error"); }
  };

  const handleDelete = async (id: string) => {
    if (!confirm("¿Desactivar usuario?")) return;
    try { await api.delete(`/users/${id}`); toast.success("Usuario desactivado"); fetchUsers(); }
    catch { toast.error("Error"); }
  };

  const rolStyles: Record<string, string> = {
    administrador: "bg-purple-100 text-purple-700",
    supervisor: "bg-blue-100 text-blue-700",
    cajero: "bg-gray-100 text-gray-600",
  };

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Usuarios</h1>
        <button onClick={openCreate} className="btn-primary flex items-center gap-2"><Plus size={16} /> Nuevo usuario</button>
      </div>
      <div className="card p-0 overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-gray-50">
            <tr>{["Nombre", "Email", "Rol", "Estado", "Acciones"].map((h) => (
              <th key={h} className="text-left px-4 py-3 font-medium text-gray-600">{h}</th>
            ))}</tr>
          </thead>
          <tbody>
            {users.map((u) => (
              <tr key={u.id} className="border-t hover:bg-gray-50">
                <td className="px-4 py-3 font-medium">{u.nombre}</td>
                <td className="px-4 py-3 text-gray-500">{u.email}</td>
                <td className="px-4 py-3"><span className={`badge ${rolStyles[u.rol] || ""}`}>{u.rol}</span></td>
                <td className="px-4 py-3"><span className={`badge ${u.activo ? "bg-green-100 text-green-700" : "bg-gray-100 text-gray-500"}`}>{u.activo ? "Activo" : "Inactivo"}</span></td>
                <td className="px-4 py-3">
                  <div className="flex gap-2">
                    <button onClick={() => openEdit(u)} className="p-1.5 rounded hover:bg-gray-100"><Edit size={15} /></button>
                    <button onClick={() => handleDelete(u.id)} className="p-1.5 rounded hover:bg-red-50 text-red-500"><Trash2 size={15} /></button>
                  </div>
                </td>
              </tr>
            ))}
            {users.length === 0 && <tr><td colSpan={5} className="text-center py-8 text-gray-400">No hay usuarios</td></tr>}
          </tbody>
        </table>
      </div>
      {showModal && (
        <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50">
          <div className="bg-white rounded-xl p-6 w-full max-w-md shadow-xl">
            <h2 className="text-lg font-bold mb-4">{editing ? "Editar usuario" : "Nuevo usuario"}</h2>
            <div className="space-y-3">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Nombre *</label>
                <input className="input" value={form.nombre} onChange={(e) => setForm({ ...form, nombre: e.target.value })} />
              </div>
              {!editing && (
                <>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Email *</label>
                    <input type="email" className="input" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Contraseña *</label>
                    <input type="password" className="input" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />
                  </div>
                </>
              )}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Rol *</label>
                <select className="input" value={form.rol} onChange={(e) => setForm({ ...form, rol: e.target.value })}>
                  <option value="cajero">Cajero</option>
                  <option value="supervisor">Supervisor</option>
                  <option value="administrador">Administrador</option>
                </select>
              </div>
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
