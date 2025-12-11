from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
import models
import schemas
from database import engine, get_db

# Crear tablas
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Servicio de Promociones",
    version="1.0.0",
    description="Microservicio para gestión de descuentos y cupones promocionales"
)


@app.get("/health")
def health_check():
    """Endpoint de salud del servicio"""
    return {"status": "ok", "servicio": "promociones"}


@app.post("/promociones/", response_model=schemas.PromocionResponse, status_code=status.HTTP_201_CREATED)
def crear_promocion(promocion: schemas.PromocionCreate, db: Session = Depends(get_db)):
    """Crear una nueva promoción o cupón de descuento"""
    # Verificar si ya existe una promoción con el mismo código
    db_promocion = db.query(models.Promocion).filter(
        models.Promocion.codigo == promocion.codigo.upper()
    ).first()
    
    if db_promocion:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Ya existe una promoción con el código '{promocion.codigo}'"
        )
    
    # Validar fechas
    if promocion.fecha_fin <= promocion.fecha_inicio:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La fecha de fin debe ser posterior a la fecha de inicio"
        )
    
    # Validar tipo de descuento
    tipos_validos = ["porcentaje", "monto_fijo"]
    if promocion.tipo_descuento not in tipos_validos:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Tipo de descuento inválido. Tipos permitidos: {', '.join(tipos_validos)}"
        )
    
    # Validar valor de descuento
    if promocion.tipo_descuento == "porcentaje" and promocion.valor_descuento > 100:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El porcentaje de descuento no puede ser mayor a 100"
        )
    
    # Crear la promoción
    promocion_data = promocion.dict()
    promocion_data["codigo"] = promocion_data["codigo"].upper()
    db_promocion = models.Promocion(**promocion_data)
    db.add(db_promocion)
    db.commit()
    db.refresh(db_promocion)
    return db_promocion


@app.get("/promociones/", response_model=List[schemas.PromocionResponse])
def listar_promociones(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Listar todas las promociones con paginación"""
    promociones = db.query(models.Promocion).offset(skip).limit(limit).all()
    return promociones


@app.get("/promociones/{promocion_id}", response_model=schemas.PromocionResponse)
def obtener_promocion(promocion_id: int, db: Session = Depends(get_db)):
    """Obtener una promoción específica por su ID"""
    promocion = db.query(models.Promocion).filter(
        models.Promocion.id == promocion_id
    ).first()
    
    if not promocion:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Promoción con ID {promocion_id} no encontrada"
        )
    
    return promocion


@app.get("/promociones/codigo/{codigo}", response_model=schemas.PromocionResponse)
def validar_codigo(codigo: str, db: Session = Depends(get_db)):
    """Validar un código de promoción y verificar si está disponible"""
    promocion = db.query(models.Promocion).filter(
        models.Promocion.codigo == codigo.upper()
    ).first()
    
    if not promocion:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Código de promoción '{codigo}' no encontrado"
        )
    
    # Verificar si está activa
    if not promocion.activo:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Esta promoción está desactivada"
        )
    
    # Verificar fecha de vigencia
    ahora = datetime.now()
    if ahora < promocion.fecha_inicio:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Esta promoción aún no está vigente"
        )
    
    if ahora > promocion.fecha_fin:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Esta promoción ha expirado"
        )
    
    # Verificar usos disponibles
    if promocion.uso_actual >= promocion.uso_maximo:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Esta promoción ha alcanzado el máximo de usos permitidos"
        )
    
    return promocion


@app.put("/promociones/{promocion_id}/usar", response_model=schemas.PromocionResponse)
def usar_promocion(promocion_id: int, db: Session = Depends(get_db)):
    """Registrar el uso de una promoción (incrementar contador)"""
    db_promocion = db.query(models.Promocion).filter(
        models.Promocion.id == promocion_id
    ).first()
    
    if not db_promocion:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Promoción con ID {promocion_id} no encontrada"
        )
    
    # Verificar si está activa
    if not db_promocion.activo:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Esta promoción está desactivada"
        )
    
    # Verificar fecha de vigencia
    ahora = datetime.now()
    if ahora < db_promocion.fecha_inicio or ahora > db_promocion.fecha_fin:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Esta promoción no está vigente"
        )
    
    # Verificar usos disponibles
    if db_promocion.uso_actual >= db_promocion.uso_maximo:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Esta promoción ha alcanzado el máximo de usos permitidos"
        )
    
    # Incrementar contador de uso
    db_promocion.uso_actual += 1
    
    # Desactivar si alcanzó el máximo de usos
    if db_promocion.uso_actual >= db_promocion.uso_maximo:
        db_promocion.activo = False
    
    db.commit()
    db.refresh(db_promocion)
    return db_promocion


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8005)
