from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class InventarioBase(BaseModel):
    """Esquema base de inventario"""
    producto_id: int
    cantidad_disponible: int = Field(..., ge=0)
    cantidad_reservada: int = Field(default=0, ge=0)
    ubicacion_almacen: Optional[str] = Field(None, max_length=100)


class InventarioCreate(InventarioBase):
    """Esquema para crear inventario"""
    pass


class InventarioUpdate(BaseModel):
    """Esquema para actualizar inventario"""
    cantidad_disponible: Optional[int] = Field(None, ge=0)
    cantidad_reservada: Optional[int] = Field(None, ge=0)
    ubicacion_almacen: Optional[str] = Field(None, max_length=100)


class InventarioResponse(InventarioBase):
    """Esquema de respuesta de inventario"""
    id: int
    fecha_actualizacion: datetime

    class Config:
        from_attributes = True


class MovimientoInventarioBase(BaseModel):
    """Esquema base de movimiento de inventario"""
    producto_id: int
    tipo_movimiento: str = Field(..., min_length=1, max_length=50)
    cantidad: int = Field(..., gt=0)
    motivo: Optional[str] = Field(None, max_length=500)


class MovimientoInventarioCreate(MovimientoInventarioBase):
    """Esquema para crear movimiento de inventario"""
    pass


class MovimientoInventarioResponse(MovimientoInventarioBase):
    """Esquema de respuesta de movimiento de inventario"""
    id: int
    fecha: datetime

    class Config:
        from_attributes = True
