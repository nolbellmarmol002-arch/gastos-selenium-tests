from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from helpers import agregar_gasto, descripciones_en_tabla


def esperar_tabla(driver):
    WebDriverWait(driver, 5).until(
        EC.presence_of_element_located((By.ID, "tabla-gastos"))
    )


def filas_de_la_tabla(driver):
    return driver.find_elements(By.CSS_SELECTOR, "#tabla-gastos tbody tr")


def test_consultar_camino_feliz_fila_con_datos_completos(driver, sesion):
    """SCRUM-7 · HU-03 · Camino feliz: el gasto aparece con descripción, monto, categoría y fecha."""
    esperar_tabla(driver)
    agregar_gasto(driver, "Almuerzo", "250", "Comida", "2026-12-02")
    WebDriverWait(driver, 5).until(
        lambda d: "Almuerzo" in descripciones_en_tabla(d)
    )
    fila = filas_de_la_tabla(driver)[0].text
    assert "Almuerzo" in fila
    assert "250" in fila
    assert "Comida" in fila
    assert "2026-12-02" in fila


def test_consultar_camino_feliz_mas_reciente_primero(driver, sesion):
    """SCRUM-7 · HU-03 · Camino feliz: el gasto más reciente aparece en la primera fila."""
    esperar_tabla(driver)
    agregar_gasto(driver, "Primero", "100")
    WebDriverWait(driver, 5).until(
        lambda d: "Primero" in descripciones_en_tabla(d)
    )
    agregar_gasto(driver, "Segundo", "200")
    WebDriverWait(driver, 5).until(
        lambda d: "Segundo" in descripciones_en_tabla(d)
    )
    assert descripciones_en_tabla(driver)[0] == "Segundo"


def test_consultar_negativo_sin_gastos_tabla_vacia(driver, sesion):
    """SCRUM-7 · HU-03 · Negativa: sin gastos la tabla queda vacía y no hay errores."""
    esperar_tabla(driver)
    assert len(filas_de_la_tabla(driver)) == 0
    assert len(driver.find_elements(By.ID, "mensaje-error")) == 0


def test_consultar_negativo_sin_sesion_redirige_al_login(driver, sesion):
    """SCRUM-7 · HU-03 · Negativa: después de cerrar sesión, /gastos manda al login."""
    esperar_tabla(driver)
    driver.find_element(By.ID, "btn-logout").click()
    driver.get(driver.current_url.split("/logout")[0].rstrip("/") + "/gastos")
    assert driver.find_element(By.ID, "btn-login").is_displayed()
    assert len(driver.find_elements(By.ID, "tabla-gastos")) == 0


def test_consultar_limites_valores_maximos_se_muestran_completos(driver, sesion):
    """SCRUM-7 · HU-03 · Límites: descripción de 50 caracteres y monto 1000000 se ven completos."""
    esperar_tabla(driver)
    descripcion = "x" * 50
    agregar_gasto(driver, descripcion, "1000000")
    WebDriverWait(driver, 5).until(
        lambda d: descripcion in descripciones_en_tabla(d)
    )
    fila = filas_de_la_tabla(driver)[0].text
    assert descripcion in fila
    assert "1000000" in fila