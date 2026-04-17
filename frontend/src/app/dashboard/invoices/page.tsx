"use client";
import { useEffect, useState } from "react";
import api from "@/lib/api";
import toast from "react-hot-toast";
import { FileText, Download, PenLine, CheckCircle } from "lucide-react";

interface Invoice {
  id: string; numero: string; fecha: string; total: number;
  estado: string; firmada: boolean; venta_id: string;
  pdf_path: string | null; xml_firmado_path: string | null;
}

export default function InvoicesPage() {
  const [invoices, setInvoices] = useState<Invoice[]>([]);
  const [signModal, setSignModal] = useState<string | null>(null);
  const [certFile, setCertFile] = useState<File | null>(null);
  const [certPassword, setCertPassword] = useState("");
  const [signing, setSigning] = useState(false);

  const fetchInvoices = async () => {
    try { const r = await api.get("/invoices"); setInvoices(r.data); }
    catch { toast.error("Error al cargar facturas"); }
  };

  useEffect(() => { fetchInvoices(); }, []);

  const handleSign = async () => {
    if (!signModal || !certFile) { toast.error("Selecciona el certificado"); return; }
    setSigning(true);
    try {
      const fd = new FormData();
      fd.append("certificate_file", certFile);
      fd.append("invoice_id", signModal);
      fd.append("certificate_password", certPassword);
      await api.post("/invoices/sign", fd, { headers: { "Content-Type": "multipart/form-data" } });
      toast.success("Factura firmada correctamente");
      setSignModal(null);
      setCertFile(null);
      setCertPassword("");
      fetchInvoices();
    } catch (e: any) {
      toast.error(e?.response?.data?.detail || "Error al firmar");
    } finally { setSigning(false); }
  };

  const estadoStyles: Record<string, string> = {
    emitida: "bg-blue-100 text-blue-700",
    autorizada: "bg-green-100 text-green-700",
    anulada: "bg-red-100 text-red-700",
    pendiente: "bg-yellow-100 text-yellow-700",
  };

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold flex items-center gap-2"><FileText size={22} /> Facturas</h1>
      </div>

      <div className="card p-0 overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-gray-50">
            <tr>{["N° Factura", "Fecha", "Total", "Estado", "Firmada", "Acciones"].map((h) => (
              <th key={h} className="text-left px-4 py-3 font-medium text-gray-600">{h}</th>
            ))}</tr>
          </thead>
          <tbody>
            {invoices.map((inv) => (
              <tr key={inv.id} className="border-t hover:bg-gray-50">
                <td className="px-4 py-3 font-medium">{inv.numero}</td>
                <td className="px-4 py-3 text-gray-500">{new Date(inv.fecha).toLocaleDateString("es-EC")}</td>
                <td className="px-4 py-3 font-medium">${parseFloat(String(inv.total)).toFixed(2)}</td>
                <td className="px-4 py-3"><span className={`badge ${estadoStyles[inv.estado] || "bg-gray-100"}`}>{inv.estado}</span></td>
                <td className="px-4 py-3">
                  {inv.firmada ? <CheckCircle size={16} className="text-green-600" /> : <span className="text-gray-400 text-xs">No</span>}
                </td>
                <td className="px-4 py-3">
                  <div className="flex gap-2">
                    {inv.pdf_path && (
                      <a href={`http://localhost:8000${inv.pdf_path}`} target="_blank" rel="noopener noreferrer"
                        className="p-1.5 rounded hover:bg-blue-50 text-blue-500" title="Descargar PDF">
                        <Download size={14} />
                      </a>
                    )}
                    {!inv.firmada && (
                      <button onClick={() => setSignModal(inv.id)} className="p-1.5 rounded hover:bg-purple-50 text-purple-600" title="Firmar digitalmente">
                        <PenLine size={14} />
                      </button>
                    )}
                  </div>
                </td>
              </tr>
            ))}
            {invoices.length === 0 && <tr><td colSpan={6} className="text-center py-8 text-gray-400">No hay facturas</td></tr>}
          </tbody>
        </table>
      </div>

      {signModal && (
        <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50">
          <div className="bg-white rounded-xl p-6 w-full max-w-md shadow-xl">
            <h2 className="text-lg font-bold mb-4">Firmar factura digitalmente</h2>
            <div className="space-y-3">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Certificado .p12 *</label>
                <input type="file" accept=".p12" className="input" onChange={(e) => setCertFile(e.target.files?.[0] || null)} />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Contraseña del certificado</label>
                <input type="password" className="input" value={certPassword} onChange={(e) => setCertPassword(e.target.value)} />
              </div>
            </div>
            <div className="flex gap-3 mt-5">
              <button onClick={() => setSignModal(null)} className="btn-secondary flex-1">Cancelar</button>
              <button onClick={handleSign} disabled={signing} className="btn-primary flex-1">{signing ? "Firmando..." : "Firmar"}</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
