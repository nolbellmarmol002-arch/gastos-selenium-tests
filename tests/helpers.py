from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select


def llenar_formulario(driver, descripcion, monto, categoria="Comida", fecha="2026-12-02"):
    campo = driver.find_element(By.ID, "descripcion")
    campo.clear()
    campo.send_keys(descripcion)
    campo = driver.find_element(By.ID, "monto")
    campo.clear()
    campo.send_keys(monto)
    Select(driver.find_element(By.ID, "categoria")).select_by_value(categoria)
    driver.execute_script(
        "arguments[0].value = arguments[1];",
        driver.find_element(By.ID, "fecha"),
        fecha,
    )


def agregar_gasto(driver, descripcion, monto, categoria="Comida", fecha="2026-12-02"):
    llenar_formulario(driver, descripcion, monto, categoria, fecha)
    driver.find_element(By.ID, "btn-agregar").click()


def descripciones_en_tabla(driver):
    elementos = driver.find_elements(By.CSS_SELECTOR, "#tabla-gastos .desc")
    return [e.text for e in elementos]