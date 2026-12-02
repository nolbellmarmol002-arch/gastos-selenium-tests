import base64
import os
import re
from datetime import datetime

import pytest
from pytest_html import extras
from selenium import webdriver

BASE_URL = "http://127.0.0.1:5000"
CARPETA_CAPTURAS = "capturas"


@pytest.fixture
def driver():
    opciones = webdriver.ChromeOptions()
    opciones.add_argument("--start-maximized")
    d = webdriver.Chrome(options=opciones)
    yield d
    d.quit()


@pytest.fixture
def base_url():
    return BASE_URL


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    reporte = outcome.get_result()
    if reporte.when != "call":
        return
    driver = item.funcargs.get("driver")
    if driver is None:
        return
    os.makedirs(CARPETA_CAPTURAS, exist_ok=True)
    nombre = re.sub(r"[^a-zA-Z0-9_-]", "_", item.name)
    marca = datetime.now().strftime("%H%M%S")
    ruta = os.path.join(CARPETA_CAPTURAS, f"{nombre}_{marca}.png")
    driver.save_screenshot(ruta)
    with open(ruta, "rb") as f:
        imagen = base64.b64encode(f.read()).decode("utf-8")
    lista = getattr(reporte, "extras", [])
    lista.append(extras.png(imagen, name=nombre))
    reporte.extras = lista


@pytest.fixture
def limpiar_gastos():
    import sqlite3

    conn = sqlite3.connect("gastos.db")
    conn.execute("DELETE FROM gastos")
    conn.commit()
    conn.close()


@pytest.fixture
def sesion(driver, base_url, limpiar_gastos):
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.support.ui import WebDriverWait

    driver.get(base_url)
    driver.find_element(By.ID, "usuario").send_keys("admin")
    driver.find_element(By.ID, "clave").send_keys("1234")
    driver.find_element(By.ID, "btn-login").click()
    WebDriverWait(driver, 10).until(EC.url_contains("/gastos"))
    return driver