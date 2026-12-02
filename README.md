Nolbell Marmol
2025-1226

# Gastos Selenium: pruebas automatizadas

Proyecto de la Tarea 4 (Pruebas Automatizadas con Selenium). Incluye una aplicación web de gastos personales hecha con Flask y SQLite, con login y CRUD, y sus pruebas automatizadas en Python con Selenium WebDriver y pytest.

## Historias de usuario

Las historias están documentadas en Jira, con criterios de aceptación y de rechazo:
https://itla-team-nuzzfjnd.atlassian.net/jira/software/projects/SCRUM/boards/1

| Clave | Historia | Archivo de pruebas |
|-------|----------|--------------------|
| SCRUM-5 | HU-01: Iniciar sesión | `tests/test_login.py` |
| SCRUM-6 | HU-02: Crear un gasto | `tests/test_crear.py` |
| SCRUM-7 | HU-03: Consultar la lista de gastos | `tests/test_consultar.py` |
| SCRUM-8 | HU-04: Editar un gasto | `tests/test_editar.py` |
| SCRUM-9 | HU-05: Eliminar un gasto | `tests/test_eliminar.py` |

Cada historia tiene pruebas de camino feliz, negativas y de límites (24 pruebas en total).

## Cómo ejecutarlo

1. Crear el entorno e instalar las dependencias:

```
python -m venv .venv
.venv\Scripts\activate
python -m pip install flask selenium pytest pytest-html
```

2. Encender la aplicación en una terminal (queda en http://127.0.0.1:5000, usuario `admin`, contraseña `1234`):

```
python app.py
```

3. En otra terminal, con el entorno activado, ejecutar las pruebas:

```
python -m pytest
```

Requiere Google Chrome instalado.

## Resultados

- Reporte HTML: `reporte/reporte.html`
- Capturas automáticas de cada escenario: carpeta `capturas/`

