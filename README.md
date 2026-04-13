# API La Hornilla

API REST construida con **FastAPI** como base para las aplicaciones de gestión de La Hornilla. Arquitectura modular, autenticación JWT, docs personalizadas, y soporte para despliegue local, datacenter y **Google Cloud Run**.

---

## Tabla de Contenidos

- [Requisitos](#requisitos)
- [Instalación local](#instalación-local)
- [Variables de entorno](#variables-de-entorno)
- [Ejecutar el servidor](#ejecutar-el-servidor)
- [Estructura del proyecto](#estructura-del-proyecto)
- [Endpoints disponibles](#endpoints-disponibles)
- [Dependencias principales](#dependencias-principales)

---

## Requisitos

- Python **3.10+**
- MySQL **8.0+** (servidor local, datacenter o Cloud SQL)
- Docker (opcional, para despliegue)
- Google Cloud CLI (opcional, para Cloud Run)

---

## Instalación local

```bash
# 1. Clonar el repositorio
git clone <url-del-repositorio>

# 2. Crear entorno virtual
python -m venv venv
source venv/bin/activate       # Linux / macOS
venv\Scripts\activate          # Windows

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Configurar variables de entorno
# Editar .env con tus credenciales (ver sección Variables de entorno)
```

---

## Variables de entorno

Copia `.env.example` como `.env` y completa los valores:

```env
# Modo debug (True en desarrollo, False en producción)
DEBUG=True

# --- Conexión a base de datos (modo local / datacenter) ---
DB_HOST=localhost
DB_PORT=3306
DB_USER=tu_usuario
DB_PASSWORD=tu_contraseña
DB_NAME=nombre_base_de_datos

# --- Conexión Cloud SQL (solo para Google Cloud Run) ---
# Descomentar y completar al desplegar en GCP
# DATABASE_URL=mysql+pymysql://usuario:contraseña@/nombre_db?unix_socket=/cloudsql/proyecto:region:instancia

# --- Seguridad JWT ---
# IMPORTANTE: Cambiar por una clave secreta larga y aleatoria en producción
JWT_SECRET_KEY=cambia_esto_en_produccion
```

> **IMPORTANTE:** El archivo `.env` contiene credenciales sensibles. Nunca lo subas al repositorio. Ya está incluido en `.gitignore`.

---

## Ejecutar el servidor

### Modo desarrollo (recomendado)

```bash
python run_dev.py
```

Abre automáticamente Swagger UI en el navegador y activa el hot-reload.

### Modo manual

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Documentación interactiva

| Interfaz     | URL                              |
|--------------|----------------------------------|
| Swagger UI   | http://localhost:8000/docs       |
| ReDoc        | http://localhost:8000/redoc      |
| OpenAPI JSON | http://localhost:8000/openapi.json |

---

## Estructura del proyecto

```
API-BASE-LH/
├── .env.example          # Plantilla de variables de entorno (sin valores reales)
├── .gitignore
├── Dockerfile            # Imagen Docker para producción
├── README.md
├── config.py             # Carga la configuración desde .env
├── main.py               # Entry point de FastAPI
├── requirements.txt
├── run_dev.py            # Script de desarrollo (hot-reload + auto-browser)
├── static/               # Archivos estáticos (logo, etc.) → /static
├── routers/
│   ├── __init__.py
│   └── README.md         # Guía para crear nuevos módulos de endpoints
└── utils/
    ├── __init__.py
    ├── auth.py           # JWT: crear/validar access token y refresh token
    ├── db.py             # Conexión MySQL (local/datacenter y Cloud SQL)
    └── docs_html.py      # HTML personalizado para Swagger UI (/docs)
```

---

## Endpoints disponibles

### Sistema

| Método | Endpoint  | Descripción          | Auth |
|--------|-----------|----------------------|------|
| GET    | `/api/`   | Estado de la API     | No   |

### Base de datos

| Método | Endpoint       | Descripción                      | Auth |
|--------|----------------|----------------------------------|------|
| GET    | `/api/db/ping` | Verifica conexión a MySQL        | No   |

---

## Dependencias principales

| Librería                 | Versión | Uso                              |
|--------------------------|---------|----------------------------------|
| fastapi                  | 0.115.0 | Framework web                    |
| uvicorn[standard]        | 0.30.6  | Servidor ASGI                    |
| python-jose[cryptography]| 3.3.0   | JWT (crear y validar tokens)     |
| bcrypt                   | 4.3.0   | Hash de contraseñas              |
| mysql-connector-python   | 9.2.0   | Driver MySQL                     |
| python-dotenv            | 1.0.1   | Carga de variables de entorno    |
