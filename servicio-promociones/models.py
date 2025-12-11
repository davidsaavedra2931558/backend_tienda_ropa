from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime
from sqlalchemy.sql import func
from database import Base


class Promocion(Base):
    """Modelo de promociones y descuentos"""
    __tablename__ = "promociones"

    id = Column(Integer, primary_key=True, index=True)
    codigo = Column(String(50), unique=True, nullable=False, index=True)
    descripcion = Column(String(500), nullable=False)
    tipo_descuento = Column(String(50), nullable=False)  # porcentaje, monto_fijo
    valor_descuento = Column(Float, nullable=False)
    fecha_inicio = Column(DateTime(timezone=True), nullable=False)
    fecha_fin = Column(DateTime(timezone=True), nullable=False)
    activo = Column(Boolean, default=True, index=True)
    uso_maximo = Column(Integer, nullable=False, default=1)
    uso_actual = Column(Integer, nullable=False, default=0)
    fecha_creacion = Column(DateTime(timezone=True), server_default=func.now())
