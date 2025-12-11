from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class ProductoBase(BaseModel):
    """Esquema base de producto"""
    nombre: str = Field(..., min_length=1, max_length=200)
    descripcion: Optional[str] = Field(None, max_length=1000)
    precio: float = Field(..., gt=0)
    categoria: str = Field(..., min_length=1, max_length=100)
    talla: Optional[str] = Field(None, max_length=20)
    color: Optional[str] = Field(None, max_length=50)
    genero: Optional[str] = Field(None, max_length=20)
    marca: Optional[str] = Field(None, max_length=100)


class ProductoCreate(ProductoBase):
    """Esquema para crear producto"""
    activo: bool = True


class ProductoUpdate(BaseModel):
    """Esquema para actualizar producto"""
    nombre: Optional[str] = Field(None, min_length=1, max_length=200)
    descripcion: Optional[str] = Field(None, max_length=1000)
    precio: Optional[float] = Field(None, gt=0)
    categoria: Optional[str] = Field(None, min_length=1, max_length=100)
    talla: Optional[str] = Field(None, max_length=20)
    color: Optional[str] = Field(None, max_length=50)
    genero: Optional[str] = Field(None, max_length=20)
    marca: Optional[str] = Field(None, max_length=100)
    activo: Optional[bool] = None


class ProductoResponse(ProductoBase):
    """Esquema de respuesta de producto"""
    id: int
    activo: bool
    fecha_creacion: datetime
    fecha_actualizacion: Optional[datetime]

    class Config:
        from_attributes = True
