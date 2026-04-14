"""Lógica de sincronización bidireccional CRM <-> Sheet.

Reglas:
- Si un deal existe en CRM pero no en la Sheet -> se agrega en la Sheet.
- Si una fila existe en la Sheet pero no en el CRM -> se agrega en el CRM.
- Si ambos existen y cambió uno de los dos -> se propaga.
- Si ambos cambiaron (más recientes que la última sincronización) -> conflicto, gana el CRM.
"""

from __future__ import annotations

import threading
from datetime import datetime
from typing import Iterable, Optional

from . import storage
from .config import SHEET_COLUMNS


_sync_lock = threading.RLock()

# Columnas comparables de negocio (sin id ni updated_at)
_CAMPOS_COMPARABLES = [c for c in SHEET_COLUMNS if c not in ("id", "updated_at")]


def _parse_dt(value: Optional[str]) -> Optional[datetime]:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return None


def _normalizar(valor):
    if valor is None:
        return ""
    return str(valor).strip()


def _diff_campos(a: dict, b: dict) -> dict[str, tuple]:
    """Devuelve los campos donde difieren a y b, como {campo: (valor_a, valor_b)}."""
    diffs = {}
    for campo in _CAMPOS_COMPARABLES:
        va = _normalizar(a.get(campo))
        vb = _normalizar(b.get(campo))
        if va != vb:
            diffs[campo] = (a.get(campo), b.get(campo))
    return diffs


def ejecutar_sincronizacion(origen: str = "manual") -> dict:
    """Ejecuta una sincronización bidireccional y devuelve el resumen."""
    with _sync_lock:
        inicio = datetime.now()
        estado = storage.cargar_estado()
        last_sync_str: Optional[str] = estado.get("last_sync")
        last_sync_dt = _parse_dt(last_sync_str)

        deals = storage.cargar_crm()
        filas = storage.cargar_sheet()

        deals_por_id: dict[int, dict] = {int(d["id"]): d for d in deals}
        filas_por_id: dict[int, dict] = {int(r["id"]): r for r in filas}

        cambios: list[dict] = []
        conflictos: list[dict] = []
        errores: list[str] = []

        # 1) CRM -> Sheet: agregar deals que no están en la sheet
        for deal_id, deal in deals_por_id.items():
            if deal_id not in filas_por_id:
                nueva = storage.deal_a_fila(deal)
                filas.append(nueva)
                filas_por_id[deal_id] = nueva
                cambios.append({
                    "direccion": "CRM -> Sheet",
                    "tipo": "agregado",
                    "deal_id": deal_id,
                    "detalle": f"Nuevo deal '{deal.get('titulo')}' agregado a la sheet",
                })

        # 2) Sheet -> CRM: agregar filas que no están en el CRM
        for fila_id, fila in list(filas_por_id.items()):
            if fila_id not in deals_por_id:
                nuevo_deal = {
                    "id": fila_id,
                    "titulo": fila.get("titulo", ""),
                    "empresa": fila.get("empresa", ""),
                    "contacto": fila.get("contacto", ""),
                    "email": fila.get("email", ""),
                    "telefono": fila.get("telefono", ""),
                    "monto_clp": int(fila.get("monto_clp") or 0),
                    "etapa": fila.get("etapa", ""),
                    "probabilidad": int(fila.get("probabilidad") or 0),
                    "fecha_cierre": fila.get("fecha_cierre", ""),
                    "updated_at": storage.now_iso(),
                }
                deals.append(nuevo_deal)
                deals_por_id[fila_id] = nuevo_deal
                cambios.append({
                    "direccion": "Sheet -> CRM",
                    "tipo": "agregado",
                    "deal_id": fila_id,
                    "detalle": f"Nueva fila '{fila.get('titulo')}' agregada al CRM",
                })

        # 3) Comparar deals existentes en ambos lados
        ids_comunes = set(deals_por_id.keys()) & set(filas_por_id.keys())
        for deal_id in sorted(ids_comunes):
            deal = deals_por_id[deal_id]
            fila = filas_por_id[deal_id]

            diffs = _diff_campos(deal, fila)
            if not diffs:
                continue

            deal_dt = _parse_dt(deal.get("updated_at"))
            fila_dt = _parse_dt(fila.get("updated_at"))

            crm_cambio = bool(
                deal_dt and (last_sync_dt is None or deal_dt > last_sync_dt)
            )
            sheet_cambio = bool(
                fila_dt and (last_sync_dt is None or fila_dt > last_sync_dt)
            )

            if crm_cambio and sheet_cambio:
                # Conflicto -> gana el CRM
                for campo in diffs.keys():
                    fila[campo] = deal.get(campo)
                fila["updated_at"] = deal.get("updated_at") or storage.now_iso()
                conflictos.append({
                    "deal_id": deal_id,
                    "campos": list(diffs.keys()),
                    "ganador": "CRM",
                    "detalle": f"Conflicto en deal {deal_id} ({deal.get('titulo')}), ganó CRM",
                })
                cambios.append({
                    "direccion": "CRM -> Sheet (conflicto)",
                    "tipo": "conflicto",
                    "deal_id": deal_id,
                    "campos": list(diffs.keys()),
                    "detalle": f"Conflicto resuelto a favor del CRM en deal {deal_id}",
                })
            elif crm_cambio:
                for campo in diffs.keys():
                    fila[campo] = deal.get(campo)
                fila["updated_at"] = deal.get("updated_at") or storage.now_iso()
                cambios.append({
                    "direccion": "CRM -> Sheet",
                    "tipo": "actualizado",
                    "deal_id": deal_id,
                    "campos": list(diffs.keys()),
                    "detalle": f"Deal {deal_id} actualizado en sheet: {', '.join(diffs.keys())}",
                })
            elif sheet_cambio:
                for campo in diffs.keys():
                    if campo in deal:
                        deal[campo] = fila.get(campo)
                # castear numéricos
                try:
                    deal["monto_clp"] = int(deal.get("monto_clp") or 0)
                    deal["probabilidad"] = int(deal.get("probabilidad") or 0)
                except (TypeError, ValueError):
                    pass
                deal["updated_at"] = fila.get("updated_at") or storage.now_iso()
                cambios.append({
                    "direccion": "Sheet -> CRM",
                    "tipo": "actualizado",
                    "deal_id": deal_id,
                    "campos": list(diffs.keys()),
                    "detalle": f"Deal {deal_id} actualizado en CRM: {', '.join(diffs.keys())}",
                })
            else:
                # Hay diferencias pero ninguno registra cambio posterior a la última sync.
                # Por defecto, damos prioridad al CRM (regla del enunciado).
                for campo in diffs.keys():
                    fila[campo] = deal.get(campo)
                fila["updated_at"] = storage.now_iso()
                cambios.append({
                    "direccion": "CRM -> Sheet",
                    "tipo": "reconciliado",
                    "deal_id": deal_id,
                    "campos": list(diffs.keys()),
                    "detalle": f"Deal {deal_id} reconciliado a favor del CRM",
                })

        # Persistir cambios
        try:
            storage.guardar_crm(deals)
            # Ordenar filas por id para que el CSV sea legible
            filas.sort(key=lambda r: int(r.get("id", 0)))
            storage.guardar_sheet(filas)
        except Exception as exc:  # pragma: no cover
            errores.append(f"Error al guardar datos: {exc}")

        fin = datetime.now()
        duracion_ms = int((fin - inicio).total_seconds() * 1000)

        entry = {
            "timestamp": fin.isoformat(timespec="seconds"),
            "origen": origen,
            "duracion_ms": duracion_ms,
            "total_cambios": len(cambios),
            "total_conflictos": len(conflictos),
            "total_errores": len(errores),
            "cambios": cambios,
            "conflictos": conflictos,
            "errores": errores,
            "estado": "ok" if not errores else "error",
        }
        storage.agregar_sync_log(entry)
        storage.guardar_estado({"last_sync": entry["timestamp"]})
        return entry
