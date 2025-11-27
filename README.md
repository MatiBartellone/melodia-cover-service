# Melodia Cover Service

Microservicio para gestionar las portadas (covers) de canciones, álbumes y playlists en el sistema Melodia.

## Estructura del Proyecto

```
melodia-cover-service/
├── app/
│   ├── api/
│   │   └── v1/
│   ├── controllers/
│   ├── core/
│   ├── errors/
│   ├── models/
│   ├── repositories/
│   ├── schemas/
│   ├── services/
│   ├── utils/
│   └── main.py
├── tests/
├── .env.example
├── .gitignore
├── Dockerfile
├── pytest.ini
├── README.md
└── requirements.txt
```

## Instalación

1. Crear un entorno virtual:
```bash
python -m venv venv
source venv/bin/activate  # En Linux/Mac
```

2. Instalar dependencias:
```bash
pip install -r requirements.txt
```

3. Configurar variables de entorno:
```bash
cp .env.example .env
# Editar .env con tus configuraciones
```

## Ejecución

```bash
uvicorn app.main:app --reload --port 8090
```

## Tests

```bash
pytest
```

## Docker

```bash
docker build -t melodia-cover-service .
docker run -p 8090:8090 melodia-cover-service
```
