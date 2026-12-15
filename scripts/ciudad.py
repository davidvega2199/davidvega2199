"""Dibuja las contribuciones públicas de GitHub como una ciudad isométrica.

Uso: python scripts/ciudad.py [usuario] [archivo_html_local]
Solo usa la biblioteca estándar. Escribe assets/ciudad-dark.svg y assets/ciudad-light.svg.
"""
import datetime as dt
import pathlib
import re
import sys
import urllib.request

USER = sys.argv[1] if len(sys.argv) > 1 else "davidvega2199"
OUT = pathlib.Path(__file__).resolve().parent.parent / "assets"
FONT = "-apple-system,'Segoe UI',Roboto,'Helvetica Neue',Arial,sans-serif"
MESES = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()
THEMES = {
    "dark": dict(ink="#F0F6FC", mut="#A9B4C0", flat="#1B2531", blue=("#7FB4DA", "#4C82AA", "#335E80"), hot=("#FFD064", "#E0A021", "#A87206")),
    "light": dict(ink="#1F2328", mut="#59636E", flat="#E4EBF1", blue=("#86B6D8", "#4A82AD", "#2F5F84"), hot=("#FFC94D", "#DB9500", "#A66C00")),
}


def leer():
    if len(sys.argv) > 2:
        html = pathlib.Path(sys.argv[2]).read_text(encoding="utf8")
    else:
        req = urllib.request.Request(f"https://github.com/users/{USER}/contributions", headers={"User-Agent": "profile-readme"})
        html = urllib.request.urlopen(req, timeout=30).read().decode("utf8")
    cuenta = {}
    for cid, txt in re.findall(r'<tool-tip[^>]*\bfor="(contribution-day-component-\d+-\d+)"[^>]*>([^<]*)', html):
        m = re.match(r"\s*([\d,]+) contribution", txt)
        cuenta[cid] = int(m[1].replace(",", "")) if m else 0
    dias = []
    for tag in re.findall(r"<td[^>]*data-date[^>]*>", html):
        fecha = re.search(r'data-date="([^"]+)"', tag)[1]
        cid = re.search(r'id="(contribution-day-component-(\d+)-(\d+))"', tag)
        dias.append((int(cid[3]), int(cid[2]), fecha, cuenta.get(cid[1], 0)))
    if len(dias) < 300:
        raise SystemExit("GitHub cambió el formato del calendario; no se actualiza la imagen.")
    return sorted(dias)


def dibujar(dias, t):
    tope = max(n for *_, n in dias) or 1
    total = sum(n for *_, n in dias)
    activos = sum(n > 0 for *_, n in dias)
    mejor = max(dias, key=lambda d: d[3])
    WX, WY, DX, DY, X0, Y0, H, K = 14.6, 2.5, -8.2, 6.6, 60, 206, 140, .84
    p = lambda w, d, h=0: f"{X0 + w*WX + d*DX:.1f} {Y0 + w*WY + d*DY - h:.1f}"
    out = []
    for w, d, fecha, n in dias:
        a, b, c, e = (w, d), (w + K, d), (w + K, d + K), (w, d + K)
        if not n:
            out.append(f'<path fill="{t["flat"]}" d="M{p(*a)}L{p(*b)}L{p(*c)}L{p(*e)}z"/>')
            continue
        h = 7 + (H - 7) * (n / tope) ** .7
        top, izq, der = t["hot"] if n >= tope * .55 else t["blue"]
        out.append(
            f'<g class="b" style="animation-delay:{w*28 + d*12}ms">'
            f'<path fill="{izq}" d="M{p(*e,h)}L{p(*c,h)}L{p(*c)}L{p(*e)}z"/>'
            f'<path fill="{der}" d="M{p(*c,h)}L{p(*b,h)}L{p(*b)}L{p(*c)}z"/>'
            f'<path fill="{top}" d="M{p(*a,h)}L{p(*b,h)}L{p(*c,h)}L{p(*e,h)}z"/></g>')
    f = dt.date.fromisoformat(mejor[2])
    dato = lambda x, v, l: (f'<text x="{x}" y="46" font-size="46" font-weight="700" letter-spacing="-1" fill="{t["ink"]}">{v}</text>'
                            f'<text x="{x+1}" y="76" font-size="21" fill="{t["mut"]}">{l}</text>')
    desc = f"{total} contribuciones públicas en el último año, {activos} días activos. Mejor día: {f.day} de {MESES[f.month-1]}, con {mejor[3]}."
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 404" role="img" aria-labelledby="t d" font-family="{FONT}">'
            f'<title id="t">Un año de trabajo en GitHub</title><desc id="d">{desc}</desc>'
            '<style>.b{transform-box:fill-box;transform-origin:50% 100%;animation:c 12s cubic-bezier(.3,1,.4,1) infinite both}'
            '@keyframes c{0%{transform:scaleY(.04)}9%,90%{transform:none}97%,100%{transform:scaleY(.04)}}@media(prefers-reduced-motion:reduce){.b{animation:none}}</style>'
            + dato(0, total, "contribuciones en un año") + dato(330, activos, "días activos")
            + dato(560, mejor[3], f"el mejor día, {f.day} de {MESES[f.month-1]}")
            + "\n".join(out) + "</svg>\n"), desc


if __name__ == "__main__":
    datos = leer()
    for nombre, tema in THEMES.items():
        svg, desc = dibujar(datos, tema)
        (OUT / f"ciudad-{nombre}.svg").write_text(svg, encoding="utf8", newline="\n")
    print(desc)
