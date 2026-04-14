"""Modelos Pydantic para la API."""

from typing import Optional
from pydantic import BaseModel, Field


class DealBase(BaseModel):
    titulo: str = Field(..., description="Título del deal")
    empresa: str
    contacto: str
    email: str
    telefono: str
    monto_clp: int = Field(..., ge=0, description="Monto en pesos chilenos (CLP)")
    etapa: str
    probabilidad: int = Field(..., ge=0, le=100)
    fecha_cierre: str


class DealCreate(DealBase):
    pass


class DealUpdate(BaseModel):
    titulo: Optional[str] = None
    empresa: Optional[str] = None
    contacto: Optional[str] = None
    email: Optional[str] = None
    telefono: Optional[str] = None
    monto_clp: Optional[int] = None
    etapa: Optional[str] = None
    probabilidad: Optional[int] = None
    fecha_cierre: Optional[str] = None


class Deal(DealBase):
    id: int
    updated_at: str


class SheetRowUpdate(BaseModel):
    titulo: Optional[str] = None
    empresa: Optional[str] = None
    contacto: Optional[str] = None
    email: Optional[str] = None
    telefono: Optional[str] = None
    monto_clp: Optional[int] = None
    etapa: Optional[str] = None
    probabilidad: Optional[int] = None
    fecha_cierre: Optional[str] = None
