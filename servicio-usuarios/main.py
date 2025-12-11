from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import models
import schemas
from database import engine, get_db

# Crear tablas
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Servicio de Usuarios",
    version="1.0.0",
    description="Microservicio para gestión de clientes de la tienda"
)


@app.get("/health")
def health_check():
    """Endpoint de salud del servicio"""
    return {"status": "ok", "servicio": "usuarios"}


@app.post("/usuarios/", response_model=schemas.UsuarioResponse, status_code=status.HTTP_201_CREATED)
def registrar_usuario(usuario: schemas.UsuarioCreate, db: Session = Depends(get_db)):
    """Registrar un nuevo usuario/cliente"""
    # Verificar si ya existe un usuario con el mismo email
    db_usuario = db.query(models.Usuario).filter(
        models.Usuario.email == usuario.email
    ).first()
    
    if db_usuario:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Ya existe un usuario con el email '{usuario.email}'"
        )
    
    # Crear el usuario
    db_usuario = models.Usuario(**usuario.dict())
    db.add(db_usuario)
    db.commit()
    db.refresh(db_usuario)
    return db_usuario


@app.get("/usuarios/", response_model=List[schemas.UsuarioResponse])
def listar_usuarios(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Listar todos los usuarios con paginación"""
    usuarios = db.query(models.Usuario).offset(skip).limit(limit).all()
    return usuarios


@app.get("/usuarios/{usuario_id}", response_model=schemas.UsuarioResponse)
def obtener_usuario(usuario_id: int, db: Session = Depends(get_db)):
    """Obtener un usuario específico por su ID"""
    usuario = db.query(models.Usuario).filter(models.Usuario.id == usuario_id).first()
    
    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Usuario con ID {usuario_id} no encontrado"
        )
    
    return usuario


@app.get("/usuarios/email/{email}", response_model=schemas.UsuarioResponse)
def buscar_por_email(email: str, db: Session = Depends(get_db)):
    """Buscar un usuario por su email"""
    usuario = db.query(models.Usuario).filter(models.Usuario.email == email).first()
    
    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Usuario con email '{email}' no encontrado"
        )
    
    return usuario


@app.put("/usuarios/{usuario_id}", response_model=schemas.UsuarioResponse)
def actualizar_usuario(
    usuario_id: int,
    usuario: schemas.UsuarioUpdate,
    db: Session = Depends(get_db)
):
    """Actualizar información de un usuario"""
    db_usuario = db.query(models.Usuario).filter(models.Usuario.id == usuario_id).first()
    
    if not db_usuario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Usuario con ID {usuario_id} no encontrado"
        )
    
    # Verificar si se está cambiando el email y si ya existe
    update_data = usuario.dict(exclude_unset=True)
    if "email" in update_data and update_data["email"] != db_usuario.email:
        email_existe = db.query(models.Usuario).filter(
            models.Usuario.email == update_data["email"]
        ).first()
        if email_existe:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"El email '{update_data['email']}' ya está en uso"
            )
    
    # Actualizar solo los campos proporcionados
    for key, value in update_data.items():
        setattr(db_usuario, key, value)
    
    db.commit()
    db.refresh(db_usuario)
    return db_usuario


@app.delete("/usuarios/{usuario_id}", status_code=status.HTTP_200_OK)
def desactivar_usuario(usuario_id: int, db: Session = Depends(get_db)):
    """Desactivar una cuenta de usuario"""
    db_usuario = db.query(models.Usuario).filter(models.Usuario.id == usuario_id).first()
    
    if not db_usuario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Usuario con ID {usuario_id} no encontrado"
        )
    
    # Desactivar en lugar de eliminar
    db_usuario.activo = False
    db.commit()
    
    return {"mensaje": f"Usuario {usuario_id} desactivado correctamente"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
