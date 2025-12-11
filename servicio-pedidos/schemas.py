from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class ItemPedidoBase(BaseModel):
    """Esquema base de item de pedido"""
    producto_id: int
    cantidad: int = Field(..., gt=0)
    precio_unitario: float = Field(..., gt=0)


class ItemPedidoCreate(ItemPedidoBase):
    """Esquema para crear item de pedido"""
    pass


class ItemPedidoResponse(ItemPedidoBase):
    """Esquema de respuesta de item de pedido"""
    id: int
    pedido_id: int
    subtotal: float

    class Config:
        from_attributes = True


class PedidoBase(BaseModel):
    """Esquema base de pedido"""
    usuario_id: int
    direccion_envio: str = Field(..., min_length=10, max_length=500)
    metodo_pago: str = Field(..., min_length=1, max_length=50)


class PedidoCreate(PedidoBase):
    """Esquema para crear pedido"""
    items: List[ItemPedidoCreate] = Field(..., min_items=1)


class PedidoUpdate(BaseModel):
    """Esquema para actualizar pedido"""
    estado: Optional[str] = Field(None, min_length=1, max_length=50)
    direccion_envio: Optional[str] = Field(None, min_length=10, max_length=500)
    metodo_pago: Optional[str] = Field(None, min_length=1, max_length=50)


class PedidoResponse(PedidoBase):
    """Esquema de respuesta de pedido"""
    id: int
    total: float
    estado: str
    fecha_pedido: datetime
    fecha_actualizacion: Optional[datetime]
    items: List[ItemPedidoResponse] = []

    class Config:
        from_attributes = True
