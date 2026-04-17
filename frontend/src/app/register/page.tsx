"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import api from "@/lib/api";
import toast from "react-hot-toast";
import { ShoppingBag } from "lucide-react";

const registerSchema = z.object({
  // Empresa
  nombre: z.string().min(2, "Nombre requerido"),
  ruc: z.string().min(10, "RUC inválido").max(13),
  direccion: z.string().optional(),
  // Admin
  admin_nombre: z.string().min(2, "Nombre del administrador requerido"),
  admin_email: z.string().email("Email inválido"),
  admin_password: z.string().min(8, "Mínimo 8 caracteres"),
});

type RegisterForm = z.infer<typeof registerSchema>;

export default function RegisterPage() {
  const router = useRouter();
  const [loading, setLoading] = useState(false);

  const { register, handleSubmit, formState: { errors } } = useForm<RegisterForm>({
    resolver: zodResolver(registerSchema),
  });

  const onSubmit = async (data: RegisterForm) => {
    setLoading(true);
    try {
      const res = await api.post("/auth/register", {
        tenant_data: { nombre: data.nombre, ruc: data.ruc, direccion: data.direccion },
        admin_data: { nombre: data.admin_nombre, email: data.admin_email, password: data.admin_password },
      });
      toast.success(`Empresa registrada. Tu ID es: ${res.data.id}`);
      setTimeout(() => router.replace("/login"), 3000);
    } catch (err: any) {
      toast.error(err?.response?.data?.detail || "Error al registrar");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-primary-50 to-primary-100 flex items-center justify-center p-4">
      <div className="w-full max-w-lg">
        <div className="card">
          <div className="flex flex-col items-center mb-6">
            <div className="bg-primary-600 text-white p-3 rounded-2xl mb-3">
              <ShoppingBag size={32} />
            </div>
            <h1 className="text-2xl font-bold">Registrar Empresa</h1>
          </div>

          <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
            <h2 className="font-semibold text-gray-700">Datos de la empresa</h2>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Nombre *</label>
                <input {...register("nombre")} className="input" placeholder="Mi Tienda S.A." />
                {errors.nombre && <p className="text-red-500 text-xs mt-1">{errors.nombre.message}</p>}
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">RUC *</label>
                <input {...register("ruc")} className="input" placeholder="9999999999001" />
                {errors.ruc && <p className="text-red-500 text-xs mt-1">{errors.ruc.message}</p>}
              </div>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Dirección</label>
              <input {...register("direccion")} className="input" placeholder="Av. Principal 123" />
            </div>

            <h2 className="font-semibold text-gray-700 pt-2">Administrador</h2>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Nombre *</label>
              <input {...register("admin_nombre")} className="input" placeholder="Juan Pérez" />
              {errors.admin_nombre && <p className="text-red-500 text-xs mt-1">{errors.admin_nombre.message}</p>}
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Email *</label>
              <input {...register("admin_email")} type="email" className="input" placeholder="admin@empresa.com" />
              {errors.admin_email && <p className="text-red-500 text-xs mt-1">{errors.admin_email.message}</p>}
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Contraseña *</label>
              <input {...register("admin_password")} type="password" className="input" placeholder="Mínimo 8 caracteres" />
              {errors.admin_password && <p className="text-red-500 text-xs mt-1">{errors.admin_password.message}</p>}
            </div>

            <button type="submit" disabled={loading} className="btn-primary w-full mt-2">
              {loading ? "Registrando..." : "Registrar empresa"}
            </button>
          </form>

          <p className="text-center text-sm text-gray-500 mt-4">
            ¿Ya tienes cuenta?{" "}
            <a href="/login" className="text-primary-600 font-medium hover:underline">Iniciar sesión</a>
          </p>
        </div>
      </div>
    </div>
  );
}
