"use client";
import { useEffect, useState } from "react";
import api from "@/lib/api";
import toast from "react-hot-toast";
import { CreditCard, Check, Users, Package, BarChart2, PenLine } from "lucide-react";

interface Plan {
  id: string; nombre: string; max_usuarios: number;
  max_productos: number; acceso_reportes: boolean;
  acceso_firma: boolean; precio_mensual: number;
}

interface Subscription {
  id: string; estado: string; fecha_inicio: string;
  fecha_fin: string | null; plan: Plan;
}

export default function SubscriptionsPage() {
  const [plans, setPlans] = useState<Plan[]>([]);
  const [current, setCurrent] = useState<Subscription | null>(null);

  useEffect(() => {
    api.get("/subscriptions/plans").then((r) => setPlans(r.data)).catch(() => {});
    api.get("/subscriptions/my").then((r) => setCurrent(r.data)).catch(() => {});
  }, []);

  const handleSubscribe = async (planId: string) => {
    try {
      await api.post("/subscriptions", { plan_id: planId });
      toast.success("Suscripción activada");
      api.get("/subscriptions/my").then((r) => setCurrent(r.data));
    } catch (e: any) { toast.error(e?.response?.data?.detail || "Error"); }
  };

  const planColors = ["border-gray-200", "border-primary-400", "border-purple-400"];

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold flex items-center gap-2"><CreditCard size={22} /> Suscripción</h1>

      {current && (
        <div className="card border-l-4 border-l-green-500">
          <p className="text-sm text-green-700 font-medium">Plan activo</p>
          <p className="text-xl font-bold capitalize mt-1">{current.plan?.nombre}</p>
          <p className="text-sm text-gray-500 mt-1">Desde: {new Date(current.fecha_inicio).toLocaleDateString("es-EC")}</p>
          {current.fecha_fin && <p className="text-sm text-gray-500">Hasta: {new Date(current.fecha_fin).toLocaleDateString("es-EC")}</p>}
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {plans.map((plan, idx) => (
          <div key={plan.id} className={`card border-2 ${planColors[idx]} relative`}>
            {idx === 1 && <span className="absolute -top-3 left-1/2 -translate-x-1/2 bg-primary-600 text-white text-xs px-3 py-1 rounded-full">Popular</span>}
            <h2 className="text-lg font-bold capitalize">{plan.nombre}</h2>
            <p className="text-3xl font-bold text-primary-600 mt-2">${plan.precio_mensual}<span className="text-sm text-gray-400">/mes</span></p>
            <ul className="mt-4 space-y-2 text-sm">
              <li className="flex items-center gap-2"><Users size={14} className="text-gray-400" /> Hasta {plan.max_usuarios} usuarios</li>
              <li className="flex items-center gap-2"><Package size={14} className="text-gray-400" /> Hasta {plan.max_productos} productos</li>
              <li className={`flex items-center gap-2 ${plan.acceso_reportes ? "" : "text-gray-400 line-through"}`}>
                <BarChart2 size={14} /> Reportes avanzados
              </li>
              <li className={`flex items-center gap-2 ${plan.acceso_firma ? "" : "text-gray-400 line-through"}`}>
                <PenLine size={14} /> Firma electrónica
              </li>
            </ul>
            <button
              onClick={() => handleSubscribe(plan.id)}
              disabled={current?.plan?.id === plan.id}
              className={`mt-5 w-full py-2 rounded-lg text-sm font-medium transition-colors ${current?.plan?.id === plan.id ? "bg-green-100 text-green-700 cursor-default" : "btn-primary"}`}
            >
              {current?.plan?.id === plan.id ? "Plan actual" : "Seleccionar"}
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
