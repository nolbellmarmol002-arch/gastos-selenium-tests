from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from helpers import agregar_gasto, descripciones_en_tabla


def esperar_error(driver):
    return WebDriverWait(driver, 5).until(
        EC.visibility_of_element_located((By.ID, "mensaje-error"))
    )


def test_crear_gasto_camino_feliz(driver, sesion):
    """SCRUM-6 · HU-02 · Camino feliz: un gasto válido aparece en la tabla."""
    agregar_gasto(driver, "Almuerzo", "250")
    WebDriverWait(driver, 5).until(
        lambda d: "Almuerzo" in descripciones_en_tabla(d)
    )
    assert "Almuerzo" in descripciones_en_tabla(driver)


def test_crear_gasto_negativo_monto_no_numerico(driver, sesion):
    """SCRUM-6 · HU-02 · Negativa: monto 'abc' muestra error y no guarda el gasto."""
    agregar_gasto(driver, "Gasto raro", "abc")
    assert "El monto debe ser un número" in esperar_error(driver).text
    assert "Gasto raro" not in descripciones_en_tabla(driver)


def test_crear_gasto_limites_valores_maximos_aceptados(driver, sesion):
    """SCRUM-6 · HU-02 · Límites: descripción de 50 caracteres y monto 1000000 son aceptados."""
    descripcion = "x" * 50
    agregar_gasto(driver, descripcion, "1000000")
    WebDriverWait(driver, 5).until(
        lambda d: descripcion in descripciones_en_tabla(d)
    )
    assert descripcion in descripciones_en_tabla(driver)


def test_crear_gasto_limites_descripcion_51_rechazada(driver, sesion):
    """SCRUM-6 · HU-02 · Límites: descripción de 51 caracteres es rechazada."""
    descripcion = "x" * 51
    agregar_gasto(driver, descripcion, "100")
    assert "no puede pasar de 50 caracteres" in esperar_error(driver).text
    assert descripcion not in descripciones_en_tabla(driver)