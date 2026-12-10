"""Comprueba el entorno de trabajo de ESP-Riego en esta máquina. Solo biblioteca estándar; no modifica nada.

    python herramientas/entorno.py          # una línea por punto: OK, AVISO o FALTA
    python herramientas/entorno.py --red    # además, `git fetch` para comparar la rama con el remoto

Sale con 1 si algo FALTA (sin ello no se puede trabajar) y con 0 si solo hay avisos. Lo que hay que instalar y
cómo, en el README («Continuar en otra máquina»).
"""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
KICAD = Path(os.environ.get("KICAD_DIR", r"C:\Program Files\KiCad\10.0"))
KICAD_CLI = Path(os.environ.get("KICAD_CLI", KICAD / "bin" / "kicad-cli.exe"))
KICAD_PY = Path(os.environ.get("KICAD_PYTHON", KICAD / "bin" / "python.exe"))
USUARIO_GUARDA = "josan"      # usuario de la ruta del TFG en guardia.py, _comun.py, verificar.py e integridad_tfg.py
# Módulos de Python que el servidor MCP de KiCad importa (su requirements.txt), con el nombre de importación
MODULOS_MCP = {"kipy": "kicad-python", "sexpdata": "sexpdata", "skip": "kicad-skip", "PIL": "Pillow",
               "fitz": "pymupdf", "colorlog": "colorlog", "pydantic": "pydantic", "requests": "requests",
               "dotenv": "python-dotenv"}

resultados = []


def punto(estado, que, detalle=""):
    resultados.append(estado)
    print(f"{estado:<6}{que}" + (f" · {detalle}" if detalle else ""))


def correr(orden, cwd=RAIZ, tiempo=60):
    try:
        r = subprocess.run(orden, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                           timeout=tiempo)
        return r.returncode, (r.stdout + r.stderr).strip()
    except (OSError, subprocess.TimeoutExpired) as e:
        return None, str(e)


def version(texto):
    m = re.search(r"(\d+)\.(\d+)(?:\.(\d+))?", texto or "")
    return tuple(int(x or 0) for x in m.groups()) if m else None


def python():
    v = sys.version_info
    estado = "OK" if v >= (3, 11) else "FALTA"
    punto(estado, "Python", f"{v.major}.{v.minor}.{v.micro} (≥ 3.11)")
    en_path = shutil.which("python")
    punto("OK" if en_path else "FALTA", "`python` en el PATH", en_path or "lo llaman los hooks de .claude/")


def git(red):
    codigo, salida = correr(["git", "--version"])
    if codigo != 0:
        punto("FALTA", "git", salida)
        return
    punto("OK", "git", salida.replace("git version ", ""))
    _, ganchos = correr(["git", "config", "--get", "core.hooksPath"])
    punto("OK" if ganchos == ".githooks" else "FALTA", "core.hooksPath",
          ganchos or "git config core.hooksPath .githooks")
    _, crlf = correr(["git", "config", "--get", "core.autocrlf"])
    punto("OK" if crlf == "true" else "AVISO", "core.autocrlf", (crlf or "sin valor")
          + ("" if crlf == "true" else " · se trabaja con true (CRLF en el árbol de trabajo)"))
    _, rama = correr(["git", "branch", "--show-current"])
    _, cambios = correr(["git", "status", "--porcelain"])
    sucios = [l for l in cambios.splitlines() if l.strip()]
    punto("OK" if not sucios else "AVISO", "rama", f"{rama} · {len(sucios)} archivos sin guardar en git")
    if red:
        codigo, salida = correr(["git", "fetch", "--all", "--quiet"], tiempo=120)
        if codigo != 0:
            punto("AVISO", "git fetch", salida.splitlines()[-1] if salida else "sin red")
    codigo, cuenta = correr(["git", "rev-list", "--left-right", "--count", "@{u}...HEAD"])
    if codigo != 0:
        punto("AVISO", "remoto", f"la rama {rama} no sigue a ninguna del remoto (git push -u origin {rama})")
    else:
        atras, delante = (int(x) for x in cuenta.split())
        estado = "OK" if not atras and not delante else "AVISO"
        punto(estado, "remoto", f"{delante} commits por subir, {atras} por traer" + ("" if red else " (sin --red)"))
    _, stash = correr(["git", "stash", "list"])
    if stash:
        punto("AVISO", "stash", f"{len(stash.splitlines())} en esta máquina; no viajan con el repositorio")


def kicad():
    if not KICAD_CLI.exists():
        punto("FALTA", "kicad-cli", f"no está en {KICAD_CLI} (KICAD_DIR o KICAD_CLI)")
    else:
        _, salida = correr([str(KICAD_CLI), "version"])
        v = version(salida)
        punto("OK" if v and v[0] == 10 else "FALTA", "KiCad", f"{salida} (10.x)")
    if not KICAD_PY.exists():
        punto("FALTA", "Python de KiCad", f"no está en {KICAD_PY} (KICAD_PYTHON)")
        return
    codigo, salida = correr([str(KICAD_PY), "-c", "import pcbnew, sys; print(pcbnew.Version(), sys.version.split()[0])"])
    punto("OK" if codigo == 0 else "FALTA", "pcbnew", salida.splitlines()[-1] if salida else "")
    faltan = []
    for modulo, paquete in MODULOS_MCP.items():
        codigo, _ = correr([str(KICAD_PY), "-c", f"import {modulo}"])
        if codigo != 0:
            faltan.append(paquete)
    punto("OK" if not faltan else "FALTA", "dependencias del MCP en el Python de KiCad",
          "todas" if not faltan else f"faltan {', '.join(faltan)} (pip install -r requirements.txt del servidor)")


def mcp():
    config = Path.home() / ".claude.json"
    try:
        servidores = json.loads(config.read_text(encoding="utf-8")).get("mcpServers", {})
    except (OSError, ValueError):
        servidores = {}
    for ruta in (RAIZ / ".mcp.json",):
        if ruta.exists():
            try:
                servidores.update(json.loads(ruta.read_text(encoding="utf-8")).get("mcpServers", {}))
            except ValueError:
                pass
    kicad_mcp = servidores.get("kicad")
    if not kicad_mcp:
        punto("FALTA", "servidor MCP «kicad»", f"no registrado en {config} (README, paso 3)")
        return
    args = kicad_mcp.get("args") or []
    indice = next((Path(a) for a in args if a.endswith(".js")), None)
    if not indice or not indice.exists():
        punto("FALTA", "servidor MCP «kicad»", f"no existe {indice} (npm install y npm run build)")
    else:
        paquete = indice.parent.parent / "package.json"
        v = json.loads(paquete.read_text(encoding="utf-8")).get("version", "?") if paquete.exists() else "?"
        punto("OK", "servidor MCP «kicad»", f"{indice} · v{v} (2.8.3 en la última sesión)")
    entorno = kicad_mcp.get("env") or {}
    kp = entorno.get("KICAD_PYTHON")
    punto("OK" if kp and Path(kp).exists() else "AVISO", "KICAD_PYTHON del MCP", kp or "sin valor")
    codigo, salida = correr([kicad_mcp.get("command", "node"), "--version"])
    v = version(salida)
    punto("OK" if v and v[0] >= 20 else "FALTA", "Node", salida if codigo == 0 else "no está en el PATH")


def claude():
    clave = re.sub(r"[^A-Za-z0-9]", "-", str(RAIZ))
    memoria = Path.home() / ".claude" / "projects" / clave / "memory"
    n = len(list(memoria.glob("*.md"))) if memoria.is_dir() else 0
    punto("OK" if n else "AVISO", "memoria del usuario (coordinador)",
          f"{n} archivos en {memoria}" if n else f"vacía: se copia a mano a {memoria}")
    for agente in ("ing-diseno", "ing-validacion", "jr-conformidad"):
        if not (RAIZ / ".claude" / "agents" / f"{agente}.md").exists():
            punto("FALTA", f"agente {agente}", "falta .claude/agents/")
    lck = list((RAIZ / "hardware").rglob("*.lck"))
    punto("OK" if not lck else "AVISO", "archivos .lck", "ninguno" if not lck else ", ".join(str(p) for p in lck[:3]))


def guarda():
    usuario = Path.home().name
    tfg = Path.home() / "proyectos" / "TFG"
    if usuario.lower() != USUARIO_GUARDA:
        punto("AVISO", "ruta del TFG en la guarda", f"lleva el usuario «{USUARIO_GUARDA}» y aquí es «{usuario}»: "
              "cambiarla en .claude/hooks/guardia.py, herramientas/kicad/_comun.py, verificar.py e integridad_tfg.py")
    else:
        punto("OK", "ruta del TFG en la guarda", str(tfg))
    punto("OK" if tfg.is_dir() else "AVISO", "carpeta del TFG",
          "presente (solo lectura)" if tfg.is_dir() else "no está; solo la usa integridad_tfg.py")


def opcionales():
    java = shutil.which("java")
    if java:
        _, salida = correr([java, "-version"])
        v = version(salida)
        punto("OK" if v and v[0] >= 21 else "AVISO", "Java (Freerouting)", salida.splitlines()[0] if salida else "")
    else:
        punto("AVISO", "Java (Freerouting)", "no está; solo para `rutado.py factible --jar` (Java ≥ 21)")
    bspice = Path(os.environ.get("LOCALAPPDATA", "")) / "BetterSPICE"
    hay = bspice.is_dir() and any(bspice.rglob("bspice.exe"))
    punto("OK" if hay else "AVISO", "BetterSPICE (impedancia)", str(bspice) if hay else "no está; opcional")


def main():
    for flujo in (sys.stdout, sys.stderr):
        flujo.reconfigure(encoding="utf-8", errors="replace")
    if any(a in ("-h", "--help") for a in sys.argv[1:]):
        print(__doc__)
        return 0
    print(f"Entorno de ESP-Riego en {RAIZ}")
    python()
    git("--red" in sys.argv[1:])
    kicad()
    mcp()
    claude()
    guarda()
    opcionales()
    faltan, avisos = resultados.count("FALTA"), resultados.count("AVISO")
    print(f"Resumen: {len(resultados)} puntos · {faltan} FALTA · {avisos} AVISO"
          + (" · siguiente: gestion.py comprobar y verificar.py hardware/v2" if not faltan else ""))
    return 1 if faltan else 0


if __name__ == "__main__":
    sys.exit(main())
