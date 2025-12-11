from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime
from sqlalchemy.sql import func
from database import Base


class Producto(Base):
    """Modelo de producto para la tienda de ropa"""
    __tablename__ = "productos"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(200), nullable=False, index=True)
    descripcion = Column(String(1000))
    precio = Column(Float, nullable=False)
    categoria = Column(String(100), nullable=False, index=True)
    talla = Column(String(20))
    color = Column(String(50))
    genero = Column(String(20))
    marca = Column(String(100), index=True)
    activo = Column(Boolean, default=True)
    fecha_creacion = Column(DateTime(timezone=True), server_default=func.now())
    fecha_actualizacion = Column(DateTime(timezone=True), onupdate=func.now())
