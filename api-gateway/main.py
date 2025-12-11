from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import httpx
from typing import Dict, Any

app = FastAPI(
    title="API Gateway - Tienda de Ropa",
    version="1.0.0",
    description="Gateway principal para la arquitectura de microservicios"
)

# Configuración de CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# URLs de los microservicios
SERVICIOS = {
    "productos": "http://localhost:8001",
    "usuarios": "http://localhost:8002",
    "pedidos": "http://localhost:8003",
    "inventario": "http://localhost:8004",
    "promociones": "http://localhost:8005"
}


@app.get("/")
async def root():
    """Endpoint raíz del API Gateway"""
    return {
        "mensaje": "API Gateway - Tienda de Ropa Online",
        "version": "1.0.0",
        "servicios_disponibles": list(SERVICIOS.keys())
    }


@app.get("/health")
async def health_check():
    """Verificar el estado de todos los microservicios"""
    estados = {}
    
    async with httpx.AsyncClient(timeout=5.0) as client:
        for nombre, url in SERVICIOS.items():
            try:
                response = await client.get(f"{url}/health")
                estados[nombre] = {
                    "estado": "activo" if response.status_code == 200 else "error",
                    "codigo": response.status_code
                }
            except Exception as e:
                estados[nombre] = {
                    "estado": "inactivo",
                    "error": str(e)
                }
    
    return {
        "gateway": "activo",
        "microservicios": estados
    }


async def proxy_request(
    servicio: str,
    endpoint: str,
    method: str = "GET",
    data: Dict[Any, Any] = None,
    params: Dict[str, Any] = None
):
    """Función auxiliar para hacer proxy de requests a los microservicios"""
    if servicio not in SERVICIOS:
        raise HTTPException(status_code=404, detail=f"Servicio '{servicio}' no encontrado")
    
    url = f"{SERVICIOS[servicio]}{endpoint}"
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            if method == "GET":
                response = await client.get(url, params=params)
            elif method == "POST":
                response = await client.post(url, json=data)
            elif method == "PUT":
                response = await client.put(url, json=data)
            elif method == "DELETE":
                response = await client.delete(url)
            else:
                raise HTTPException(status_code=400, detail="Método HTTP no soportado")
            
            if response.status_code >= 400:
                raise HTTPException(status_code=response.status_code, detail=response.json())
            
            return response.json()
        except httpx.TimeoutException:
            raise HTTPException(status_code=504, detail=f"Timeout al conectar con {servicio}")
        except httpx.ConnectError:
            raise HTTPException(status_code=503, detail=f"Servicio {servicio} no disponible")
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))


# ==================== RUTAS DE PRODUCTOS ====================

@app.get("/api/productos/")
async def listar_productos(skip: int = 0, limit: int = 100):
    """Listar todos los productos"""
    return await proxy_request("productos", f"/productos/?skip={skip}&limit={limit}")


@app.post("/api/productos/")
async def crear_producto(producto: Dict[str, Any]):
    """Crear un nuevo producto"""
    return await proxy_request("productos", "/productos/", method="POST", data=producto)


@app.get("/api/productos/{producto_id}")
async def obtener_producto(producto_id: int):
    """Obtener un producto específico"""
    return await proxy_request("productos", f"/productos/{producto_id}")


@app.put("/api/productos/{producto_id}")
async def actualizar_producto(producto_id: int, producto: Dict[str, Any]):
    """Actualizar un producto"""
    return await proxy_request("productos", f"/productos/{producto_id}", method="PUT", data=producto)


@app.delete("/api/productos/{producto_id}")
async def eliminar_producto(producto_id: int):
    """Eliminar un producto"""
    return await proxy_request("productos", f"/productos/{producto_id}", method="DELETE")


@app.get("/api/productos/categoria/{categoria}")
async def filtrar_por_categoria(categoria: str):
    """Filtrar productos por categoría"""
    return await proxy_request("productos", f"/productos/categoria/{categoria}")


@app.get("/api/productos/buscar/{termino}")
async def buscar_productos(termino: str):
    """Buscar productos por término"""
    return await proxy_request("productos", f"/productos/buscar/{termino}")


# ==================== RUTAS DE USUARIOS ====================

@app.post("/api/usuarios/")
async def registrar_usuario(usuario: Dict[str, Any]):
    """Registrar un nuevo usuario"""
    return await proxy_request("usuarios", "/usuarios/", method="POST", data=usuario)


@app.get("/api/usuarios/")
async def listar_usuarios(skip: int = 0, limit: int = 100):
    """Listar todos los usuarios"""
    return await proxy_request("usuarios", f"/usuarios/?skip={skip}&limit={limit}")


@app.get("/api/usuarios/{usuario_id}")
async def obtener_usuario(usuario_id: int):
    """Obtener un usuario específico"""
    return await proxy_request("usuarios", f"/usuarios/{usuario_id}")


@app.get("/api/usuarios/email/{email}")
async def buscar_por_email(email: str):
    """Buscar usuario por email"""
    return await proxy_request("usuarios", f"/usuarios/email/{email}")


@app.put("/api/usuarios/{usuario_id}")
async def actualizar_usuario(usuario_id: int, usuario: Dict[str, Any]):
    """Actualizar un usuario"""
    return await proxy_request("usuarios", f"/usuarios/{usuario_id}", method="PUT", data=usuario)


@app.delete("/api/usuarios/{usuario_id}")
async def desactivar_usuario(usuario_id: int):
    """Desactivar un usuario"""
    return await proxy_request("usuarios", f"/usuarios/{usuario_id}", method="DELETE")


# ==================== RUTAS DE PEDIDOS ====================

@app.post("/api/pedidos/")
async def crear_pedido(pedido: Dict[str, Any]):
    """Crear un nuevo pedido"""
    return await proxy_request("pedidos", "/pedidos/", method="POST", data=pedido)


@app.get("/api/pedidos/")
async def listar_pedidos(skip: int = 0, limit: int = 100):
    """Listar todos los pedidos"""
    return await proxy_request("pedidos", f"/pedidos/?skip={skip}&limit={limit}")


@app.get("/api/pedidos/{pedido_id}")
async def obtener_pedido(pedido_id: int):
    """Obtener un pedido específico"""
    return await proxy_request("pedidos", f"/pedidos/{pedido_id}")


@app.get("/api/pedidos/usuario/{usuario_id}")
async def pedidos_por_usuario(usuario_id: int):
    """Obtener pedidos de un usuario"""
    return await proxy_request("pedidos", f"/pedidos/usuario/{usuario_id}")


@app.put("/api/pedidos/{pedido_id}")
async def actualizar_estado_pedido(pedido_id: int, pedido: Dict[str, Any]):
    """Actualizar estado de un pedido"""
    return await proxy_request("pedidos", f"/pedidos/{pedido_id}", method="PUT", data=pedido)


@app.delete("/api/pedidos/{pedido_id}")
async def cancelar_pedido(pedido_id: int):
    """Cancelar un pedido"""
    return await proxy_request("pedidos", f"/pedidos/{pedido_id}", method="DELETE")


@app.get("/api/pedidos/estado/{estado}")
async def filtrar_por_estado(estado: str):
    """Filtrar pedidos por estado"""
    return await proxy_request("pedidos", f"/pedidos/estado/{estado}")


# ==================== RUTAS DE INVENTARIO ====================

@app.post("/api/inventario/")
async def crear_inventario(inventario: Dict[str, Any]):
    """Crear registro de inventario"""
    return await proxy_request("inventario", "/inventario/", method="POST", data=inventario)


@app.get("/api/inventario/")
async def listar_inventario(skip: int = 0, limit: int = 100):
    """Listar todo el inventario"""
    return await proxy_request("inventario", f"/inventario/?skip={skip}&limit={limit}")


@app.get("/api/inventario/producto/{producto_id}")
async def inventario_por_producto(producto_id: int):
    """Obtener inventario de un producto"""
    return await proxy_request("inventario", f"/inventario/producto/{producto_id}")


@app.put("/api/inventario/{producto_id}")
async def actualizar_inventario(producto_id: int, inventario: Dict[str, Any]):
    """Actualizar inventario de un producto"""
    return await proxy_request("inventario", f"/inventario/{producto_id}", method="PUT", data=inventario)


@app.post("/api/inventario/movimiento/")
async def registrar_movimiento(movimiento: Dict[str, Any]):
    """Registrar movimiento de inventario"""
    return await proxy_request("inventario", "/inventario/movimiento/", method="POST", data=movimiento)


# ==================== RUTAS DE PROMOCIONES ====================

@app.post("/api/promociones/")
async def crear_promocion(promocion: Dict[str, Any]):
    """Crear una nueva promoción"""
    return await proxy_request("promociones", "/promociones/", method="POST", data=promocion)


@app.get("/api/promociones/")
async def listar_promociones(skip: int = 0, limit: int = 100):
    """Listar todas las promociones"""
    return await proxy_request("promociones", f"/promociones/?skip={skip}&limit={limit}")


@app.get("/api/promociones/{promocion_id}")
async def obtener_promocion(promocion_id: int):
    """Obtener una promoción específica"""
    return await proxy_request("promociones", f"/promociones/{promocion_id}")


@app.get("/api/promociones/codigo/{codigo}")
async def validar_codigo(codigo: str):
    """Validar un código de promoción"""
    return await proxy_request("promociones", f"/promociones/codigo/{codigo}")


@app.put("/api/promociones/{promocion_id}/usar")
async def usar_promocion(promocion_id: int):
    """Usar una promoción"""
    return await proxy_request("promociones", f"/promociones/{promocion_id}/usar", method="PUT")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
