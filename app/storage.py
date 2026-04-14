"""Persistencia local de CRM (JSON), Sheet (CSV) y log de sincronización (JSON)."""

import csv
import json
import threading
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

from .config import (
    CRM_FILE,
    SHEET_COLUMNS,
    SHEET_FILE,
    STATE_FILE,
    SYNC_LOG_FILE,
)
from .mock_data import generar_deals


_lock = threading.RLock()


# -----------------------------
# Utilidades
# -----------------------------

def now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _write_json(path: Path, data: Any) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)


def _read_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return default


# -----------------------------
# CRM (JSON)
# -----------------------------

def cargar_crm() -> list[dict]:
    with _lock:
        return _read_json(CRM_FILE, [])


def guardar_crm(deals: list[dict]) -> None:
    with _lock:
        _write_json(CRM_FILE, deals)


def obtener_deal(deal_id: int) -> Optional[dict]:
    for d in cargar_crm():
        if d["id"] == deal_id:
            return d
    return None


def crear_deal(data: dict) -> dict:
    with _lock:
        deals = cargar_crm()
        next_id = max((d["id"] for d in deals), default=0) + 1
        deal = {
            "id": next_id,
            "titulo": data["titulo"],
            "empresa": data["empresa"],
            "contacto": data["contacto"],
            "email": data["email"],
            "telefono": data["telefono"],
            "monto_clp": int(data["monto_clp"]),
            "etapa": data["etapa"],
            "probabilidad": int(data["probabilidad"]),
            "fecha_cierre": data["fecha_cierre"],
            "updated_at": now_iso(),
        }
        deals.append(deal)
        guardar_crm(deals)
        return deal


def actualizar_deal(deal_id: int, cambios: dict) -> Optional[dict]:
    with _lock:
        deals = cargar_crm()
        for d in deals:
            if d["id"] == deal_id:
                for k, v in cambios.items():
                    if v is not None and k in d:
                        d[k] = v
                d["updated_at"] = now_iso()
                guardar_crm(deals)
                return d
        return None


# -----------------------------
# Sheet (CSV)
# -----------------------------

def cargar_sheet() -> list[dict]:
    with _lock:
        if not SHEET_FILE.exists():
            return []
        rows: list[dict] = []
        with SHEET_FILE.open("r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                r = dict(row)
                try:
                    r["id"] = int(r.get("id", 0))
                    r["monto_clp"] = int(r.get("monto_clp", 0) or 0)
                    r["probabilidad"] = int(r.get("probabilidad", 0) or 0)
                except (TypeError, ValueError):
                    pass
                rows.append(r)
        return rows


def guardar_sheet(rows: list[dict]) -> None:
    with _lock:
        tmp = SHEET_FILE.with_suffix(SHEET_FILE.suffix + ".tmp")
        with tmp.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=SHEET_COLUMNS)
            writer.writeheader()
            for row in rows:
                writer.writerow({col: row.get(col, "") for col in SHEET_COLUMNS})
        tmp.replace(SHEET_FILE)


def actualizar_fila_sheet(deal_id: int, cambios: dict) -> Optional[dict]:
    with _lock:
        rows = cargar_sheet()
        for r in rows:
            if int(r["id"]) == int(deal_id):
                for k, v in cambios.items():
                    if v is not None and k in r:
                        r[k] = v
                r["updated_at"] = now_iso()
                guardar_sheet(rows)
                return r
        return None


def deal_a_fila(deal: dict) -> dict:
    return {col: deal.get(col, "") for col in SHEET_COLUMNS}


# -----------------------------
# Log de sincronización (JSON)
# -----------------------------

def cargar_sync_log() -> list[dict]:
    with _lock:
        return _read_json(SYNC_LOG_FILE, [])


def guardar_sync_log(log: list[dict]) -> None:
    with _lock:
        _write_json(SYNC_LOG_FILE, log)


def agregar_sync_log(entry: dict, max_entries: int = 200) -> None:
    with _lock:
        log = cargar_sync_log()
        log.insert(0, entry)
        if len(log) > max_entries:
            log = log[:max_entries]
        guardar_sync_log(log)


# -----------------------------
# Estado global
# -----------------------------

def cargar_estado() -> dict:
    with _lock:
        return _read_json(STATE_FILE, {"last_sync": None})


def guardar_estado(estado: dict) -> None:
    with _lock:
        _write_json(STATE_FILE, estado)


# -----------------------------
# Inicialización de datos
# -----------------------------

def inicializar_datos_si_falta() -> None:
    """Crea CRM, Sheet y log vacío si no existen."""
    with _lock:
        if not CRM_FILE.exists():
            deals = generar_deals(100)
            guardar_crm(deals)
        if not SHEET_FILE.exists():
            deals = cargar_crm()
            filas = [deal_a_fila(d) for d in deals]
            guardar_sheet(filas)
        if not SYNC_LOG_FILE.exists():
            guardar_sync_log([])
        if not STATE_FILE.exists():
            guardar_estado({"last_sync": None})
