from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


def iniciar_sesion(driver, base_url, usuario, clave):
    driver.get(base_url)
    driver.find_element(By.ID, "usuario").send_keys(usuario)
    driver.find_element(By.ID, "clave").send_keys(clave)
    driver.find_element(By.ID, "btn-login").click()


def test_login_camino_feliz(driver, base_url):
    """SCRUM-5 · HU-01 · Camino feliz: credenciales correctas entran a Mis Gastos."""
    iniciar_sesion(driver, base_url, "admin", "1234")
    WebDriverWait(driver, 5).until(EC.url_contains("/gastos"))
    assert driver.find_element(By.ID, "btn-logout").is_displayed()


def test_login_negativo_clave_incorrecta(driver, base_url):
    """SCRUM-5 · HU-01 · Negativa: contraseña incorrecta muestra error y no deja entrar."""
    iniciar_sesion(driver, base_url, "admin", "clave-equivocada")
    mensaje = WebDriverWait(driver, 5).until(
        EC.visibility_of_element_located((By.ID, "mensaje-error"))
    )
    assert "Usuario o contraseña incorrectos" in mensaje.text
    assert "/gastos" not in driver.current_url


def test_login_limites_usuario_300_caracteres(driver, base_url):
    """SCRUM-5 · HU-01 · Límites: usuario de 300 caracteres es rechazado sin romper la app."""
    iniciar_sesion(driver, base_url, "a" * 300, "1234")
    mensaje = WebDriverWait(driver, 5).until(
        EC.visibility_of_element_located((By.ID, "mensaje-error"))
    )
    assert "Usuario o contraseña incorrectos" in mensaje.text
    assert "/gastos" not in driver.current_url