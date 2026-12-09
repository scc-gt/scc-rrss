"""Plantilla «Actualización SAT» de SCC.

Uso:
    python3 plantilla/alerta_sat.py datos.json SALIDA_SIN_EXTENSION

datos.json:
{
  "titulo": "Nueva fecha para el Informe del Empleador",   # usar <span>palabra</span> para resaltar
  "puntos": ["Qué cambió", "A quién afecta", "Desde cuándo"],  # 2 a 4 puntos cortos
  "fuente": "Acuerdo de Directorio 16-2026, Diario de Centro América, 9 dic 2026"
}

Genera SALIDA_4x5.jpg (1080x1350: Facebook, Instagram, LinkedIn)
y SALIDA_4x3.jpg (1200x900: Perfil de Google).
"""
import base64, json, os, subprocess, sys, tempfile, shutil

AQUI = os.path.dirname(os.path.abspath(__file__))
AS = os.path.join(AQUI, 'assets')


def b64(nombre, mime):
    return f'data:{mime};base64,' + base64.b64encode(open(os.path.join(AS, nombre), 'rb').read()).decode()


FUENTES = ''.join(
    f"@font-face{{font-family:PJS;font-weight:{w};src:url({b64(f'pjs-{w}.woff2', 'font/woff2')})}}"
    for w in (400, 600, 700, 800))
LOGO = b64('logo_dark.svg', 'image/svg+xml')

CSS = FUENTES + """
*{margin:0;box-sizing:border-box}
body{font-family:PJS;background:#4a1d4f;color:#fff;position:relative;overflow:hidden}
.ring{position:absolute;border-radius:50%;border:2px solid rgba(15,158,154,.35)}
.ring.g{border-color:rgba(182,144,5,.35)}
.tag{display:inline-block;background:#0f9e9a;color:#fff;font-weight:700;border-radius:40px}
h1{font-weight:800;letter-spacing:-1.5px;line-height:1.08}
h1 span{color:#d5b766}
.gold{height:6px;width:140px;background:#b69005}
.card{position:relative;z-index:1;background:#f9f5f9;color:#252225;border-radius:28px}
.card li{list-style:none;position:relative;font-weight:600;line-height:1.3}
.card li:before{content:'';position:absolute;left:0;border-radius:50%;background:#0f9e9a}
.fuente{color:#d4aad8;font-weight:600}
.pie{position:absolute;display:flex;justify-content:space-between;align-items:center}
.pie b{font-weight:700;color:#fff}
"""


def html(d, w, h):
    s = w / 1080
    grande = h / w > 1.1
    t1 = 88 if grande else 60
    li = 38 if grande else 28
    puntos = ''.join(f'<li>{p}</li>' for p in d['puntos'])
    ring = (f'<div class=ring style="width:{w*1.1}px;height:{w*1.1}px;right:-{w*.55}px;top:-{w*.35}px"></div>'
            f'<div class="ring g" style="width:{w*.68}px;height:{w*.68}px;right:-{w*.2}px;top:-{w*.12}px"></div>')
    pad = 80 * s
    return f"""<!DOCTYPE html><html><head><meta charset=utf-8><style>{CSS}
body{{width:{w}px;height:{h}px;padding:{pad}px}}
.tag{{font-size:{26*s}px;padding:{12*s}px {28*s}px}}
h1{{font-size:{t1*s}px;margin:{34*s}px 0 {26*s}px}}
.card{{margin-top:{38*s}px;padding:{40*s}px {44*s}px}}
.card li{{font-size:{li*s}px;padding-left:{40*s}px;margin:{(18 if grande else 12)*s}px 0}}
.card li:before{{width:{16*s}px;height:{16*s}px;top:{li*s*0.4}px}}
.fuente{{font-size:{22*s}px;margin-top:{28*s}px}}
.cuerpo{{position:relative;margin-top:{(70 if grande else 0)*s}px}}
.pie{{left:{pad}px;right:{pad}px;bottom:{pad*0.8}px;font-size:{24*s}px}}
.pie img{{height:{70*s}px}}
</style></head><body>{ring}
<div class=cuerpo><span class=tag>Actualización SAT</span>
<h1>{d['titulo']}</h1><div class=gold></div>
<ul class=card>{puntos}</ul>
<p class=fuente>Fuente: {d['fuente']}</p></div>
<div class=pie><img src="{LOGO}"><b>scc.gt</b></div>
</body></html>"""


def chrome():
    for c in ('google-chrome', 'chromium', 'chromium-browser'):
        if shutil.which(c):
            return c
    sys.exit('No hay Chrome/Chromium: instale uno o use Playwright')


def render(d, salida):
    tmp = tempfile.mkdtemp()
    for sufijo, w, h in (('4x5', 1080, 1350), ('4x3', 1200, 900)):
        p = os.path.join(tmp, f'{sufijo}.html')
        open(p, 'w').write(html(d, w, h))
        png = os.path.join(tmp, f'{sufijo}.png')
        subprocess.run([chrome(), '--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars',
                        f'--window-size={w},{h}', f'--screenshot={png}', p], capture_output=True, check=True)
        subprocess.run(['convert', png, '-quality', '92', f'{salida}_{sufijo}.jpg'], check=True)
        print(f'{salida}_{sufijo}.jpg')


if __name__ == '__main__':
    render(json.load(open(sys.argv[1])), sys.argv[2])
