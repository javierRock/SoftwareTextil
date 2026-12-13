"""Genera colecciones Postman v2.1, environment y especificación BDD."""

import json
import sys
import uuid
from pathlib import Path

from escenarios import MODULOS

SALIDA = Path(sys.argv[1])
(SALIDA / "postman").mkdir(parents=True, exist_ok=True)

TOKEN_VAR = {"admin": "token_admin", "cliente": "token_cliente", "inventario": "token_inventario"}
ROL_TXT = {None: "Anónimo", "admin": "Administrador", "cliente": "Cliente", "inventario": "Encargado de inventario"}

PRE_COLECCION = """\
// GIVEN (colección): sesiones activas para los tres roles del sistema.
// El JWT de acceso dura 30 min: se reutiliza 25 min y luego se vuelve a iniciar sesión.
const base = pm.variables.get('base_url');
const vigente = Date.now() - Number(pm.collectionVariables.get('tokens_ts') || 0) < 25 * 60 * 1000;
if (!vigente) {
    pm.collectionVariables.set('tokens_ts', Date.now());
    [['admin', 'token_admin', 'admin_id'],
     ['cliente', 'token_cliente', 'cliente_id'],
     ['inventario', 'token_inventario', 'inventario_id']].forEach(([username, token, id]) => {
        pm.sendRequest({
            url: base + '/api/auth/login/', method: 'POST',
            header: { 'Content-Type': 'application/json' },
            body: { mode: 'raw', raw: JSON.stringify({ username, password: pm.variables.get('demo_password') }) }
        }, (err, res) => {
            if (err || res.code !== 200) { console.error('Login fallido para ' + username); return; }
            pm.collectionVariables.set(token, res.json().token);
            pm.collectionVariables.set(id, res.json().usuario_id);
        });
    });
}"""

POST_COLECCION = """\
// AND (todas las requests): la API responde en menos de 2 segundos con JSON o archivo
pm.test("Y responde en menos de 2 s", function () {
    pm.expect(pm.response.responseTime).to.be.below(2000);
});"""


def lineas(js):
    return js.split("\n")


def request(esc):
    path = esc["path"]
    query = esc.get("query", {})
    raw = "{{base_url}}" + path + ("?" + "&".join(f"{k}={v}" for k, v in query.items()) if query else "")
    headers = []
    if esc.get("body") is not None:
        headers.append({"key": "Content-Type", "value": "application/json"})
    if esc["rol"]:
        headers.append({"key": "Authorization", "value": "Bearer {{" + TOKEN_VAR[esc["rol"]] + "}}"})
    req = {
        "method": esc["metodo"],
        "header": headers,
        "url": {
            "raw": raw,
            "host": ["{{base_url}}"],
            "path": [p for p in path.strip("/").split("/")] + [""],
            "query": [{"key": k, "value": v} for k, v in query.items()],
        },
        "description": (
            f"**Escenario:** {esc['nombre']}\n\n"
            f"- **Dado (Given):** {esc['dado']}\n"
            f"- **Cuando (When):** {esc['cuando']}\n"
            f"- **Entonces (Then):** {esc['entonces']}\n\n"
            f"Rol: {ROL_TXT[esc['rol']]}"
        ),
    }
    if not query:
        del req["url"]["query"]
    if esc.get("body") is not None:
        req["body"] = {"mode": "raw", "raw": json.dumps(esc["body"], ensure_ascii=False, indent=2),
                       "options": {"raw": {"language": "json"}}}

    pre = [
        f"// Escenario: {esc['nombre']}",
        f"// GIVEN {esc['dado']}",
    ]
    if esc.get("pre"):
        pre += lineas(esc["pre"])
    test = [
        f"// GIVEN {esc['dado']}",
        f"// WHEN {esc['cuando']}",
        f"// THEN {esc['entonces']}",
    ]
    for bloque in esc["tests"]:
        test += lineas(bloque)
    return {
        "name": esc["nombre"],
        "event": [
            {"listen": "prerequest", "script": {"type": "text/javascript", "exec": pre}},
            {"listen": "test", "script": {"type": "text/javascript", "exec": test}},
        ],
        "request": req,
        "response": [],
    }


VARS = ["token_admin", "token_cliente", "token_inventario", "admin_id", "cliente_id",
        "inventario_id", "tokens_ts"]

for modulo in MODULOS:
    coleccion = {
        "info": {
            "_postman_id": str(uuid.uuid5(uuid.NAMESPACE_URL, modulo["coleccion"])),
            "name": modulo["coleccion"],
            "description": (
                f"{modulo['descripcion']}\n\nResponsable: {modulo['responsable']}\n\n"
                "Estructura BDD: la colección es un **módulo**, cada carpeta es una **Feature** "
                "(controlador REST) y cada request es un **Escenario**. GIVEN en *Pre-request*, "
                "WHEN en la petición y THEN en *Post-response* (pm.test + pm.expect).\n\n"
                "Ejecutar en orden con el *Collection Runner* (los escenarios comparten variables)."
            ),
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        },
        "item": [
            {
                "name": f["nombre"],
                "description": f"Controlador: {f['controlador']}",
                "item": [request(e) for e in f["escenarios"]],
            }
            for f in modulo["features"]
        ],
        "event": [
            {"listen": "prerequest", "script": {"type": "text/javascript", "exec": lineas(PRE_COLECCION)}},
            {"listen": "test", "script": {"type": "text/javascript", "exec": lineas(POST_COLECCION)}},
        ],
        "variable": [{"key": v, "value": ""} for v in VARS],
    }
    destino = SALIDA / "postman" / f"{modulo['archivo']}.postman_collection.json"
    destino.write_text(json.dumps(coleccion, ensure_ascii=False, indent=2), encoding="utf-8")

entorno = {
    "id": str(uuid.uuid5(uuid.NAMESPACE_URL, "softwaretextil-local")),
    "name": "SoftwareTextil - Local",
    "values": [
        {"key": "base_url", "value": "http://127.0.0.1:8000", "type": "default", "enabled": True},
        {"key": "demo_password", "value": "Zuren2026!", "type": "secret", "enabled": True},
    ],
    "_postman_variable_scope": "environment",
}
(SALIDA / "postman" / "SoftwareTextil-Local.postman_environment.json").write_text(
    json.dumps(entorno, ensure_ascii=False, indent=2), encoding="utf-8")

# Especificación BDD (Markdown con tablas Feature/Escenario/Dado/Cuando/Entonces)
md = []
total = 0
for modulo in MODULOS:
    md.append(f"## {modulo['coleccion'].replace('SoftwareTextil - ', 'Módulo ')}")
    md.append(f"**Responsable:** {modulo['responsable']}  \n**Colección Postman:** {modulo['coleccion']}\n")
    for f in modulo["features"]:
        md.append(f"### {f['nombre']}")
        md.append(f"Controlador: `{f['controlador']}`\n")
        md.append("| Escenario | Dado (Given) | Cuando (When) | Entonces (Then) |")
        md.append("|---|---|---|---|")
        for e in f["escenarios"]:
            total += 1
            rol = ROL_TXT[e["rol"]]
            md.append(f"| {e['nombre']} | {e['dado']} *(rol: {rol})* | {e['cuando']} | {e['entonces']} |")
        md.append("")
(SALIDA / "especificaciones_bdd.md").write_text("\n".join(md), encoding="utf-8")
print("escenarios:", total)
