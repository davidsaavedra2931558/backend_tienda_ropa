from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base


class Inventario(Base):
    """Modelo de inventario de productos"""
    __tablename__ = "inventario"

    id = Column(Integer, primary_key=True, index=True)
    producto_id = Column(Integer, unique=True, nullable=False, index=True)
    cantidad_disponible = Column(Integer, nullable=False, default=0)
    cantidad_reservada = Column(Integer, nullable=False, default=0)
    ubicacion_almacen = Column(String(100))
    fecha_actualizacion = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())
    
    # Relación con movimientos
    movimientos = relationship("MovimientoInventario", back_populates="inventario", cascade="all, delete-orphan")


class MovimientoInventario(Base):
    """Modelo de movimientos de inventario (entradas/salidas)"""
    __tablename__ = "movimientos_inventario"

    id = Column(Integer, primary_key=True, index=True)
    producto_id = Column(Integer, ForeignKey("inventario.producto_id"), nullable=False, index=True)
    tipo_movimiento = Column(String(50), nullable=False, index=True)  # entrada, salida, ajuste
    cantidad = Column(Integer, nullable=False)
    motivo = Column(String(500))
    fecha = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relación con inventario
    inventario = relationship("Inventario", back_populates="movimientos")
