"use client";
import { useEffect, useState } from "react";
import api from "@/lib/api";
import toast from "react-hot-toast";
import { BarChart2, Download } from "lucide-react";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";

export default function ReportsPage() {
  const [tab, setTab] = useState<"daily" | "monthly" | "top">("daily");
  const [daily, setDaily] = useState<any>(null);
  const [monthly, setMonthly] = useState<any>(null);
  const [topProducts, setTopProducts] = useState<any[]>([]);
  const [desde, setDesde] = useState("");
  const [hasta, setHasta] = useState("");
  const [periodData, setPeriodData] = useState<any>(null);

  useEffect(() => {
    const today = new Date().toISOString().split("T")[0];
    setDesde(today);
    setHasta(today);
    api.get("/reports/sales/daily").then((r) => setDaily(r.data)).catch(() => {});
    api.get("/reports/sales/monthly").then((r) => setMonthly(r.data)).catch(() => {});
    api.get("/reports/products/top-selling").then((r) => setTopProducts(r.data)).catch(() => {});
  }, []);

  const fetchPeriod = async () => {
    try {
      const r = await api.get(`/reports/sales/by-period?desde=${desde}&hasta=${hasta}`);
      setPeriodData(r.data);
    } catch { toast.error("Error al cargar reporte"); }
  };

  const exportCSV = () => {
    window.open(`${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1"}/reports/sales/export-csv?desde=${desde}&hasta=${hasta}`, "_blank");
  };

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold flex items-center gap-2"><BarChart2 size={24} /> Reportes</h1>

      {/* Tabs */}
      <div className="flex gap-2 border-b">
        {(["daily", "monthly", "top"] as const).map((t) => (
          <button key={t} onClick={() => setTab(t)}
            className={`pb-2 px-3 text-sm font-medium border-b-2 transition-colors ${tab === t ? "border-primary-600 text-primary-700" : "border-transparent text-gray-500 hover:text-gray-700"}`}>
            {t === "daily" ? "Hoy" : t === "monthly" ? "Este mes" : "Top productos"}
          </button>
        ))}
      </div>

      {tab === "daily" && daily && (
        <div className="grid grid-cols-2 gap-4">
          <div className="card text-center">
            <p className="text-3xl font-bold text-primary-600">{daily.cantidad_ventas}</p>
            <p className="text-gray-500 text-sm mt-1">Ventas hoy</p>
          </div>
          <div className="card text-center">
            <p className="text-3xl font-bold text-green-600">${daily.total.toFixed(2)}</p>
            <p className="text-gray-500 text-sm mt-1">Ingresos hoy</p>
          </div>
        </div>
      )}

      {tab === "monthly" && monthly && (
        <div className="grid grid-cols-2 gap-4">
          <div className="card text-center">
            <p className="text-3xl font-bold text-primary-600">{monthly.cantidad_ventas}</p>
            <p className="text-gray-500 text-sm mt-1">Ventas del mes</p>
          </div>
          <div className="card text-center">
            <p className="text-3xl font-bold text-green-600">${monthly.total.toFixed(2)}</p>
            <p className="text-gray-500 text-sm mt-1">Ingresos del mes</p>
          </div>
        </div>
      )}

      {tab === "top" && (
        <div className="card">
          <h2 className="font-semibold mb-4">Productos más vendidos</h2>
          {topProducts.length > 0 ? (
            <ResponsiveContainer width="100%" height={250}>
              <BarChart data={topProducts}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="nombre" tick={{ fontSize: 11 }} />
                <YAxis />
                <Tooltip />
                <Bar dataKey="total_vendido" fill="#2563eb" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : <p className="text-gray-400 text-sm">Sin datos</p>}
        </div>
      )}

      {/* Reporte por período */}
      <div className="card space-y-4">
        <h2 className="font-semibold">Reporte por período</h2>
        <div className="flex flex-wrap gap-3 items-end">
          <div>
            <label className="block text-xs font-medium text-gray-600 mb-1">Desde</label>
            <input type="date" className="input text-sm" value={desde} onChange={(e) => setDesde(e.target.value)} />
          </div>
          <div>
            <label className="block text-xs font-medium text-gray-600 mb-1">Hasta</label>
            <input type="date" className="input text-sm" value={hasta} onChange={(e) => setHasta(e.target.value)} />
          </div>
          <button onClick={fetchPeriod} className="btn-primary text-sm">Buscar</button>
          <button onClick={exportCSV} className="btn-secondary text-sm flex items-center gap-1">
            <Download size={14} /> Exportar CSV
          </button>
        </div>
        {periodData && (
          <div className="grid grid-cols-2 gap-3 mt-2">
            <div className="bg-gray-50 rounded-lg p-3 text-center">
              <p className="text-2xl font-bold text-primary-600">{periodData.cantidad_ventas}</p>
              <p className="text-gray-500 text-xs">Ventas</p>
            </div>
            <div className="bg-gray-50 rounded-lg p-3 text-center">
              <p className="text-2xl font-bold text-green-600">${periodData.total_ingresos.toFixed(2)}</p>
              <p className="text-gray-500 text-xs">Ingresos</p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
