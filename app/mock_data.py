"""Generación de datos mock: 100 deals con empresas chilenas ficticias."""

import random
from datetime import datetime, timedelta

from .config import PIPELINE_STAGES


EMPRESAS_CHILENAS = [
    "Constructora Los Andes SpA",
    "Viña Valle del Maipo Ltda",
    "Minera Atacama del Norte SA",
    "Salmones Puerto Montt SpA",
    "Frutícola Rancagua SA",
    "Transportes Bío Bío Ltda",
    "Inmobiliaria Las Condes SpA",
    "Supermercados El Cóndor SA",
    "Ferretería Industrial Maipú Ltda",
    "Panadería Don Pedro SpA",
    "Clínica Santa Isabel SA",
    "Laboratorios Chile Austral Ltda",
    "Textiles Concepción SpA",
    "Agrícola Curicó SA",
    "Pesquera Caldera Ltda",
    "Forestal Arauco del Sur SpA",
    "Librería El Saber Ltda",
    "Cafetería Plaza Ñuñoa SpA",
    "Hotel Mirador Viña SA",
    "Turismo Patagonia Austral Ltda",
    "Constructora Vitacura SpA",
    "Molinos del Maule SA",
    "Bodegas Colchagua Ltda",
    "Importadora Santiago Centro SpA",
    "Exportadora Frutos del Sur SA",
    "Lácteos Osorno Ltda",
    "Cervecería Valdivia SpA",
    "Muebles Temuco SA",
    "Automotriz La Serena Ltda",
    "Repuestos Iquique SpA",
    "Distribuidora Antofagasta SA",
    "Óptica Visión Chillán Ltda",
    "Farmacia San Bernardo SpA",
    "Veterinaria El Galgo SA",
    "Joyería Providencia Ltda",
    "Zapatería Talca SpA",
    "Restaurant Bellavista SA",
    "Pastelería Francesa Ltda",
    "Imprenta Valparaíso SpA",
    "Gráfica Quilpué SA",
    "Software Patagonia Ltda",
    "Desarrollos Digitales Nueva SpA",
    "Marketing Andino SA",
    "Publicidad Cordillera Ltda",
    "Logística Puerto Central SpA",
    "Transportes Rápidos Aconcagua SA",
    "Seguridad Privada Maipú Ltda",
    "Limpieza Industrial Estación SpA",
    "Electricidad Ñuble SA",
    "Climas del Norte Ltda",
    "Riego Tecnológico Copiapó SpA",
    "Invernaderos Los Lagos SA",
    "Semillas Linares Ltda",
    "Fertilizantes Ovalle SpA",
    "Maquinaria Agrícola Melipilla SA",
    "Aceros Lota Ltda",
    "Soldaduras Tomé SpA",
    "Plásticos San Joaquín SA",
    "Reciclajes Puente Alto Ltda",
    "Energías Limpias Calama SpA",
    "Solar del Desierto SA",
    "Viento Magallanes Ltda",
    "Hidroeléctrica Aysén SpA",
    "Acuícola Chiloé SA",
    "Mariscos Ancud Ltda",
    "Congelados del Pacífico SpA",
    "Carnes del Llanquihue SA",
    "Avícola Rengo Ltda",
    "Apícola Valle Central SpA",
    "Flores Quillota SA",
    "Jardinería La Reina Ltda",
    "Paisajismo Lo Barnechea SpA",
    "Arquitectos Providencia SA",
    "Ingeniería Sísmica Chile Ltda",
    "Topografía del Norte SpA",
    "Consultora Legal Santiago SA",
    "Abogados Tributarios Ltda",
    "Contadores Auditores SpA",
    "Recursos Humanos Pacífico SA",
    "Capacitación Profesional Ltda",
    "Educación Austral SpA",
    "Colegio Los Robles SA",
    "Jardín Infantil Pehuén Ltda",
    "Academia de Idiomas Costanera SpA",
    "Gimnasio Vital Fitness SA",
    "Spa Termas del Corazón Ltda",
    "Peluquería Bellas Artes SpA",
    "Barbería Clásica Valpo SA",
    "Eventos y Producciones Andes Ltda",
    "Catering Gourmet Chileno SpA",
    "Helados Artesanos Villarrica SA",
    "Chocolates del Lago Ltda",
    "Café Torrado Los Ríos SpA",
    "Té Ceremonial Oriental SA",
    "Vitivinícola Casablanca Ltda",
    "Destilería Pisco Elqui SpA",
    "Bar Restaurant Lastarria SA",
    "Discoteca Nocturna Reñaca Ltda",
    "Teatro Municipal Barrio SpA",
    "Productora Audiovisual Cine SA",
    "Radio FM Cordillera Ltda",
    "Editorial Austral Chile SpA",
]

NOMBRES = [
    "Juan", "María", "Pedro", "Ana", "Carlos", "Carmen", "Jorge", "Rosa",
    "Luis", "Patricia", "Roberto", "Francisca", "Andrés", "Camila", "Felipe",
    "Isidora", "Matías", "Valentina", "Diego", "Javiera", "Cristián", "Paula",
    "Gonzalo", "Daniela", "Rodrigo",
]

APELLIDOS = [
    "González", "Muñoz", "Rojas", "Díaz", "Pérez", "Soto", "Contreras",
    "Silva", "Martínez", "Sepúlveda", "Morales", "Rodríguez", "López",
    "Fuentes", "Hernández", "Torres", "Araya", "Flores", "Espinoza", "Valenzuela",
]

TITULOS = [
    "Venta de licencias ERP",
    "Implementación sistema de gestión",
    "Contrato mantención anual",
    "Consultoría estratégica Q2",
    "Renovación plataforma cloud",
    "Ampliación servicio de soporte",
    "Capacitación equipo comercial",
    "Proyecto transformación digital",
    "Integración con sistema contable",
    "Migración a nueva plataforma",
    "Servicio de ciberseguridad",
    "Desarrollo sitio web corporativo",
    "Plan de marketing digital",
    "Suministro equipamiento oficina",
    "Contrato servicios profesionales",
]


def _email(nombre: str, apellido: str, empresa: str) -> str:
    dominio = (
        empresa.lower()
        .replace(" ", "")
        .replace("ñ", "n")
        .replace("á", "a").replace("é", "e").replace("í", "i")
        .replace("ó", "o").replace("ú", "u")
        .replace(".", "").replace(",", "")
    )
    dominio = "".join(c for c in dominio if c.isalnum())[:18]
    if not dominio:
        dominio = "empresa"
    n = nombre.lower().replace("á", "a").replace("é", "e").replace("í", "i").replace("ó", "o").replace("ú", "u")
    a = apellido.lower().replace("á", "a").replace("é", "e").replace("í", "i").replace("ó", "o").replace("ú", "u").replace("ñ", "n")
    return f"{n}.{a}@{dominio}.cl"


def _telefono() -> str:
    return f"+569{random.randint(10000000, 99999999)}"


def _fecha_cierre() -> str:
    dias = random.randint(1, 120)
    return (datetime.now() + timedelta(days=dias)).strftime("%Y-%m-%d")


def _updated_at() -> str:
    # Cada deal tiene un updated_at ligeramente distinto en el pasado reciente
    minutos = random.randint(10, 60 * 24 * 7)  # última semana
    return (datetime.now() - timedelta(minutes=minutos)).isoformat(timespec="seconds")


def generar_deals(n: int = 100, seed: int = 42) -> list[dict]:
    """Genera una lista de n deals con datos chilenos ficticios."""
    rng = random.Random(seed)
    random.seed(seed)

    deals: list[dict] = []
    empresas = EMPRESAS_CHILENAS.copy()
    rng.shuffle(empresas)

    # pesos por etapa (más deals en fases intermedias)
    etapa_pesos = {
        "Contacto Inicial": 25,
        "Calificación": 20,
        "Propuesta Enviada": 20,
        "Negociación": 15,
        "Ganado": 12,
        "Perdido": 8,
    }
    etapas_expand: list[str] = []
    for etapa, peso in etapa_pesos.items():
        etapas_expand.extend([etapa] * peso)

    for i in range(1, n + 1):
        empresa = empresas[(i - 1) % len(empresas)]
        nombre = rng.choice(NOMBRES)
        apellido = rng.choice(APELLIDOS)
        contacto = f"{nombre} {apellido}"
        etapa = rng.choice(etapas_expand)

        # Monto CLP entre 500.000 y 180.000.000
        monto = rng.randint(500_000, 180_000_000)
        # Redondear a múltiplos de 10.000
        monto = (monto // 10_000) * 10_000

        prob_base = {
            "Contacto Inicial": (10, 30),
            "Calificación": (25, 50),
            "Propuesta Enviada": (40, 70),
            "Negociación": (55, 85),
            "Ganado": (100, 100),
            "Perdido": (0, 0),
        }[etapa]
        probabilidad = rng.randint(*prob_base)

        deal = {
            "id": i,
            "titulo": rng.choice(TITULOS),
            "empresa": empresa,
            "contacto": contacto,
            "email": _email(nombre, apellido, empresa),
            "telefono": _telefono(),
            "monto_clp": monto,
            "etapa": etapa,
            "probabilidad": probabilidad,
            "fecha_cierre": _fecha_cierre(),
            "updated_at": _updated_at(),
        }
        deals.append(deal)

    # Asegurar que todas las etapas estén representadas al menos una vez
    presentes = {d["etapa"] for d in deals}
    faltantes = [e for e in PIPELINE_STAGES if e not in presentes]
    for idx, etapa in enumerate(faltantes):
        deals[idx]["etapa"] = etapa

    return deals
