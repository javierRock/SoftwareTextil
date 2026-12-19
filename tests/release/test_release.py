"""Pruebas acotadas del contrato de empaquetado."""

import hashlib
import json
import sys
import zipfile
from pathlib import Path
from unittest.mock import Mock

import pytest

from scripts import verify_release
from scripts.package_release import (
    MANIFEST_NAME,
    ReleaseConfig,
    _safe_relative_path,
    load_config,
)
from scripts.verify_release import (
    REQUIRED_ARCHIVE_FILES,
    _validate_member,
    _validate_required_files,
    _verify_checksum,
)


def test_configuracion_release_usa_metadatos_del_proyecto() -> None:
    config = load_config()

    assert config.name == "software-textil"
    assert config.version == "1.0.0"
    assert config.archive.name == "software-textil-1.0.0.zip"


@pytest.mark.parametrize("path", ["../secret", "/secret", "apps/../../secret"])
def test_configuracion_release_rechaza_rutas_inseguras(path: str) -> None:
    with pytest.raises(ValueError, match="Ruta no permitida"):
        _safe_relative_path(path)


@pytest.mark.parametrize("member", [".env", ".git/config", "media/avatar.png"])
def test_verificacion_rechaza_archivos_excluidos(member: str) -> None:
    with pytest.raises(ValueError, match="excluida"):
        _validate_member(member)


def test_checksum_detecta_un_artefacto_modificado(tmp_path: Path) -> None:
    archive = tmp_path / "release.zip"
    checksum = tmp_path / "release.zip.sha256"
    archive.write_bytes(b"contenido original")
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    checksum.write_text(f"{digest}  {archive.name}\n", encoding="utf-8")

    _verify_checksum(archive, checksum)
    archive.write_bytes(b"contenido modificado")

    with pytest.raises(ValueError, match="no coincide"):
        _verify_checksum(archive, checksum)


@pytest.mark.parametrize(
    "asset",
    [
        "frontend/inventario/dist/assets/app.js",
        "frontend/inventario/dist/assets/app.css",
        "build/staticfiles/zuren/assets/app.js",
        "build/staticfiles/zuren/assets/app.css",
    ],
)
def test_verificacion_rechaza_recurso_frontend_faltante(asset: str) -> None:
    with pytest.raises(ValueError, match="Faltan entradas obligatorias"):
        _validate_required_files(REQUIRED_ARCHIVE_FILES - {asset})


@pytest.fixture
def release(tmp_path, monkeypatch):
    config = ReleaseConfig("software-textil", "1.0.0", tmp_path, ())
    files = REQUIRED_ARCHIVE_FILES - {MANIFEST_NAME}
    with zipfile.ZipFile(config.archive, "w") as archive:
        for name in files:
            archive.writestr(
                name, "/static/zuren/assets/app.js /static/zuren/assets/app.css"
            )
        archive.writestr(MANIFEST_NAME, json.dumps({"files": sorted(files)}))
    checksum = hashlib.sha256(config.archive.read_bytes()).hexdigest()
    (tmp_path / f"{config.archive.name}.sha256").write_text(
        f"{checksum}  {config.archive.name}\n", encoding="utf-8"
    )
    monkeypatch.setattr(verify_release, "load_config", lambda: config)
    return tmp_path / "staging"


def test_cli_extrae_el_zip_en_el_directorio_de_staging(release, monkeypatch):
    monkeypatch.setattr(verify_release.shutil, "which", lambda name: f"/usr/bin/{name}")
    run = Mock()
    monkeypatch.setattr(verify_release.subprocess, "run", run)
    monkeypatch.setattr(sys, "argv", ["verify_release", "--destination", str(release)])

    verify_release.main()

    assert (release / MANIFEST_NAME).is_file()
    assert (release / "build/staticfiles/zuren/assets/app.js").is_file()
    assert [call.kwargs["cwd"] for call in run.call_args_list] == [release, release]


def test_verificacion_no_sobrescribe_un_destino_con_archivos(release):
    release.mkdir()
    manifest = release / MANIFEST_NAME
    manifest.write_text("versión anterior", encoding="utf-8")

    with pytest.raises(ValueError, match="El destino debe estar vacío"):
        verify_release.verify_release(release)

    assert manifest.read_text(encoding="utf-8") == "versión anterior"
