from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class PromocionBase(BaseModel):
    """Esquema base de promoción"""
    codigo: str = Field(..., min_length=3, max_length=50)
    descripcion: str = Field(..., min_length=10, max_length=500)
    tipo_descuento: str = Field(..., min_length=1, max_length=50)
    valor_descuento: float = Field(..., gt=0)
    fecha_inicio: datetime
    fecha_fin: datetime
    uso_maximo: int = Field(default=1, ge=1)


class PromocionCreate(PromocionBase):
    """Esquema para crear promoción"""
    activo: bool = True


class PromocionUpdate(BaseModel):
    """Esquema para actualizar promoción"""
    descripcion: Optional[str] = Field(None, min_length=10, max_length=500)
    tipo_descuento: Optional[str] = Field(None, min_length=1, max_length=50)
    valor_descuento: Optional[float] = Field(None, gt=0)
    fecha_inicio: Optional[datetime] = None
    fecha_fin: Optional[datetime] = None
    activo: Optional[bool] = None
    uso_maximo: Optional[int] = Field(None, ge=1)


class PromocionResponse(PromocionBase):
    """Esquema de respuesta de promoción"""
    id: int
    activo: bool
    uso_actual: int
    fecha_creacion: datetime

    class Config:
        from_attributes = True
