"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useAuthStore } from "@/store/auth";
import {
  LayoutDashboard, Package, Warehouse, Users, ShoppingCart,
  FileText, BarChart2, Settings, CreditCard, LogOut, ShoppingBag, X, Menu,
} from "lucide-react";
import { useState } from "react";
import clsx from "clsx";

const navItems = [
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { href: "/dashboard/pos", label: "Punto de Venta", icon: ShoppingCart },
  { href: "/dashboard/products", label: "Productos", icon: Package },
  { href: "/dashboard/inventory", label: "Inventario", icon: Warehouse },
  { href: "/dashboard/clients", label: "Clientes", icon: Users },
  { href: "/dashboard/invoices", label: "Facturas", icon: FileText },
  { href: "/dashboard/reports", label: "Reportes", icon: BarChart2 },
  { href: "/dashboard/users", label: "Usuarios", icon: Users, adminOnly: true },
  { href: "/dashboard/subscriptions", label: "Suscripción", icon: CreditCard },
  { href: "/dashboard/config", label: "Configuración", icon: Settings },
];

export default function Sidebar() {
  const pathname = usePathname();
  const { user, logout } = useAuthStore();
  const [open, setOpen] = useState(false);

  const items = navItems.filter((i) =>
    !i.adminOnly || user?.rol === "administrador"
  );

  const SidebarContent = () => (
    <div className="flex flex-col h-full">
      <div className="flex items-center gap-2 px-4 py-5 border-b">
        <div className="bg-primary-600 text-white p-1.5 rounded-lg">
          <ShoppingBag size={20} />
        </div>
        <span className="font-bold text-gray-800">SaaS Tiendas</span>
      </div>

      <nav className="flex-1 overflow-y-auto py-4 px-2 space-y-1">
        {items.map(({ href, label, icon: Icon }) => (
          <Link
            key={href}
            href={href}
            onClick={() => setOpen(false)}
            className={clsx(
              "flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors",
              pathname === href
                ? "bg-primary-50 text-primary-700"
                : "text-gray-600 hover:bg-gray-100"
            )}
          >
            <Icon size={18} />
            {label}
          </Link>
        ))}
      </nav>

      <div className="border-t p-4">
        <div className="text-xs text-gray-500 mb-2">
          <p className="font-medium text-gray-700">{user?.nombre}</p>
          <p>{user?.email}</p>
          <span className="badge bg-primary-100 text-primary-700 mt-1">{user?.rol}</span>
        </div>
        <button
          onClick={logout}
          className="flex items-center gap-2 text-sm text-red-600 hover:text-red-800 mt-2"
        >
          <LogOut size={16} /> Cerrar sesión
        </button>
      </div>
    </div>
  );

  return (
    <>
      {/* Mobile toggle */}
      <button
        className="fixed top-4 left-4 z-50 md:hidden bg-white border rounded-lg p-2 shadow"
        onClick={() => setOpen(!open)}
      >
        {open ? <X size={20} /> : <Menu size={20} />}
      </button>

      {/* Mobile overlay */}
      {open && (
        <div
          className="fixed inset-0 bg-black/30 z-30 md:hidden"
          onClick={() => setOpen(false)}
        />
      )}

      {/* Sidebar */}
      <aside
        className={clsx(
          "fixed inset-y-0 left-0 z-40 w-64 bg-white border-r shadow-sm transition-transform md:static md:translate-x-0",
          open ? "translate-x-0" : "-translate-x-full"
        )}
      >
        <SidebarContent />
      </aside>
    </>
  );
}
