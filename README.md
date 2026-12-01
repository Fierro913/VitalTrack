# VitalTrack

VitalTrack es una aplicación web desarrollada con **FastAPI** para gestionar información relacionada con personas con diabetes, sus alimentos y sus mediciones de glucosa.

El sistema permite registrar usuarios, administrar alimentos con fotografías, almacenar mediciones de glucosa y consultar información mediante un panel de estadísticas.

## Objetivo del proyecto

Desarrollar una aplicación web que facilite el registro y seguimiento de información relacionada con la diabetes, integrando una API REST y una interfaz HTML.

El proyecto permite:

- Registrar y administrar usuarios.
- Registrar alimentos asociados a cada usuario.
- Subir y almacenar fotografías de los alimentos.
- Registrar mediciones de glucosa.
- Consultar y buscar información.
- Visualizar estadísticas mediante un dashboard.
- Validar los datos ingresados para mantener la integridad de la información.

## Tecnologías utilizadas

| Tecnología | Uso |
|---|---|
| Python | Lenguaje de programación |
| FastAPI | Desarrollo de la API |
| SQLModel | Modelos y comunicación con la base de datos |
| Pydantic | Validación de datos |
| PostgreSQL | Almacenamiento de información |
| Neon | Servicio de base de datos PostgreSQL |
| Supabase Storage | Almacenamiento de imágenes |
| HTML | Estructura de las páginas |
| Jinja2 | Plantillas HTML |
| Bulma CSS | Estilos de la interfaz |
| Chart.js | Gráficas del dashboard |
| Uvicorn | Servidor de desarrollo |

## Modelos del sistema

### 1. User (Usuario)

Representa a una persona registrada en VitalTrack.

| Campo | Tipo | Descripción |
|---|---|---|
| id | int | Identificador generado por el sistema |
| id_type | enum | Tipo de documento |
| id_number | str | Número de documento, único y obligatorio |
| name | str | Nombre completo |
| email | EmailStr | Correo electrónico válido |
| diabetes_type | enum | Tipo de diabetes |
| status | str | Estado del usuario: active o inactive |

Tipos de documento: `CEDULA`, `PASAPORTE`, `TARJETA_DE_ID`, `EXTRAJERIA`.

Tipos de diabetes: `tipo_1`, `tipo_2`, `gestacional`, `otro`.

### 2. Food (Alimento)

Representa un alimento registrado y asociado a un usuario.

| Campo | Tipo | Descripción |
|---|---|---|
| id | int | Identificador generado por el sistema |
| user_id | int | Usuario al que pertenece el alimento |
| name | str | Nombre del alimento |
| carbs_g | float | Cantidad de carbohidratos en gramos |
| image_url | str | Dirección de la fotografía del alimento |
| status | str | Estado del registro: active o inactive |

Las fotografías se cargan desde el formulario de alimentos y se almacenan mediante Supabase Storage.

### 3. Register (Medición de glucosa)

Representa una medición de glucosa realizada por un usuario.

| Campo | Tipo | Descripción |
|---|---|---|
| id | int | Identificador generado por el sistema |
| user_id | int | Usuario al que pertenece la medición |
| date | datetime | Fecha y hora de la medición |
| glucose_mg_dl | float | Valor de glucosa en mg/dL |
| moment | enum | Momento en que se realiza la medición |
| comida_id | int | Identificador opcional del alimento asociado |
| notes | str | Observaciones de la medición |
| status | str | Estado del registro: active o inactive |

Momentos de medición: `ayunas`, `antes_comida`, `despues_comida`, `antes_dormir`, `otro`.

## Relaciones entre modelos

- Un usuario puede tener varios alimentos registrados.
- Un usuario puede tener varias mediciones de glucosa.
- Una medición puede estar asociada a un alimento.
- El alimento asociado a una medición debe pertenecer al mismo usuario.

## Funcionalidades principales

### Gestión de usuarios
- Crear usuarios.
- Consultar todos los usuarios activos.
- Consultar un usuario por su identificador.
- Filtrar usuarios por tipo de diabetes.
- Actualizar información.
- Desactivar usuarios.

### Gestión de alimentos
- Registrar alimentos asociados a usuarios.
- Registrar la cantidad de carbohidratos.
- Subir fotografías de los alimentos.
- Consultar alimentos registrados.
- Consultar alimentos por usuario.
- Actualizar información y fotografía.
- Desactivar alimentos.

### Gestión de mediciones de glucosa
- Registrar mediciones.
- Asociar opcionalmente una medición con un alimento.
- Consultar mediciones registradas.
- Consultar mediciones por usuario.
- Actualizar mediciones.
- Desactivar mediciones.

### Búsqueda y dashboard
- Buscar usuarios por nombre, documento o correo.
- Buscar alimentos por nombre.
- Consultar estadísticas generales.
- Visualizar promedios y distribución de mediciones.
- Consultar la evolución de glucosa de un usuario.
- Visualizar información relacionada con carbohidratos y mediciones posteriores a las comidas.

## Endpoints de la API

La documentación interactiva se encuentra disponible en `/docs` cuando el servidor está ejecutándose.

| Método | Ruta | Descripción |
|---|---|---|
| POST | `/users/` | Crear usuario |
| GET | `/users/` | Consultar usuarios activos |
| GET | `/users/{user_id}` | Consultar usuario por ID |
| GET | `/users/diabetes/{diabetes_type}` | Filtrar usuarios por tipo de diabetes |
| PATCH | `/users/{user_id}` | Actualizar usuario |
| DELETE | `/users/{user_id}` | Desactivar usuario |
| POST | `/foods/` | Crear alimento |
| GET | `/foods/` | Consultar alimentos activos |
| GET | `/foods/{user_id}` | Consultar alimentos de un usuario |
| PATCH | `/foods/{food_id}` | Actualizar alimento |
| DELETE | `/foods/{food_id}` | Desactivar alimento |
| POST | `/glucose/` | Crear medición |
| GET | `/glucose/` | Consultar mediciones activas |
| GET | `/glucose/{user_id}` | Consultar mediciones de un usuario |
| PATCH | `/glucose/{register_id}` | Actualizar medición |
| DELETE | `/glucose/{register_id}` | Desactivar medición |

## Rutas de la interfaz web

| Ruta | Funcionalidad |
|---|---|
| `/` | Página de inicio |
| `/users/` | Listado de usuarios |
| `/users/new` | Formulario de registro de usuario |
| `/foods/` | Listado de alimentos |
| `/foods/new` | Formulario de registro de alimento |
| `/glucose/` | Listado de mediciones |
| `/glucose/new` | Formulario de registro de medición |
| `/search` | Búsqueda de usuarios y alimentos |
| `/dashboard` | Panel de estadísticas |

## Validaciones y reglas de negocio

- Los campos obligatorios deben contener información válida.
- El correo electrónico debe cumplir el formato correspondiente.
- El número de documento debe ser único.
- La cantidad de carbohidratos no puede ser negativa.
- El valor de glucosa debe ser mayor que cero y no superar 1000 mg/dL.
- Una comida debe estar asociada a un usuario existente y activo.
- Una medición debe pertenecer a un usuario existente y activo.
- Si una medición tiene una comida asociada, esta debe pertenecer al mismo usuario.
- Las fotografías de alimentos deben tener un formato permitido y no superar los 5 MB.
- Los registros eliminados se desactivan mediante un borrado lógico.

## Base de datos y almacenamiento de imágenes

VitalTrack utiliza PostgreSQL para almacenar usuarios, alimentos y mediciones de glucosa.

La conexión se configura mediante la variable `DATABASE_URL` en el archivo `.env`.

Las fotografías de alimentos se almacenan en un bucket de Supabase Storage. La aplicación guarda la dirección pública de cada fotografía en el campo `image_url` del modelo Food.

## Instalación y ejecución

### 1. Clonar el repositorio

```bash
git clone URL_DEL_REPOSITORIO
cd VitalTrack
```

### 2. Crear un entorno virtual

```bash
python -m venv .venv
```

Activar el entorno en Windows:

```bash
.venv\Scripts\activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar las variables de entorno

Crear un archivo `.env` en la raíz del proyecto:

```env
DATABASE_URL=postgresql://USUARIO:CONTRASEÑA@HOST/BASE_DE_DATOS?sslmode=require

STORAGE_BACKEND=supabase
SUPABASE_URL=https://TU_PROYECTO.supabase.co
SUPABASE_SERVICE_KEY=TU_CLAVE_SECRETA
SUPABASE_BUCKET=vitaltrack-images
```

Los valores deben corresponder a las credenciales de los servicios configurados para el proyecto.

**Importante:** el archivo `.env` contiene información privada y no debe subirse al repositorio de GitHub.

### 5. Ejecutar la aplicación

```bash
uvicorn main:app --reload
```

La aplicación estará disponible en:

- Aplicación web: `http://127.0.0.1:8000`
- Documentación de la API: `http://127.0.0.1:8000/docs`

## Datos de prueba

El proyecto cuenta con un script `seed.py` para generar información de ejemplo.

Para cargar los datos:

```bash
python seed.py
```

Para reiniciar las tablas y generar nuevamente los datos:

```bash
python seed.py --reset
```

**Atención:** `--reset` elimina las tablas y sus datos antes de volver a generarlos. Debe utilizarse únicamente cuando se desea reiniciar la base de datos.

## Estructura del proyecto

```text
VitalTrack/
│
├── main.py
├── seed.py
├── requirements.txt
├── README.md
│
├── data/
│   ├── db/
│   │   ├── db_connection.py
│   │   └── operations/
│   └── image_storage.py
│
├── enums/
│   ├── id_type.py
│   ├── Diabetes_type.py
│   └── day_moment.py
│
├── models/
│   ├── user.py
│   ├── food.py
│   └── glucose_register.py
│
├── routers/
│   ├── user.py
│   ├── food.py
│   ├── glucose_register.py
│   └── web.py
│
├── templates/
│   ├── users/
│   ├── foods/
│   ├── glucose/
│   ├── dashboard.html
│   └── index.html
│
└── static/
    ├── css/
    └── js/
```

## Autoría

**Proyecto:** VitalTrack  
**Área:** Desarrollo de Software  
**Tecnología principal:** Python y FastAPI

