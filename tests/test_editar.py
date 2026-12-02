from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from helpers import agregar_gasto, descripciones_en_tabla, llenar_formulario


def crear_y_abrir_edicion(driver, descripcion="Almuerzo", monto="250"):
    agregar_gasto(driver, descripcion, monto)
    WebDriverWait(driver, 5).until(
        lambda d: descripcion in descripciones_en_tabla(d)
    )
    driver.find_element(By.CSS_SELECTOR, ".btn-editar").click()
    WebDriverWait(driver, 5).until(
        EC.presence_of_element_located((By.ID, "btn-guardar"))
    )


def guardar_edicion(driver, descripcion, monto):
    llenar_formulario(driver, descripcion, monto)
    driver.find_element(By.ID, "btn-guardar").click()


def esperar_error(driver):
    return WebDriverWait(driver, 5).until(
        EC.visibility_of_element_located((By.ID, "mensaje-error"))
    )


def esperar_tabla(driver):
    WebDriverWait(driver, 5).until(
        EC.presence_of_element_located((By.ID, "tabla-gastos"))
    )


def test_editar_camino_feliz_formulario_con_datos_actuales(driver, sesion):
    """SCRUM-8 · HU-04 · Camino feliz: el formulario de edición muestra los datos actuales."""
    crear_y_abrir_edicion(driver)
    assert driver.find_element(By.ID, "descripcion").get_attribute("value") == "Almuerzo"
    assert "250" in driver.find_element(By.ID, "monto").get_attribute("value")


def test_editar_camino_feliz_cambia_la_descripcion(driver, sesion):
    """SCRUM-8 · HU-04 · Camino feliz: cambiar la descripción a 'Cena' actualiza la tabla."""
    crear_y_abrir_edicion(driver)
    guardar_edicion(driver, "Cena", "250")
    esperar_tabla(driver)
    WebDriverWait(driver, 5).until(lambda d: "Cena" in descripciones_en_tabla(d))
    assert "Almuerzo" not in descripciones_en_tabla(driver)


def test_editar_negativo_descripcion_vacia(driver, sesion):
    """SCRUM-8 · HU-04 · Negativa: guardar con la descripción vacía muestra error."""
    crear_y_abrir_edicion(driver)
    guardar_edicion(driver, "", "250")
    assert "Todos los campos son obligatorios" in esperar_error(driver).text


def test_editar_negativo_gasto_inexistente(driver, sesion, base_url):
    """SCRUM-8 · HU-04 · Negativa: editar un gasto que no existe regresa a la lista sin error."""
    driver.get(base_url + "/gastos/editar/99999")
    esperar_tabla(driver)
    assert "/gastos/editar" not in driver.current_url
    assert len(driver.find_elements(By.ID, "mensaje-error")) == 0


def test_editar_limites_valores_minimos_y_maximos_aceptados(driver, sesion):
    """SCRUM-8 · HU-04 · Límites: descripción de 50 caracteres y monto 0.01 son aceptados."""
    descripcion = "y" * 50
    crear_y_abrir_edicion(driver)
    guardar_edicion(driver, descripcion, "0.01")
    esperar_tabla(driver)
    WebDriverWait(driver, 5).until(lambda d: descripcion in descripciones_en_tabla(d))
    assert descripcion in descripciones_en_tabla(driver)


def test_editar_limites_descripcion_51_rechazada(driver, sesion):
    """SCRUM-8 · HU-04 · Límites: descripción de 51 caracteres es rechazada al editar."""
    crear_y_abrir_edicion(driver)
    guardar_edicion(driver, "y" * 51, "250")
    assert "no puede pasar de 50 caracteres" in esperar_error(driver).text