import { create } from "zustand";

interface CartItem {
  producto_id: string;
  nombre: string;
  precio_unitario: number;
  cantidad: number;
  subtotal: number;
}

interface CartState {
  items: CartItem[];
  clienteId: string | null;
  metodoPago: "efectivo" | "tarjeta" | "transferencia";
  addItem: (product: { id: string; nombre: string; precio: number }) => void;
  removeItem: (productoId: string) => void;
  updateQuantity: (productoId: string, cantidad: number) => void;
  setCliente: (clienteId: string | null) => void;
  setMetodoPago: (metodo: "efectivo" | "tarjeta" | "transferencia") => void;
  clearCart: () => void;
  subtotal: () => number;
  total: (impuestoPct?: number) => number;
}

export const useCartStore = create<CartState>((set, get) => ({
  items: [],
  clienteId: null,
  metodoPago: "efectivo",

  addItem: (product) =>
    set((state) => {
      const existing = state.items.find((i) => i.producto_id === product.id);
      if (existing) {
        return {
          items: state.items.map((i) =>
            i.producto_id === product.id
              ? { ...i, cantidad: i.cantidad + 1, subtotal: (i.cantidad + 1) * i.precio_unitario }
              : i
          ),
        };
      }
      return {
        items: [
          ...state.items,
          {
            producto_id: product.id,
            nombre: product.nombre,
            precio_unitario: product.precio,
            cantidad: 1,
            subtotal: product.precio,
          },
        ],
      };
    }),

  removeItem: (productoId) =>
    set((state) => ({ items: state.items.filter((i) => i.producto_id !== productoId) })),

  updateQuantity: (productoId, cantidad) =>
    set((state) => ({
      items: state.items.map((i) =>
        i.producto_id === productoId
          ? { ...i, cantidad, subtotal: cantidad * i.precio_unitario }
          : i
      ).filter((i) => i.cantidad > 0),
    })),

  setCliente: (clienteId) => set({ clienteId }),
  setMetodoPago: (metodoPago) => set({ metodoPago }),
  clearCart: () => set({ items: [], clienteId: null, metodoPago: "efectivo" }),

  subtotal: () => get().items.reduce((sum, i) => sum + i.subtotal, 0),
  total: (impuestoPct = 12) => {
    const sub = get().subtotal();
    return sub + sub * (impuestoPct / 100);
  },
}));
