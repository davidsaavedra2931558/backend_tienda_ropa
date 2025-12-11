# 🛍️ Tienda de Ropa - Arquitectura de Microservicios

Sistema completo de microservicios para una tienda de ropa online desarrollado con FastAPI y SQLite.

## 📋 Arquitectura del Sistema

El sistema está dividido en **6 servicios independientes**:

- **API Gateway** (Puerto 8000): Punto de entrada principal y enrutador
- **Servicio de Productos** (Puerto 8001): Gestión del catálogo de productos
- **Servicio de Usuarios** (Puerto 8002): Gestión de clientes
- **Servicio de Pedidos** (Puerto 8003): Procesamiento de órdenes de compra
- **Servicio de Inventario** (Puerto 8004): Control de stock
- **Servicio de Promociones** (Puerto 8005): Descuentos y cupones

Cada microservicio tiene su propia base de datos SQLite independiente.

## 🎯 Endpoints Disponibles (32 en total)

### API Gateway (Puerto 8000)
- `GET /` - Información del gateway
- `GET /health` - Estado de todos los microservicios

### Productos (7 endpoints)
- `POST /api/productos/` - Crear producto
- `GET /api/productos/` - Listar productos (paginado)
- `GET /api/productos/{id}` - Obtener producto por ID
- `PUT /api/productos/{id}` - Actualizar producto
- `DELETE /api/productos/{id}` - Eliminar producto
- `GET /api/productos/categoria/{categoria}` - Filtrar por categoría
- `GET /api/productos/buscar/{termino}` - Buscar productos

### Usuarios (6 endpoints)
- `POST /api/usuarios/` - Registrar usuario
- `GET /api/usuarios/` - Listar usuarios (paginado)
- `GET /api/usuarios/{id}` - Obtener usuario por ID
- `GET /api/usuarios/email/{email}` - Buscar por email
- `PUT /api/usuarios/{id}` - Actualizar usuario
- `DELETE /api/usuarios/{id}` - Desactivar usuario

### Pedidos (7 endpoints)
- `POST /api/pedidos/` - Crear pedido
- `GET /api/pedidos/` - Listar pedidos (paginado)
- `GET /api/pedidos/{id}` - Obtener pedido por ID
- `GET /api/pedidos/usuario/{usuario_id}` - Pedidos por usuario
- `PUT /api/pedidos/{id}` - Actualizar estado
- `DELETE /api/pedidos/{id}` - Cancelar pedido
- `GET /api/pedidos/estado/{estado}` - Filtrar por estado

### Inventario (5 endpoints)
- `POST /api/inventario/` - Crear inventario
- `GET /api/inventario/` - Listar inventario (paginado)
- `GET /api/inventario/producto/{producto_id}` - Inventario por producto
- `PUT /api/inventario/{producto_id}` - Actualizar inventario
- `POST /api/inventario/movimiento/` - Registrar movimiento

### Promociones (5 endpoints)
- `POST /api/promociones/` - Crear promoción
- `GET /api/promociones/` - Listar promociones (paginado)
- `GET /api/promociones/{id}` - Obtener promoción por ID
- `GET /api/promociones/codigo/{codigo}` - Validar código
- `PUT /api/promociones/{id}/usar` - Usar promoción

## 🚀 Instalación y Ejecución

### Opción 1: Ejecutar con Python (Desarrollo)

1. **Instalar dependencias en cada microservicio:**

```powershell
# API Gateway
cd api-gateway
pip install -r requirements.txt

# Servicio de Productos
cd ..\servicio-productos
pip install -r requirements.txt

# Servicio de Usuarios
cd ..\servicio-usuarios
pip install -r requirements.txt

# Servicio de Pedidos
cd ..\servicio-pedidos
pip install -r requirements.txt

# Servicio de Inventario
cd ..\servicio-inventario
pip install -r requirements.txt

# Servicio de Promociones
cd ..\servicio-promociones
pip install -r requirements.txt
```

2. **Ejecutar cada servicio en terminales separadas:**

```powershell
# Terminal 1 - Servicio de Productos
cd servicio-productos
uvicorn main:app --port 8001 --reload

# Terminal 2 - Servicio de Usuarios
cd servicio-usuarios
uvicorn main:app --port 8002 --reload

# Terminal 3 - Servicio de Pedidos
cd servicio-pedidos
uvicorn main:app --port 8003 --reload

# Terminal 4 - Servicio de Inventario
cd servicio-inventario
uvicorn main:app --port 8004 --reload

# Terminal 5 - Servicio de Promociones
cd servicio-promociones
uvicorn main:app --port 8005 --reload

# Terminal 6 - API Gateway
cd api-gateway
uvicorn main:app --port 8000 --reload
```

### Opción 2: Ejecutar con Docker Compose

1. **Crear Dockerfile en cada servicio:**

Crea un archivo `Dockerfile` en cada carpeta de servicio con el siguiente contenido:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8001"]
```

**Nota:** Cambia el puerto en la última línea según el servicio:
- Productos: 8001
- Usuarios: 8002
- Pedidos: 8003
- Inventario: 8004
- Promociones: 8005
- Gateway: 8000

2. **Ejecutar todos los servicios:**

```powershell
docker-compose up --build
```

## 📊 Verificar que todo funciona

Una vez iniciados todos los servicios, verifica el estado:

```powershell
# Consultar el estado de todos los microservicios
Invoke-WebRequest -Uri http://localhost:8000/health | Select-Object -ExpandProperty Content
```

## 📖 Documentación Interactiva

Cada servicio tiene su propia documentación interactiva Swagger UI:

- **API Gateway:** http://localhost:8000/docs
- **Productos:** http://localhost:8001/docs
- **Usuarios:** http://localhost:8002/docs
- **Pedidos:** http://localhost:8003/docs
- **Inventario:** http://localhost:8004/docs
- **Promociones:** http://localhost:8005/docs

## 🔧 Tecnologías Utilizadas

- **FastAPI 0.109.0** - Framework web moderno y rápido
- **SQLAlchemy 2.0.25** - ORM para Python
- **Pydantic 2.5.3** - Validación de datos
- **SQLite** - Base de datos ligera (una por microservicio)
- **Uvicorn 0.27.0** - Servidor ASGI
- **httpx 0.26.0** - Cliente HTTP asíncrono (para el Gateway)

## 📁 Estructura del Proyecto

```
micros_ropa/
│
├── api-gateway/
│   ├── main.py
│   └── requirements.txt
│
├── servicio-productos/
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   ├── database.py
│   ├── productos.db (se crea automáticamente)
│   └── requirements.txt
│
├── servicio-usuarios/
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   ├── database.py
│   ├── usuarios.db (se crea automáticamente)
│   └── requirements.txt
│
├── servicio-pedidos/
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   ├── database.py
│   ├── pedidos.db (se crea automáticamente)
│   └── requirements.txt
│
├── servicio-inventario/
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   ├── database.py
│   ├── inventario.db (se crea automáticamente)
│   └── requirements.txt
│
├── servicio-promociones/
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   ├── database.py
│   ├── promociones.db (se crea automáticamente)
│   └── requirements.txt
│
├── docker-compose.yml
└── README.md
```

## 💡 Ejemplos de Uso

### Crear un producto

```powershell
$body = @{
    nombre = "Camiseta Básica"
    descripcion = "Camiseta de algodón 100%"
    precio = 29.99
    categoria = "Camisetas"
    talla = "M"
    color = "Azul"
    genero = "Unisex"
    marca = "BasicWear"
} | ConvertTo-Json

Invoke-WebRequest -Uri http://localhost:8000/api/productos/ -Method POST -Body $body -ContentType "application/json"
```

### Registrar un usuario

```powershell
$body = @{
    email = "cliente@ejemplo.com"
    nombre = "Juan"
    apellido = "Pérez"
    telefono = "+34123456789"
    direccion = "Calle Principal 123"
    ciudad = "Madrid"
    pais = "España"
    codigo_postal = "28001"
} | ConvertTo-Json

Invoke-WebRequest -Uri http://localhost:8000/api/usuarios/ -Method POST -Body $body -ContentType "application/json"
```

### Crear un pedido

```powershell
$body = @{
    usuario_id = 1
    direccion_envio = "Calle Principal 123, Madrid, España"
    metodo_pago = "tarjeta"
    items = @(
        @{
            producto_id = 1
            cantidad = 2
            precio_unitario = 29.99
        }
    )
} | ConvertTo-Json -Depth 3

Invoke-WebRequest -Uri http://localhost:8000/api/pedidos/ -Method POST -Body $body -ContentType "application/json"
```

## 🛡️ Características de Seguridad y Validación

- ✅ Validación estricta con Pydantic
- ✅ Manejo de errores con HTTPException
- ✅ Validación de unicidad (emails, códigos de promoción)
- ✅ Timestamps automáticos para auditoría
- ✅ Validaciones de negocio (stock, fechas, estados)
- ✅ Paginación en endpoints de listado
- ✅ Índices en campos frecuentemente consultados

## 🔄 Estados de Pedidos

Los pedidos pueden tener los siguientes estados:
- `pendiente` - Pedido creado, esperando procesamiento
- `procesando` - Pedido en preparación
- `enviado` - Pedido en camino
- `entregado` - Pedido entregado al cliente
- `cancelado` - Pedido cancelado

## 🎫 Tipos de Descuento

Las promociones pueden ser de dos tipos:
- `porcentaje` - Descuento en porcentaje (ej. 20%)
- `monto_fijo` - Descuento en monto fijo (ej. $10)

## 📦 Movimientos de Inventario

El inventario registra tres tipos de movimientos:
- `entrada` - Ingreso de mercancía
- `salida` - Venta o retiro de mercancía
- `ajuste` - Corrección de inventario

## 🤝 Contribuciones

Este proyecto es una arquitectura de ejemplo para aprendizaje. Siéntete libre de modificarlo según tus necesidades.

## 📝 Notas Importantes

- Las bases de datos SQLite se crean automáticamente al iniciar cada servicio
- Cada microservicio es independiente y puede escalarse por separado
- El API Gateway actúa como proxy hacia los microservicios
- Todos los endpoints incluyen validación de datos y manejo de errores
- La documentación interactiva está disponible en cada servicio

## 🚦 Pruebas Rápidas

```powershell
# Verificar que todos los servicios están corriendo
Invoke-WebRequest -Uri http://localhost:8000/health

# Listar productos
Invoke-WebRequest -Uri http://localhost:8000/api/productos/

# Listar usuarios
Invoke-WebRequest -Uri http://localhost:8000/api/usuarios/

# Listar pedidos
Invoke-WebRequest -Uri http://localhost:8000/api/pedidos/

# Listar inventario
Invoke-WebRequest -Uri http://localhost:8000/api/inventario/

# Listar promociones
Invoke-WebRequest -Uri http://localhost:8000/api/promociones/
```

---

**Desarrollado con FastAPI y SQLite** 🚀
