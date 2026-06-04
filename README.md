# Linux Priv-Esc Labs

Linux Priv-Esc Labs es una plataforma web educativa para practicar técnicas de escalada de privilegios en sistemas Linux mediante laboratorios aislados en contenedores Docker.

El objetivo del proyecto es ofrecer un entorno sencillo y guiado en el que los usuarios puedan seleccionar laboratorios concretos, iniciarlos, interactuar con ellos desde una terminal web y validar la solución mediante flags.

## Instalación

Clonar el repositorio:

```bash
git clone https://github.com/diegorruizz/linux_priv_esc_labs.git
cd linux_priv_esc_labs
```

Instalar dependencias:

```bash
pip install -r requirements.txt
```

## Requisitos

Para utilizar los laboratorios es necesario tener Docker instalado y en ejecución.

## Variables de entorno

La aplicación utiliza variables de entorno para configurar la cuenta de correo desde la que se envían los códigos de verificación y recuperación de contraseña.

Crear un archivo `.env` en la raíz del proyecto con el siguiente contenido:

```env
EMAIL_USER=<user@example.com>
EMAIL_APP_PASS=<email_app_password>
```

## Ejecución

Para lanzar la aplicación:

```bash
uvicorn linux_priv_esc_labs:app
```

Después, acceder desde el navegador a:

```text
http://127.0.0.1:8000
```

## Pruebas

El proyecto incluye pruebas unitarias y pruebas de sistema.

Para ejecutar todas:

```bash
pytest tests/test_app.py -v
```

## Estructura general

```text
.
├── linux_priv_esc_labs.py    # Punto de entrada de la aplicación
├── backend/                  # Módulos principales del backend
├── frontend/                 # Plantillas y archivos estáticos
├── labs/                     # Laboratorios Docker
├── guides/                   # Guías de apoyo en PDF
├── tests/                    # Pruebas automatizadas
└── requirements.txt          # Dependencias del proyecto
```

## Aviso

Este proyecto tiene fines exclusivamente académicos y educativos. Los laboratorios están diseñados para ejecutarse en entornos controlados y no deben utilizarse con fines maliciosos.
