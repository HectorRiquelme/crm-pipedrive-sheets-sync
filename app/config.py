"""Configuración de rutas y constantes."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
TEMPLATES_DIR = BASE_DIR / "app" / "templates"
STATIC_DIR = BASE_DIR / "app" / "static"

CRM_FILE = DATA_DIR / "crm.json"
SHEET_FILE = DATA_DIR / "sheet.csv"
SYNC_LOG_FILE = DATA_DIR / "sync_log.json"
STATE_FILE = DATA_DIR / "state.json"

# Intervalo del "cron" de sincronización (minutos)
SYNC_INTERVAL_MINUTES = 5

# Etapas del pipeline (tipo Pipedrive)
PIPELINE_STAGES = [
    "Contacto Inicial",
    "Calificación",
    "Propuesta Enviada",
    "Negociación",
    "Ganado",
    "Perdido",
]

# Columnas de la "Google Sheet" simulada
SHEET_COLUMNS = [
    "id",
    "titulo",
    "empresa",
    "contacto",
    "email",
    "telefono",
    "monto_clp",
    "etapa",
    "probabilidad",
    "fecha_cierre",
    "updated_at",
]

# Crear carpeta de datos si no existe
DATA_DIR.mkdir(parents=True, exist_ok=True)
