from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import models
import schemas
from database import engine, get_db

# Crear tablas
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Servicio de Inventario",
    version="1.0.0",
    description="Microservicio para control de stock y movimientos de inventario"
)


@app.get("/health")
def health_check():
    """Endpoint de salud del servicio"""
    return {"status": "ok", "servicio": "inventario"}


@app.post("/inventario/", response_model=schemas.InventarioResponse, status_code=status.HTTP_201_CREATED)
def crear_inventario(inventario: schemas.InventarioCreate, db: Session = Depends(get_db)):
    """Crear un nuevo registro de inventario para un producto"""
    # Verificar si ya existe inventario para este producto
    db_inventario = db.query(models.Inventario).filter(
        models.Inventario.producto_id == inventario.producto_id
    ).first()
    
    if db_inventario:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Ya existe inventario para el producto {inventario.producto_id}"
        )
    
    # Crear el inventario
    db_inventario = models.Inventario(**inventario.dict())
    db.add(db_inventario)
    db.commit()
    db.refresh(db_inventario)
    return db_inventario


@app.get("/inventario/", response_model=List[schemas.InventarioResponse])
def listar_inventario(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Listar todo el inventario con paginación"""
    inventario = db.query(models.Inventario).offset(skip).limit(limit).all()
    return inventario


@app.get("/inventario/producto/{producto_id}", response_model=schemas.InventarioResponse)
def inventario_por_producto(producto_id: int, db: Session = Depends(get_db)):
    """Obtener el inventario de un producto específico"""
    inventario = db.query(models.Inventario).filter(
        models.Inventario.producto_id == producto_id
    ).first()
    
    if not inventario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No se encontró inventario para el producto {producto_id}"
        )
    
    return inventario


@app.put("/inventario/{producto_id}", response_model=schemas.InventarioResponse)
def actualizar_inventario(
    producto_id: int,
    inventario: schemas.InventarioUpdate,
    db: Session = Depends(get_db)
):
    """Actualizar el inventario de un producto"""
    db_inventario = db.query(models.Inventario).filter(
        models.Inventario.producto_id == producto_id
    ).first()
    
    if not db_inventario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No se encontró inventario para el producto {producto_id}"
        )
    
    # Validación: cantidad_reservada no puede ser mayor que cantidad_disponible
    update_data = inventario.dict(exclude_unset=True)
    
    cantidad_disponible = update_data.get("cantidad_disponible", db_inventario.cantidad_disponible)
    cantidad_reservada = update_data.get("cantidad_reservada", db_inventario.cantidad_reservada)
    
    if cantidad_reservada > cantidad_disponible:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La cantidad reservada no puede ser mayor que la cantidad disponible"
        )
    
    # Actualizar solo los campos proporcionados
    for key, value in update_data.items():
        setattr(db_inventario, key, value)
    
    db.commit()
    db.refresh(db_inventario)
    return db_inventario


@app.post("/inventario/movimiento/", response_model=schemas.MovimientoInventarioResponse, status_code=status.HTTP_201_CREATED)
def registrar_movimiento(movimiento: schemas.MovimientoInventarioCreate, db: Session = Depends(get_db)):
    """Registrar un movimiento de inventario (entrada, salida o ajuste)"""
    # Validar tipo de movimiento
    tipos_validos = ["entrada", "salida", "ajuste"]
    if movimiento.tipo_movimiento not in tipos_validos:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Tipo de movimiento inválido. Tipos permitidos: {', '.join(tipos_validos)}"
        )
    
    # Verificar que exista el inventario
    db_inventario = db.query(models.Inventario).filter(
        models.Inventario.producto_id == movimiento.producto_id
    ).first()
    
    if not db_inventario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No se encontró inventario para el producto {movimiento.producto_id}"
        )
    
    # Actualizar inventario según el tipo de movimiento
    if movimiento.tipo_movimiento == "entrada":
        db_inventario.cantidad_disponible += movimiento.cantidad
    elif movimiento.tipo_movimiento == "salida":
        if db_inventario.cantidad_disponible < movimiento.cantidad:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Stock insuficiente. Disponible: {db_inventario.cantidad_disponible}, Solicitado: {movimiento.cantidad}"
            )
        db_inventario.cantidad_disponible -= movimiento.cantidad
    elif movimiento.tipo_movimiento == "ajuste":
        # El ajuste reemplaza la cantidad disponible
        db_inventario.cantidad_disponible = movimiento.cantidad
    
    # Crear el movimiento
    db_movimiento = models.MovimientoInventario(**movimiento.dict())
    db.add(db_movimiento)
    db.commit()
    db.refresh(db_movimiento)
    
    return db_movimiento


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8004)
