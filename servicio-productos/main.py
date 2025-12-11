from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import models
import schemas
from database import engine, get_db

# Crear tablas
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Servicio de Productos",
    version="1.0.0",
    description="Microservicio para gestión de catálogo de productos de ropa"
)


@app.get("/health")
def health_check():
    """Endpoint de salud del servicio"""
    return {"status": "ok", "servicio": "productos"}


@app.post("/productos/", response_model=schemas.ProductoResponse, status_code=status.HTTP_201_CREATED)
def crear_producto(producto: schemas.ProductoCreate, db: Session = Depends(get_db)):
    """Crear un nuevo producto en el catálogo"""
    # Verificar si ya existe un producto con el mismo nombre
    db_producto = db.query(models.Producto).filter(
        models.Producto.nombre == producto.nombre
    ).first()
    
    if db_producto:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Ya existe un producto con el nombre '{producto.nombre}'"
        )
    
    # Crear el producto
    db_producto = models.Producto(**producto.dict())
    db.add(db_producto)
    db.commit()
    db.refresh(db_producto)
    return db_producto


@app.get("/productos/", response_model=List[schemas.ProductoResponse])
def listar_productos(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Listar todos los productos con paginación"""
    productos = db.query(models.Producto).offset(skip).limit(limit).all()
    return productos


@app.get("/productos/{producto_id}", response_model=schemas.ProductoResponse)
def obtener_producto(producto_id: int, db: Session = Depends(get_db)):
    """Obtener un producto específico por su ID"""
    producto = db.query(models.Producto).filter(models.Producto.id == producto_id).first()
    
    if not producto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Producto con ID {producto_id} no encontrado"
        )
    
    return producto


@app.put("/productos/{producto_id}", response_model=schemas.ProductoResponse)
def actualizar_producto(
    producto_id: int,
    producto: schemas.ProductoUpdate,
    db: Session = Depends(get_db)
):
    """Actualizar un producto existente"""
    db_producto = db.query(models.Producto).filter(models.Producto.id == producto_id).first()
    
    if not db_producto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Producto con ID {producto_id} no encontrado"
        )
    
    # Actualizar solo los campos proporcionados
    update_data = producto.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_producto, key, value)
    
    db.commit()
    db.refresh(db_producto)
    return db_producto


@app.delete("/productos/{producto_id}", status_code=status.HTTP_200_OK)
def eliminar_producto(producto_id: int, db: Session = Depends(get_db)):
    """Eliminar (desactivar) un producto del catálogo"""
    db_producto = db.query(models.Producto).filter(models.Producto.id == producto_id).first()
    
    if not db_producto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Producto con ID {producto_id} no encontrado"
        )
    
    # Desactivar en lugar de eliminar
    db_producto.activo = False
    db.commit()
    
    return {"mensaje": f"Producto {producto_id} eliminado correctamente"}


@app.get("/productos/categoria/{categoria}", response_model=List[schemas.ProductoResponse])
def filtrar_por_categoria(categoria: str, db: Session = Depends(get_db)):
    """Filtrar productos por categoría"""
    productos = db.query(models.Producto).filter(
        models.Producto.categoria.ilike(f"%{categoria}%"),
        models.Producto.activo == True
    ).all()
    
    if not productos:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No se encontraron productos en la categoría '{categoria}'"
        )
    
    return productos


@app.get("/productos/buscar/{termino}", response_model=List[schemas.ProductoResponse])
def buscar_productos(termino: str, db: Session = Depends(get_db)):
    """Buscar productos por nombre, descripción o marca"""
    productos = db.query(models.Producto).filter(
        (models.Producto.nombre.ilike(f"%{termino}%") |
         models.Producto.descripcion.ilike(f"%{termino}%") |
         models.Producto.marca.ilike(f"%{termino}%")),
        models.Producto.activo == True
    ).all()
    
    if not productos:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No se encontraron productos que coincidan con '{termino}'"
        )
    
    return productos


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
