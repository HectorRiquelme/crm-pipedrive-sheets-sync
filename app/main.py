"""Aplicación FastAPI: API REST + panel web del sincronizador."""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from . import storage
from .config import (
    PIPELINE_STAGES,
    STATIC_DIR,
    SYNC_INTERVAL_MINUTES,
    TEMPLATES_DIR,
)
from .models import Deal, DealCreate, DealUpdate, SheetRowUpdate
from .scheduler import detener_scheduler, iniciar_scheduler
from .sync_service import ejecutar_sincronizacion


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s - %(message)s",
)
logger = logging.getLogger("sync.app")


@asynccontextmanager
async def lifespan(app: FastAPI):
    storage.inicializar_datos_si_falta()
    iniciar_scheduler()
    # Ejecutar una sincronización inicial al arrancar
    try:
        ejecutar_sincronizacion(origen="startup")
    except Exception as exc:  # pragma: no cover
        logger.exception("Error en sincronización inicial: %s", exc)
    yield
    detener_scheduler()


app = FastAPI(
    title="Sincronizador CRM <-> Google Sheet (Mock)",
    description="Servicio bidireccional entre un CRM simulado tipo Pipedrive y una Google Sheet mock (CSV).",
    version="1.0.0",
    lifespan=lifespan,
)

STATIC_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


# -----------------------------
# Helpers
# -----------------------------

def _format_clp(valor) -> str:
    try:
        n = int(valor)
    except (TypeError, ValueError):
        return str(valor)
    return f"$ {n:,.0f}".replace(",", ".")


templates.env.filters["clp"] = _format_clp


# -----------------------------
# API: CRM (deals)
# -----------------------------

@app.get("/deals", response_model=list[Deal])
def listar_deals():
    return storage.cargar_crm()


@app.get("/deals/{deal_id}", response_model=Deal)
def obtener_deal(deal_id: int):
    deal = storage.obtener_deal(deal_id)
    if not deal:
        raise HTTPException(status_code=404, detail="Deal no encontrado")
    return deal


@app.post("/deals", response_model=Deal, status_code=201)
def crear_deal(payload: DealCreate):
    if payload.etapa not in PIPELINE_STAGES:
        raise HTTPException(status_code=400, detail=f"Etapa inválida. Opciones: {PIPELINE_STAGES}")
    return storage.crear_deal(payload.model_dump())


@app.put("/deals/{deal_id}", response_model=Deal)
def actualizar_deal_api(deal_id: int, payload: DealUpdate):
    if payload.etapa is not None and payload.etapa not in PIPELINE_STAGES:
        raise HTTPException(status_code=400, detail=f"Etapa inválida. Opciones: {PIPELINE_STAGES}")
    deal = storage.actualizar_deal(deal_id, payload.model_dump(exclude_none=True))
    if not deal:
        raise HTTPException(status_code=404, detail="Deal no encontrado")
    return deal


# -----------------------------
# API: Sheet
# -----------------------------

@app.get("/sheet")
def listar_sheet():
    return storage.cargar_sheet()


@app.put("/sheet/{deal_id}")
def actualizar_fila_api(deal_id: int, payload: SheetRowUpdate):
    row = storage.actualizar_fila_sheet(deal_id, payload.model_dump(exclude_none=True))
    if not row:
        raise HTTPException(status_code=404, detail="Fila no encontrada")
    return row


# -----------------------------
# API: Sincronización
# -----------------------------

@app.post("/sync/run")
def sync_run_api():
    return ejecutar_sincronizacion(origen="manual")


@app.get("/sync/history")
def sync_history_api(limit: int = 50):
    log = storage.cargar_sync_log()
    return log[:limit]


@app.get("/sync/last")
def sync_last_api():
    log = storage.cargar_sync_log()
    if not log:
        return JSONResponse({"last_sync": None})
    return log[0]


# -----------------------------
# Panel web
# -----------------------------

@app.get("/", response_class=HTMLResponse)
def panel(request: Request):
    deals = storage.cargar_crm()
    sheet = storage.cargar_sheet()
    log = storage.cargar_sync_log()
    estado = storage.cargar_estado()

    ultima = log[0] if log else None
    errores_recientes = [e for e in log if e.get("total_errores", 0) > 0][:10]

    resumen_etapas: dict[str, int] = {e: 0 for e in PIPELINE_STAGES}
    total_clp = 0
    for d in deals:
        resumen_etapas[d.get("etapa", "")] = resumen_etapas.get(d.get("etapa", ""), 0) + 1
        try:
            total_clp += int(d.get("monto_clp") or 0)
        except (TypeError, ValueError):
            pass

    return templates.TemplateResponse(
        "panel.html",
        {
            "request": request,
            "deals": deals,
            "sheet": sheet,
            "log": log[:20],
            "estado": estado,
            "ultima": ultima,
            "errores_recientes": errores_recientes,
            "etapas": PIPELINE_STAGES,
            "resumen_etapas": resumen_etapas,
            "total_clp": total_clp,
            "intervalo": SYNC_INTERVAL_MINUTES,
        },
    )


@app.post("/ui/sync", response_class=HTMLResponse)
def ui_sync(request: Request):
    ejecutar_sincronizacion(origen="manual-ui")
    return RedirectResponse(url="/", status_code=303)


@app.post("/ui/deals/nuevo")
def ui_deal_nuevo(
    titulo: str = Form(...),
    empresa: str = Form(...),
    contacto: str = Form(...),
    email: str = Form(...),
    telefono: str = Form(...),
    monto_clp: int = Form(...),
    etapa: str = Form(...),
    probabilidad: int = Form(...),
    fecha_cierre: str = Form(...),
):
    if etapa not in PIPELINE_STAGES:
        raise HTTPException(status_code=400, detail="Etapa inválida")
    storage.crear_deal({
        "titulo": titulo,
        "empresa": empresa,
        "contacto": contacto,
        "email": email,
        "telefono": telefono,
        "monto_clp": monto_clp,
        "etapa": etapa,
        "probabilidad": probabilidad,
        "fecha_cierre": fecha_cierre,
    })
    return RedirectResponse(url="/", status_code=303)


@app.post("/ui/deals/{deal_id}/editar")
def ui_deal_editar(
    deal_id: int,
    titulo: str = Form(...),
    empresa: str = Form(...),
    contacto: str = Form(...),
    email: str = Form(...),
    telefono: str = Form(...),
    monto_clp: int = Form(...),
    etapa: str = Form(...),
    probabilidad: int = Form(...),
    fecha_cierre: str = Form(...),
):
    if etapa not in PIPELINE_STAGES:
        raise HTTPException(status_code=400, detail="Etapa inválida")
    deal = storage.actualizar_deal(deal_id, {
        "titulo": titulo,
        "empresa": empresa,
        "contacto": contacto,
        "email": email,
        "telefono": telefono,
        "monto_clp": monto_clp,
        "etapa": etapa,
        "probabilidad": probabilidad,
        "fecha_cierre": fecha_cierre,
    })
    if not deal:
        raise HTTPException(status_code=404, detail="Deal no encontrado")
    return RedirectResponse(url="/", status_code=303)


@app.post("/ui/sheet/{deal_id}/editar")
def ui_sheet_editar(
    deal_id: int,
    titulo: str = Form(...),
    empresa: str = Form(...),
    contacto: str = Form(...),
    email: str = Form(...),
    telefono: str = Form(...),
    monto_clp: int = Form(...),
    etapa: str = Form(...),
    probabilidad: int = Form(...),
    fecha_cierre: str = Form(...),
):
    row = storage.actualizar_fila_sheet(deal_id, {
        "titulo": titulo,
        "empresa": empresa,
        "contacto": contacto,
        "email": email,
        "telefono": telefono,
        "monto_clp": monto_clp,
        "etapa": etapa,
        "probabilidad": probabilidad,
        "fecha_cierre": fecha_cierre,
    })
    if not row:
        raise HTTPException(status_code=404, detail="Fila no encontrada")
    return RedirectResponse(url="/", status_code=303)
