"use client";
import { useEffect, useState } from "react";
import api from "@/lib/api";
import toast from "react-hot-toast";
import { Settings, Save } from "lucide-react";

interface TenantConfig {
  nombre: string; ruc: string; direccion: string | null;
  telefono: string | null; email: string | null;
  moneda: string; impuesto_porcentaje: number;
}

export default function ConfigPage() {
  const [config, setConfig] = useState<TenantConfig | null>(null);
  const [form, setForm] = useState({ nombre: "", ruc: "", direccion: "", telefono: "", email: "", moneda: "USD", impuesto_porcentaje: "12" });
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    api.get("/config").then((r) => {
      setConfig(r.data);
      setForm({
        nombre: r.data.nombre, ruc: r.data.ruc,
        direccion: r.data.direccion || "", telefono: r.data.telefono || "",
        email: r.data.email || "", moneda: r.data.moneda,
        impuesto_porcentaje: String(r.data.impuesto_porcentaje),
      });
    }).catch(() => toast.error("Error al cargar configuración"));
  }, []);

  const handleSave = async () => {
    setLoading(true);
    try {
      await api.put("/config", {
        nombre: form.nombre, direccion: form.direccion || null,
        telefono: form.telefono || null, email: form.email || null,
        moneda: form.moneda, impuesto_porcentaje: parseFloat(form.impuesto_porcentaje),
      });
      toast.success("Configuración guardada");
    } catch (e: any) { toast.error(e?.response?.data?.detail || "Error"); }
    finally { setLoading(false); }
  };

  const fields = [
    { label: "Nombre de la empresa *", key: "nombre", type: "text" },
    { label: "RUC", key: "ruc", type: "text", disabled: true },
    { label: "Dirección", key: "direccion", type: "text" },
    { label: "Teléfono", key: "telefono", type: "text" },
    { label: "Email", key: "email", type: "email" },
    { label: "Moneda", key: "moneda", type: "text" },
    { label: "IVA (%)", key: "impuesto_porcentaje", type: "number" },
  ];

  return (
    <div className="space-y-4 max-w-xl">
      <h1 className="text-2xl font-bold flex items-center gap-2"><Settings size={22} /> Configuración</h1>
      <div className="card space-y-4">
        {fields.map(({ label, key, type, disabled }) => (
          <div key={key}>
            <label className="block text-sm font-medium text-gray-700 mb-1">{label}</label>
            <input
              type={type}
              disabled={disabled}
              className={`input ${disabled ? "bg-gray-50 text-gray-500" : ""}`}
              value={form[key as keyof typeof form]}
              onChange={(e) => setForm({ ...form, [key]: e.target.value })}
            />
          </div>
        ))}
        <button onClick={handleSave} disabled={loading} className="btn-primary flex items-center gap-2">
          <Save size={16} /> {loading ? "Guardando..." : "Guardar cambios"}
        </button>
      </div>
    </div>
  );
}
