# SaaS Gestión de Tiendas

Sistema SaaS multiempresa para gestión de tiendas con firma electrónica, facturación digital y PWA.

## Tecnologías

- **Backend**: FastAPI + PostgreSQL + SQLAlchemy async
- **Frontend**: Next.js 14 + TypeScript + Tailwind CSS + PWA
- **Firma electrónica**: XAdES-BES con certificado .p12

## Inicio rápido con Docker

```bash
cd saas-tienda
docker-compose up --build
```

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- Documentación API: http://localhost:8000/api/docs

## Desarrollo local

### Backend
```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
cp .env.example .env            # Editar con tus credenciales
uvicorn app.main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

## Módulos implementados

| Módulo | Backend | Frontend |
|--------|---------|----------|
| Autenticación JWT | ✅ | ✅ |
| Multi-tenant | ✅ | ✅ |
| Productos + Categorías | ✅ | ✅ |
| Inventario (Kardex) | ✅ | ✅ |
| Clientes | ✅ | ✅ |
| Punto de Venta (POS) | ✅ | ✅ |
| Facturación | ✅ | ✅ |
| Firma electrónica XAdES | ✅ | ✅ |
| Reportes + CSV | ✅ | ✅ |
| Usuarios y Roles | ✅ | ✅ |
| Suscripciones y Planes | ✅ | ✅ |
| Configuración empresa | ✅ | ✅ |
| PWA instalable | - | ✅ |

## Estructura del proyecto

```
saas-tienda/
├── backend/
│   ├── app/
│   │   ├── main.py           # Entrada FastAPI
│   │   ├── config.py         # Configuración
│   │   ├── database.py       # Conexión PostgreSQL async
│   │   ├── dependencies.py   # Auth middleware
│   │   ├── models/           # Modelos SQLAlchemy
│   │   ├── schemas/          # Schemas Pydantic
│   │   ├── routes/           # Rutas API
│   │   └── services/         # Lógica de negocio
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── app/              # Next.js App Router
│   │   ├── components/       # Sidebar, Topbar
│   │   ├── lib/              # API client axios
│   │   └── store/            # Zustand (auth, carrito)
│   ├── Dockerfile
│   └── package.json
└── docker-compose.yml
```

## Roles de usuario

- **Administrador**: acceso total
- **Supervisor**: gestión de productos, inventario, reportes
- **Cajero**: POS, clientes, ver productos

## Firma electrónica

Requiere un certificado `.p12` válido emitido por una CA reconocida (e.g. BCE Ecuador).
El XML generado es compatible con el formato SRI Ecuador.
