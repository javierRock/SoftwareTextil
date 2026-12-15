import os
import shutil
from uuid import uuid4

import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as ec
from selenium.webdriver.support.ui import Select, WebDriverWait

pytestmark = pytest.mark.funcional


class Zuren:
    def __init__(self, browser, base_url):
        self.browser = browser
        self.base_url = base_url
        self.wait = WebDriverWait(browser, 15)

    def open(self, path):
        self.browser.get(f"{self.base_url}{path}")

    def visible(self, by, value):
        return self.wait.until(ec.visibility_of_element_located((by, value)))

    def text(self, tag, text):
        return self.visible(By.XPATH, f"//{tag}[normalize-space()='{text}']")


class LoginPage(Zuren):
    def ingresar(self, usuario, clave):
        self.open("/login")
        self.visible(By.NAME, "username").send_keys(usuario)
        self.visible(By.NAME, "password").send_keys(clave)
        self.visible(By.CSS_SELECTOR, "form button[type=submit]").click()
        self.text("h1", "Panel de control")


class MovimientosPage(Zuren):
    def elegir_variante(self, selector, sku):
        control = self.visible(By.CSS_SELECTOR, selector)
        opcion = self.wait.until(
            lambda _: control.find_element(
                By.XPATH, f'./option[starts-with(., "{sku}")]'
            )
        )
        Select(control).select_by_value(opcion.get_attribute("value"))

    def ingreso(self, sku, motivo):
        self.open("/movimientos")
        self.text("button", "Ingreso").click()
        self.elegir_variante('select[name="variante_id"]', sku)
        self.visible(By.NAME, "cantidad").send_keys("1")
        self.visible(By.NAME, "motivo").send_keys(motivo)
        self.text("button", "Guardar operación").click()
        self.text("output", "Inventario actualizado correctamente.")
        self.visible(By.CSS_SELECTOR, 'button[aria-label="Cerrar"]').click()

        self.elegir_variante("section.filter-bar select", sku)
        return self.text("td", motivo)


@pytest.fixture
def navegador():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1440,900")
    options.add_argument("--disable-dev-shm-usage")
    if chromium := shutil.which("chromium"):
        options.binary_location = os.path.realpath(chromium)
    with webdriver.Chrome(options=options) as browser:
        yield browser


@pytest.fixture
def base_url():
    return os.environ.get("BASE_URL", "http://127.0.0.1:8083").rstrip("/")


@pytest.fixture
def admin(navegador, base_url):
    login = LoginPage(navegador, base_url)
    login.ingresar("admin", os.environ.get("PASSWORD_DEMO", "Zuren2026!"))
    return login


def test_admin_ingresa_al_panel(admin):
    assert admin.text("h1", "Panel de control").is_displayed()


def test_catalogo_muestra_una_prenda_demo(admin):
    admin.open("/catalogo-admin")
    assert admin.text("strong", "Camisa Lino Norte").is_displayed()


def test_registra_un_ingreso_y_lo_muestra_en_el_historial(admin):
    pagina = MovimientosPage(admin.browser, admin.base_url)
    motivo = f"Ingreso funcional {uuid4()}"
    assert pagina.ingreso("ZR-01-M", motivo).is_displayed()


def test_muestra_una_alerta_de_stock_bajo(admin):
    admin.open("/stock-bajo")
    admin.text("h1", "Stock bajo")
    fila = admin.visible(By.XPATH, "//tr[.//small[normalize-space()='ZR-01-L']]")
    assert fila.find_element(By.CSS_SELECTOR, ".shortage").text == "+2"
