"""Scheduler tipo cron: ejecuta la sincronización cada N minutos."""

import logging

from apscheduler.schedulers.background import BackgroundScheduler

from .config import SYNC_INTERVAL_MINUTES
from .sync_service import ejecutar_sincronizacion


logger = logging.getLogger("sync.scheduler")

_scheduler: BackgroundScheduler | None = None


def _job_sincronizacion() -> None:
    try:
        resumen = ejecutar_sincronizacion(origen="cron")
        logger.info(
            "Sincronización automática: %s cambios, %s conflictos, %s errores",
            resumen["total_cambios"],
            resumen["total_conflictos"],
            resumen["total_errores"],
        )
    except Exception as exc:  # pragma: no cover
        logger.exception("Error en sincronización automática: %s", exc)


def iniciar_scheduler() -> BackgroundScheduler:
    global _scheduler
    if _scheduler is not None:
        return _scheduler

    scheduler = BackgroundScheduler(timezone="America/Santiago")
    scheduler.add_job(
        _job_sincronizacion,
        trigger="interval",
        minutes=SYNC_INTERVAL_MINUTES,
        id="sync_bidireccional",
        name="Sincronización CRM <-> Sheet",
        max_instances=1,
        coalesce=True,
    )
    scheduler.start()
    _scheduler = scheduler
    logger.info("Scheduler iniciado (cada %s minutos)", SYNC_INTERVAL_MINUTES)
    return scheduler


def detener_scheduler() -> None:
    global _scheduler
    if _scheduler is not None:
        _scheduler.shutdown(wait=False)
        _scheduler = None
