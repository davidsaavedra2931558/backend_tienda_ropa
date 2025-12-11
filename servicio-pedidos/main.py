from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import models
import schemas
from database import engine, get_db

# Crear tablas
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Servicio de Pedidos",
    version="1.0.0",
    description="Microservicio para gestión de pedidos y órdenes de compra"
)


@app.get("/health")
def health_check():
    """Endpoint de salud del servicio"""
    return {"status": "ok", "servicio": "pedidos"}


@app.post("/pedidos/", response_model=schemas.PedidoResponse, status_code=status.HTTP_201_CREATED)
def crear_pedido(pedido: schemas.PedidoCreate, db: Session = Depends(get_db)):
    """Crear un nuevo pedido con sus items"""
    # Calcular el total del pedido
    total = sum(item.cantidad * item.precio_unitario for item in pedido.items)
    
    # Crear el pedido
    db_pedido = models.Pedido(
        usuario_id=pedido.usuario_id,
        total=total,
        direccion_envio=pedido.direccion_envio,
        metodo_pago=pedido.metodo_pago,
        estado="pendiente"
    )
    db.add(db_pedido)
    db.flush()  # Para obtener el ID del pedido
    
    # Crear los items del pedido
    for item in pedido.items:
        subtotal = item.cantidad * item.precio_unitario
        db_item = models.ItemPedido(
            pedido_id=db_pedido.id,
            producto_id=item.producto_id,
            cantidad=item.cantidad,
            precio_unitario=item.precio_unitario,
            subtotal=subtotal
        )
        db.add(db_item)
    
    db.commit()
    db.refresh(db_pedido)
    return db_pedido


@app.get("/pedidos/", response_model=List[schemas.PedidoResponse])
def listar_pedidos(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Listar todos los pedidos con paginación"""
    pedidos = db.query(models.Pedido).offset(skip).limit(limit).all()
    return pedidos


@app.get("/pedidos/{pedido_id}", response_model=schemas.PedidoResponse)
def obtener_pedido(pedido_id: int, db: Session = Depends(get_db)):
    """Obtener un pedido específico por su ID"""
    pedido = db.query(models.Pedido).filter(models.Pedido.id == pedido_id).first()
    
    if not pedido:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Pedido con ID {pedido_id} no encontrado"
        )
    
    return pedido


@app.get("/pedidos/usuario/{usuario_id}", response_model=List[schemas.PedidoResponse])
def pedidos_por_usuario(usuario_id: int, db: Session = Depends(get_db)):
    """Obtener todos los pedidos de un usuario específico"""
    pedidos = db.query(models.Pedido).filter(
        models.Pedido.usuario_id == usuario_id
    ).all()
    
    if not pedidos:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No se encontraron pedidos para el usuario {usuario_id}"
        )
    
    return pedidos


@app.put("/pedidos/{pedido_id}", response_model=schemas.PedidoResponse)
def actualizar_estado_pedido(
    pedido_id: int,
    pedido: schemas.PedidoUpdate,
    db: Session = Depends(get_db)
):
    """Actualizar el estado o información de un pedido"""
    db_pedido = db.query(models.Pedido).filter(models.Pedido.id == pedido_id).first()
    
    if not db_pedido:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Pedido con ID {pedido_id} no encontrado"
        )
    
    # Validar estados permitidos
    estados_validos = ["pendiente", "procesando", "enviado", "entregado", "cancelado"]
    update_data = pedido.dict(exclude_unset=True)
    
    if "estado" in update_data and update_data["estado"] not in estados_validos:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Estado inválido. Estados permitidos: {', '.join(estados_validos)}"
        )
    
    # Actualizar solo los campos proporcionados
    for key, value in update_data.items():
        setattr(db_pedido, key, value)
    
    db.commit()
    db.refresh(db_pedido)
    return db_pedido


@app.delete("/pedidos/{pedido_id}", status_code=status.HTTP_200_OK)
def cancelar_pedido(pedido_id: int, db: Session = Depends(get_db)):
    """Cancelar un pedido (cambiar estado a cancelado)"""
    db_pedido = db.query(models.Pedido).filter(models.Pedido.id == pedido_id).first()
    
    if not db_pedido:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Pedido con ID {pedido_id} no encontrado"
        )
    
    # Verificar si el pedido ya fue enviado o entregado
    if db_pedido.estado in ["enviado", "entregado"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"No se puede cancelar un pedido con estado '{db_pedido.estado}'"
        )
    
    # Cambiar estado a cancelado
    db_pedido.estado = "cancelado"
    db.commit()
    
    return {"mensaje": f"Pedido {pedido_id} cancelado correctamente"}


@app.get("/pedidos/estado/{estado}", response_model=List[schemas.PedidoResponse])
def filtrar_por_estado(estado: str, db: Session = Depends(get_db)):
    """Filtrar pedidos por estado"""
    # Validar estado
    estados_validos = ["pendiente", "procesando", "enviado", "entregado", "cancelado"]
    if estado not in estados_validos:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Estado inválido. Estados permitidos: {', '.join(estados_validos)}"
        )
    
    pedidos = db.query(models.Pedido).filter(
        models.Pedido.estado == estado
    ).all()
    
    if not pedidos:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No se encontraron pedidos con estado '{estado}'"
        )
    
    return pedidos


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)
