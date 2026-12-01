# Genera Nodes/UI/Pantalla7/Pantalla7.yaml: copia de MainWindow y de las páginas
# escalada de 1280x800 (10") a 800x480 (7"). Volver a ejecutar tras cambiar el
# diseño de 10" (con Studio cerrado); los Id de los tipos 7" se conservan.
#   python DOC/generar_7pulgadas.py
import os, re, uuid

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UI = os.path.join(RAIZ, "Nodes", "UI", "UI.yaml")
SCREENS = os.path.join(RAIZ, "Nodes", "UI", "Screens", "Screens.yaml")
SALIDA = os.path.join(RAIZ, "Nodes", "UI", "Pantalla7", "Pantalla7.yaml")

FX = 800 / 1280          # horizontal
FY = 480 / 800           # vertical
FFUENTE = 0.68           # texto: algo mayor que la geometría para que se lea
FUENTE_MIN = 9.0
SUFIJO = "7"
CARPETA = "Pantalla7"
PAGINAS = ["Principal", "Recetas", "Tendencias", "Historial", "Alarmas"]

EJE = {
    "Width": FX, "LeftMargin": FX, "RightMargin": FX,
    "Height": FY, "TopMargin": FY, "BottomMargin": FY,
    "CornerRadius": FY,
}


def leer(ruta):
    with open(ruta, encoding="utf-8", newline="") as f:
        return f.read().splitlines()


def bloques(lineas):
    """Nodos de primer nivel bajo Children (líneas '- Name:' en columna 0)."""
    res, act, nombre = {}, None, None
    for l in lineas:
        m = re.match(r"^- (Name|File): (.+?)\s*$", l)
        if m:
            if nombre:
                res[nombre] = act
            nombre, act = (m.group(2) if m.group(1) == "Name" else None), [l]
        elif act is not None:
            act.append(l)
    if nombre:
        res[nombre] = act
    return res


def ind(l):
    return len(l) - len(l.lstrip(" "))


def fmt(v):
    v = round(v)
    return f"{v:.1f}"


def escalar(lineas):
    out = list(lineas)
    for i, l in enumerate(out):
        m = re.match(r"^(\s*)- Name: (\w+)\s*$", l)
        if not m or m.group(2) not in EJE and m.group(2) != "FontSize":
            continue
        prop, n = m.group(2), len(m.group(1))
        j = i + 1
        while j < len(out) and ind(out[j]) > n:
            s = out[j].strip()
            if ind(out[j]) == n + 2:
                if s.startswith("DataType:") and s != "DataType: Size":
                    break
                v = re.match(r"^(\s*Value: )(-?[\d.]+)\s*$", out[j])
                if v and float(v.group(2)) > 0:
                    x = float(v.group(2))
                    if prop == "FontSize":
                        nv = max(FUENTE_MIN, round(x * FFUENTE))
                    else:
                        nv = x * EJE[prop]
                        if prop == "CornerRadius":
                            nv = max(1.0, nv)
                    out[j] = v.group(1) + fmt(nv)
            # Expresiones "{0} * k" que calculan el tamaño
            e = re.match(r'^(\s*Value: "\{0\} \* )([\d.]+)("\s*)$', out[j])
            if e and prop in EJE:
                k = float(e.group(2)) * EJE[prop]
                out[j] = e.group(1) + f"{k:.4g}" + e.group(3)
            j += 1
    return out


def tamano_ventana(bl):
    """Fija Width/Height propios de la ventana (hijos directos) en 800x480."""
    out, prop = list(bl), None
    for i, l in enumerate(out):
        m = re.match(r"^  - Name: (\w+)\s*$", l)
        if m:
            prop = m.group(1)
        elif ind(l) == 2:
            prop = None
        v = re.match(r"^(    Value: )[\d.]+\s*$", l)
        if v and prop in ("Width", "Height"):
            out[i] = v.group(1) + ("800.0" if prop == "Width" else "480.0")
    return out


def ids_previos():
    if not os.path.exists(SALIDA):
        return {}
    ids, nombre = {}, None
    for l in leer(SALIDA):
        m = re.match(r"^- Name: (\S+)", l)
        if m:
            nombre = m.group(1)
        m = re.match(r"^  Id: (g=\w+)", l)
        if m and nombre:
            ids[nombre] = m.group(1)
    return ids


def main():
    ui, sc = bloques(leer(UI)), bloques(leer(SCREENS))
    previos = ids_previos()
    nodos = [("MainWindow", ui["MainWindow"])] + [(p, sc[p]) for p in PAGINAS]
    res = [f"Name: {CARPETA}", "Type: ScreensCategoryFolder", "Children:"]
    for nombre, bl in nodos:
        nuevo = nombre + SUFIJO
        bl = escalar(bl)
        if nombre == "MainWindow":
            bl = tamano_ventana(bl)
        bl[0] = f"- Name: {nuevo}"
        bl = [re.sub(r"^  Id: g=\w+", "  Id: " + previos.get(nuevo, "g=" + uuid.uuid4().hex), l)
              if k == 1 else l for k, l in enumerate(bl)]
        texto = []
        for l in bl:
            for p in PAGINAS:
                l = l.replace(f'"/Objects/temp1/UI/Screens/{p}"',
                              f'"/Objects/temp1/UI/{CARPETA}/{p}{SUFIJO}"')
                # resaltado del menú: compara el BrowseName de la página
                l = re.sub(rf'^(\s*Value: )"{p}"(\s*)$', rf'\1"{p}{SUFIJO}"\2', l)
            if nombre == "MainWindow":
                l = l.replace('"10\\" · 1280 x 800 px"', '"7\\" · 800 x 480 px"')
            texto.append(l)
        res += texto
    os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
    with open(SALIDA, "w", encoding="utf-8", newline="") as f:
        f.write("\r\n".join(res) + "\r\n")
    print("Escrito", SALIDA, len(res), "líneas")


if __name__ == "__main__":
    main()
