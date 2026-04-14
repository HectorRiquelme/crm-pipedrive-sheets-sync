# Sincronizador CRM (Pipedrive Mock) <-> Google Sheets Mock

Servicio de sincronización bidireccional entre un CRM simulado (tipo Pipedrive) y una "Google Sheet" simulada (archivo CSV local). Construido con Python + FastAPI.


## Pantallas

![pipedrive-panel](docs/screenshots/pipedrive-panel.png)

## Autor

- Hector Riquelme (GitHub: HectorRiquelme)

## Características

- CRM simulado con 100 deals de empresas chilenas ficticias (montos en CLP).
- "Google Sheet" simulada como archivo CSV local (`data/sheet.csv`).
- Sincronización bidireccional:
  1. Al agregar un deal en el CRM, se agrega una fila en la sheet.
  2. Al editar una fila en la sheet, se actualiza el deal en el CRM.
  3. Sincronización automática cada 5 minutos (scheduler interno, tipo cron).
  4. Detección de conflictos: si ambos lados cambiaron el mismo deal, **gana el CRM**.
  5. Log de sincronización con timestamp y cambios detectados.
- Panel web con:
  - Última sincronización y estado.
  - Errores recientes.
  - Historial de cambios.
  - Listado de deals y sheet.
  - Botón para forzar una sincronización manual.
  - Formularios para crear/editar deals y editar filas de la sheet.

## Estructura del pipeline

Etapas del pipeline (en español):
1. Contacto Inicial
2. Calificación
3. Propuesta Enviada
4. Negociación
5. Ganado
6. Perdido

## Instalación

Requiere Python 3.10+.

```bash
cd 03_pipedrive_sheets_sync
python -m venv .venv
# En Windows:
.venv\Scripts\activate
# En macOS / Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

## Ejecución

```bash
uvicorn app.main:app --reload --port 8000
```

Luego abrir en el navegador:

- Panel web: http://localhost:8000/
- API docs (Swagger): http://localhost:8000/docs

La primera vez que se ejecuta, se generan automáticamente:

- `data/crm.json`: base de datos mock del CRM con 100 deals chilenos.
- `data/sheet.csv`: "Google Sheet" simulada replicando los deals.
- `data/sync_log.json`: historial de sincronizaciones.

## Uso

- **Agregar un deal en el CRM**: usar el formulario "Nuevo deal" en el panel. Al sincronizar, aparecerá en la sheet.
- **Editar la sheet**: se puede editar desde el panel (formulario "Editar fila") o directamente modificando el CSV. Al sincronizar, los cambios se propagan al CRM.
- **Forzar sincronización**: botón "Sincronizar ahora" en el panel, o `POST /sync/run`.
- **Ver historial**: sección "Historial de sincronizaciones" en el panel, o `GET /sync/history`.

## Detección de conflictos

Cada deal y cada fila de la sheet tiene un campo `updated_at`. Al sincronizar:

- Si solo cambió en el CRM, se actualiza la sheet.
- Si solo cambió en la sheet, se actualiza el CRM.
- Si ambos cambiaron desde la última sincronización, **el CRM gana** y se registra un conflicto en el log.

## Endpoints principales

- `GET /` - Panel web.
- `GET /deals` - Lista de deals del CRM (JSON).
- `POST /deals` - Crea un deal nuevo.
- `PUT /deals/{deal_id}` - Actualiza un deal.
- `GET /sheet` - Lista las filas de la sheet (JSON).
- `PUT /sheet/{deal_id}` - Actualiza una fila de la sheet.
- `POST /sync/run` - Fuerza una sincronización.
- `GET /sync/history` - Historial de sincronizaciones.
- `GET /sync/last` - Última sincronización.

## Notas

- Todos los montos están en CLP (pesos chilenos), sin decimales.
- Todos los textos y datos están en español, en contexto chileno.
- Este proyecto es una demo local; no requiere acceso real a Pipedrive ni a Google Sheets.
