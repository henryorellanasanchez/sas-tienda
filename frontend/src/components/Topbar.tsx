"use client";
import { useAuthStore } from "@/store/auth";
import { Bell } from "lucide-react";

export default function Topbar() {
  const { user } = useAuthStore();
  return (
    <header className="bg-white border-b px-6 py-3 flex items-center justify-between shadow-sm">
      <div className="ml-10 md:ml-0">
        <h2 className="text-base font-semibold text-gray-700">Bienvenido, {user?.nombre}</h2>
      </div>
      <div className="flex items-center gap-3">
        <button className="p-2 rounded-lg hover:bg-gray-100 text-gray-500">
          <Bell size={18} />
        </button>
        <div className="w-8 h-8 rounded-full bg-primary-600 text-white flex items-center justify-center text-sm font-bold">
          {user?.nombre?.[0]?.toUpperCase()}
        </div>
      </div>
    </header>
  );
}
