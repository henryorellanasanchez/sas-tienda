"use client";
import { useEffect, useState } from "react";
import api from "@/lib/api";
import { ShoppingCart, Package, Users, TrendingUp } from "lucide-react";
import Link from "next/link";

interface DashboardStats {
  ventas_hoy: number;
  total_hoy: number;
  productos_activos: number;
  clientes: number;
}

export default function DashboardPage() {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [topProducts, setTopProducts] = useState<any[]>([]);

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const [daily, top] = await Promise.all([
          api.get("/reports/sales/daily"),
          api.get("/reports/products/top-selling?limit=5"),
        ]);
        setStats({
          ventas_hoy: daily.data.cantidad_ventas,
          total_hoy: daily.data.total,
          productos_activos: 0,
          clientes: 0,
        });
        setTopProducts(top.data);
      } catch {}
    };
    fetchStats();
  }, []);

  const cards = [
    { label: "Ventas hoy", value: stats?.ventas_hoy ?? "-", icon: ShoppingCart, color: "text-blue-600 bg-blue-50", href: "/dashboard/pos" },
    { label: "Ingresos hoy", value: `$${(stats?.total_hoy ?? 0).toFixed(2)}`, icon: TrendingUp, color: "text-green-600 bg-green-50", href: "/dashboard/reports" },
    { label: "Ir al POS", value: "Vender →", icon: ShoppingCart, color: "text-purple-600 bg-purple-50", href: "/dashboard/pos" },
    { label: "Productos", value: "Ver →", icon: Package, color: "text-orange-600 bg-orange-50", href: "/dashboard/products" },
  ];

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>

      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {cards.map((card) => (
          <Link href={card.href} key={card.label}>
            <div className="card hover:shadow-md transition-shadow cursor-pointer">
              <div className={`inline-flex p-2 rounded-lg ${card.color} mb-3`}>
                <card.icon size={20} />
              </div>
              <p className="text-sm text-gray-500">{card.label}</p>
              <p className="text-xl font-bold text-gray-900 mt-1">{card.value}</p>
            </div>
          </Link>
        ))}
      </div>

      <div className="card">
        <h2 className="text-lg font-semibold mb-4">Productos más vendidos</h2>
        {topProducts.length === 0 ? (
          <p className="text-gray-400 text-sm">Sin datos aún</p>
        ) : (
          <table className="w-full text-sm">
            <thead>
              <tr className="text-left text-gray-500 border-b">
                <th className="pb-2">Producto</th>
                <th className="pb-2 text-right">Vendidos</th>
                <th className="pb-2 text-right">Ingresos</th>
              </tr>
            </thead>
            <tbody>
              {topProducts.map((p) => (
                <tr key={p.producto_id} className="border-b last:border-0">
                  <td className="py-2">{p.nombre}</td>
                  <td className="py-2 text-right">{p.total_vendido}</td>
                  <td className="py-2 text-right font-medium">${p.ingresos.toFixed(2)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
