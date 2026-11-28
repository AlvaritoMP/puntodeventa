# POS Ferias - Sistema de Punto de Venta

Sistema de Punto de Venta portable para ferias móviles de perfumes. Desarrollado en Python con CustomTkinter para una interfaz moderna y profesional.

## Características

- **Autenticación de usuarios** con roles (Administrador/Vendedor)
- **Módulo de ventas** con soporte para pistola lectora de códigos EAN
- **Gestión de productos** con carga masiva desde Excel
- **Historial de boletas** con búsqueda y filtros
- **Dashboard y reportes** con exportación a Excel y PDF
- **Impresión de tickets** en ticketera USB 80mm
- **Base de datos SQLite** portable

## Requisitos

- Python 3.10 o superior
- Sistema operativo: Windows, Linux o macOS

## Instalación

### Windows
1. Descargar e instalar Python desde [python.org](https://www.python.org/downloads/)
   - **Importante**: Marcar "Add Python to PATH" durante la instalación
2. Ejecutar `install.bat`
3. Ejecutar `run.bat` para iniciar el sistema

### Linux/macOS
```bash
chmod +x install.sh run.sh
./install.sh
./run.sh
```

## Uso

### Primer inicio
- Usuario: `admin`
- Contraseña: `admin123`

**Importante**: Cambiar la contraseña del administrador después del primer inicio.

### Módulos

#### 1. Ventas
- Escanear códigos EAN con pistola lectora
- Búsqueda manual de productos
- Datos del cliente (opcional)
- Impresión de tickets

#### 2. Productos
- Ver catálogo completo
- Crear/editar/eliminar productos (solo admin)
- Importar desde Excel
- Exportar catálogo

#### 3. Boletas
- Historial de todas las ventas
- Filtrar por fecha, cliente, estado
- Ver detalle de cada boleta
- Reimprimir tickets
- Anular boletas (solo admin)

#### 4. Reportes
- Resumen de ventas (día/semana/mes)
- Productos más vendidos
- Ventas por vendedor
- Exportar a Excel y PDF

#### 5. Usuarios (solo admin)
- Crear nuevos usuarios
- Asignar roles
- Cambiar contraseñas

#### 6. Configuración (solo admin)
- Datos de la empresa
- Gestión de ferias
- Configuración de impresora

## Importación de Productos desde Excel

El sistema acepta archivos Excel (.xlsx) con las siguientes columnas:

| Columna | Descripción |
|---------|-------------|
| EAN | Código de barras |
| SKU/Código/Referencia | Código interno |
| Descripción | Nombre del producto |
| Precio/PVP/PVP Cliente | Precio de venta |
| Marca | Marca del producto |
| División/Categoría | Categoría |
| Stock/Unidades | Cantidad en stock |

## Impresora de Tickets

Compatible con ticketeras térmicas USB de 80mm que soporten comandos ESC/POS.

Marcas compatibles:
- Epson TM-T20
- Star TSP100
- Bixolon SRP-350
- Genéricas ESC/POS

## Estructura del Proyecto

```
pos_ferias/
├── main.py              # Punto de entrada
├── config.py            # Configuración global
├── requirements.txt     # Dependencias
├── database/
│   ├── connection.py    # Conexión SQLite
│   ├── models.py        # Modelos de datos
│   └── init_db.py       # Inicialización DB
├── modules/
│   ├── auth/            # Autenticación
│   ├── ventas/          # Gestión de ventas
│   ├── productos/       # Gestión de productos
│   ├── boletas/         # Historial de boletas
│   ├── reportes/        # Reportes y estadísticas
│   └── config/          # Configuración del sistema
├── gui/
│   ├── components.py    # Componentes reutilizables
│   ├── login_view.py    # Pantalla de login
│   ├── main_view.py     # Vista principal
│   ├── ventas_view.py   # Módulo de ventas
│   ├── productos_view.py # Gestión de productos
│   ├── boletas_view.py  # Historial de boletas
│   ├── reportes_view.py # Dashboard y reportes
│   ├── usuarios_view.py # Gestión de usuarios
│   └── config_view.py   # Configuración
├── utils/
│   ├── excel_handler.py # Importación/exportación Excel
│   ├── printer.py       # Impresión de tickets
│   └── pdf_generator.py # Generación de PDFs
└── data/
    └── pos_ferias.db    # Base de datos SQLite
```

## Base de Datos

La base de datos SQLite se crea automáticamente en `data/pos_ferias.db` e incluye las siguientes tablas:

- `usuarios`: Usuarios del sistema
- `productos`: Catálogo de productos
- `clientes`: Datos de clientes
- `ferias`: Eventos/ferias
- `notas_venta`: Encabezados de ventas
- `detalle_venta`: Líneas de venta
- `historial_cambios`: Auditoría de cambios
- `configuracion`: Parámetros del sistema

## Generar Ejecutable Portable (.exe)

Para crear un ejecutable portable para Windows que no requiere instalar Python:

### Requisitos previos
- Python 3.10+ instalado
- PyInstaller (`pip install pyinstaller`)
- Todas las dependencias instaladas

### Opción 1: Usar el script batch (Windows)
```batch
build_exe.bat
```

### Opción 2: Usar el script Python (multiplataforma)
```bash
python build_exe.py
```

### Opción 3: Usar PyInstaller directamente
```bash
pip install pyinstaller
pyinstaller POS_Ferias.spec
```

### Resultado
- Carpeta ejecutable: `dist/POS_Ferias/`
- Archivo ZIP portable: `POS_Ferias_portable.zip`

### Distribución
1. Copie toda la carpeta `dist/POS_Ferias/` a cualquier PC Windows
2. Ejecute `POS_Ferias.exe`
3. No se requiere instalar Python ni ninguna dependencia

### Notas importantes
- La base de datos se crea automáticamente en la carpeta `data/`
- Al actualizar, conserve la carpeta `data/` para mantener los datos
- El ejecutable es portable: funciona desde USB, disco externo, etc.

## Soporte

Para reportar problemas o solicitar características, crear un issue en el repositorio.

## Licencia

Uso interno - Todos los derechos reservados.
