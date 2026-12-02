import sqlite3

from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from helpers import agregar_gasto, descripciones_en_tabla

POST_ELIMINAR = (
    "const cb = arguments[arguments.length - 1];"
    "fetch('/gastos/eliminar/' + arguments[0], {method: 'POST'})"
    ".then(r => cb(r.url));"
)


def esperar(driver, condicion):
    WebDriverWait(
        driver, 5, ignored_exceptions=(StaleElementReferenceException,)
    ).until(condicion)


def contar_gastos_en_bd():
    conn = sqlite3.connect("gastos.db")
    total = conn.execute("SELECT COUNT(*) FROM gastos").fetchone()[0]
    conn.close()
    return total


def id_del_primer_gasto():
    conn = sqlite3.connect("gastos.db")
    fila = conn.execute("SELECT id FROM gastos ORDER BY id LIMIT 1").fetchone()
    conn.close()
    return fila[0]


def agregar_y_esperar(driver, descripcion, monto="100"):
    agregar_gasto(driver, descripcion, monto)
    esperar(driver, lambda d: descripcion in descripciones_en_tabla(d))


def eliminar_primero(driver):
    cantidad = len(descripciones_en_tabla(driver))
    driver.find_element(By.CSS_SELECTOR, ".btn-eliminar").click()
    esperar(driver, lambda d: len(descripciones_en_tabla(d)) == cantidad - 1)


def test_eliminar_camino_feliz_el_gasto_desaparece(driver, sesion):
    """SCRUM-9 · HU-05 · Camino feliz: al eliminar, el gasto desaparece de la tabla."""
    agregar_y_esperar(driver, "Almuerzo")
    eliminar_primero(driver)
    assert "Almuerzo" not in descripciones_en_tabla(driver)


def test_eliminar_camino_feliz_los_demas_gastos_siguen(driver, sesion):
    """SCRUM-9 · HU-05 · Camino feliz: eliminar un gasto no afecta a los demás."""
    agregar_y_esperar(driver, "Primero")
    agregar_y_esperar(driver, "Segundo")
    eliminar_primero(driver)
    lista = descripciones_en_tabla(driver)
    assert "Segundo" not in lista
    assert "Primero" in lista


def test_eliminar_camino_feliz_todos_los_gastos_tabla_vacia(driver, sesion):
    """SCRUM-9 · HU-05 · Camino feliz: si elimino todos, la tabla queda vacía sin errores."""
    agregar_y_esperar(driver, "Uno")
    agregar_y_esperar(driver, "Dos")
    eliminar_primero(driver)
    eliminar_primero(driver)
    assert descripciones_en_tabla(driver) == []
    assert len(driver.find_elements(By.ID, "mensaje-error")) == 0


def test_eliminar_negativo_sin_sesion_no_elimina(driver, sesion):
    """SCRUM-9 · HU-05 · Negativa: sin sesión iniciada, el gasto no se elimina."""
    agregar_y_esperar(driver, "Protegido")
    id_gasto = id_del_primer_gasto()
    driver.find_element(By.ID, "btn-logout").click()
    WebDriverWait(driver, 5).until(
        EC.presence_of_element_located((By.ID, "btn-login"))
    )
    driver.execute_async_script(POST_ELIMINAR, id_gasto)
    assert contar_gastos_en_bd() == 1


def test_eliminar_negativo_gasto_inexistente(driver, sesion):
    """SCRUM-9 · HU-05 · Negativa: eliminar un gasto que no existe regresa a la lista sin error."""
    agregar_y_esperar(driver, "Intacto")
    url_final = driver.execute_async_script(POST_ELIMINAR, 99999)
    assert url_final.endswith("/gastos")
    assert contar_gastos_en_bd() == 1


def test_eliminar_limites_gasto_con_valores_maximos(driver, sesion):
    """SCRUM-9 · HU-05 · Límites: un gasto de 50 caracteres y monto 1000000 se elimina bien."""
    descripcion = "z" * 50
    agregar_y_esperar(driver, descripcion, "1000000")
    eliminar_primero(driver)
    assert descripcion not in descripciones_en_tabla(driver)