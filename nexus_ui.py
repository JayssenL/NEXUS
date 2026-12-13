"""
nexus_ui.py  -  Componentes visuales de NEXUS
=============================================

Todo lo gráfico vive aquí: paleta, fondo animado, paneles con resplandor,
botones con hover, núcleo holográfico, ventanas modales, avatares, etc.
La lógica de la aplicación se queda en main_nexus_pro.py.

IMPORTANTE: este módulo importa kivy.core.window, así que el archivo
principal debe configurar Config ANTES de importarlo.
"""

import math
import os
import random

from kivy.animation import Animation
from kivy.clock import Clock
from kivy.core.text import LabelBase
from kivy.core.window import Window
from kivy.graphics import Color, Ellipse, Line, Quad, Rectangle, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.properties import NumericProperty
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.uix.modalview import ModalView
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget


# ============================================================
# PALETA
# ============================================================

FONDO = (0.012, 0.022, 0.052, 1)
PANEL = (0.025, 0.052, 0.105, 1)
PANEL_2 = (0.035, 0.075, 0.145, 1)
PANEL_3 = (0.045, 0.095, 0.175, 1)
CIAN = (0.10, 0.82, 1.0, 1)
AZUL = (0.12, 0.42, 1.0, 1)
MORADO = (0.62, 0.30, 1.0, 1)
VERDE = (0.10, 0.82, 0.68, 1)
ROSA = (1.0, 0.25, 0.62, 1)
AMBAR = (1.0, 0.72, 0.20, 1)
BLANCO = (0.91, 0.95, 1.0, 1)
GRIS = (0.48, 0.59, 0.73, 1)
BORDE = (0.12, 0.25, 0.42, 1)

PALETA_AVATAR = (CIAN, AZUL, MORADO, VERDE, ROSA)


def mezcla(color, factor=1.0, alfa=1.0):
    """Devuelve el color multiplicado por un factor, con otra transparencia."""
    return (color[0] * factor, color[1] * factor, color[2] * factor, alfa)


def color_de(identificador):
    """Un color estable para cada personaje, según su ID."""
    suma = sum(ord(c) for c in str(identificador))
    return PALETA_AVATAR[suma % len(PALETA_AVATAR)]


# ============================================================
# FUENTES
# Si estás en Windows usa Bahnschrift (tipografía técnica) y Consolas.
# Si no existen, Kivy usa Roboto sin problema.
# Pon USAR_FUENTES_WINDOWS = False para desactivarlo.
# ============================================================

USAR_FUENTES_WINDOWS = True
FUENTE = "Roboto"
FUENTE_MONO = "Roboto"


def _registrar_fuentes():
    global FUENTE, FUENTE_MONO
    if not USAR_FUENTES_WINDOWS:
        return
    try:
        carpeta = os.path.join(os.environ.get("WINDIR", "C:/Windows"), "Fonts")

        def buscar(*nombres):
            for nombre in nombres:
                ruta = os.path.join(carpeta, nombre)
                if os.path.exists(ruta):
                    return ruta
            return None

        principal = buscar("bahnschrift.ttf")
        if principal:
            LabelBase.register(
                name="NexusUI", fn_regular=principal, fn_bold=principal
            )
            FUENTE = "NexusUI"

        mono = buscar("consola.ttf")
        if mono:
            negrita = buscar("consolab.ttf") or mono
            LabelBase.register(
                name="NexusMono", fn_regular=mono, fn_bold=negrita
            )
            FUENTE_MONO = "NexusMono"
    except Exception:
        FUENTE = "Roboto"
        FUENTE_MONO = "Roboto"


_registrar_fuentes()


def etiqueta(texto="", tamano=14, color=BLANCO, negrita=False,
             mono=False, **kwargs):
    """Label con la tipografía de NEXUS. Si recibe halign/valign ajusta
    text_size al tamaño del widget para que el texto no se desborde."""
    kwargs.setdefault("font_name", FUENTE_MONO if mono else FUENTE)
    if kwargs.get("halign") and "valign" not in kwargs:
        kwargs["valign"] = "middle"
    widget = Label(
        text=texto, font_size=sp(tamano), color=color,
        bold=negrita, **kwargs
    )
    if kwargs.get("halign") or kwargs.get("valign"):
        widget.bind(size=lambda obj, value: setattr(obj, "text_size", value))
    return widget


class Parrafo(Label):
    """Texto que se ajusta al ancho y crece en altura (para historias largas)."""

    def __init__(self, texto="", tamano=11, color=BLANCO, **kwargs):
        kwargs.setdefault("font_name", FUENTE)
        super().__init__(
            text=texto, font_size=sp(tamano), color=color,
            halign="left", valign="top", size_hint_y=None, **kwargs
        )
        self.bind(width=self._ajustar_ancho, texture_size=self._ajustar_alto)

    def _ajustar_ancho(self, *args):
        self.text_size = (self.width, None)

    def _ajustar_alto(self, *args):
        self.height = self.texture_size[1] + dp(2)


# ============================================================
# UTILIDADES BASE
# ============================================================

class Animado(Widget):
    """Widget con un bucle de animación propio (30 FPS)."""
    fps = 30

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._t = random.random() * 10
        self._evento = Clock.schedule_interval(self._paso, 1.0 / self.fps)

    def _paso(self, dt):
        self._t += dt
        self.animar(self._t, dt)

    def animar(self, t, dt):
        pass

    def detener(self):
        self._evento.cancel()


class HoverBehavior(object):
    """Detecta si el cursor está encima del widget (solo escritorio)."""

    def __init__(self, **kwargs):
        self.hovering = False
        super().__init__(**kwargs)
        Window.bind(mouse_pos=self._mouse_pos)

    def _mouse_pos(self, ventana, pos):
        if not self.get_root_window():
            return
        dentro = self.collide_point(*self.to_widget(*pos))
        if dentro != self.hovering:
            self.hovering = dentro
            self.al_hover(dentro)

    def al_hover(self, dentro):
        pass


class _Resplandor:
    """Falso degradado radial: círculos concéntricos muy transparentes.
    Debe crearse dentro de un bloque 'with canvas:'."""

    def __init__(self, rgb, alfa=0.05, capas=8):
        self.capas = []
        for _ in range(capas):
            Color(rgb[0], rgb[1], rgb[2], alfa)
            self.capas.append(Ellipse(pos=(0, 0), size=(0, 0)))

    def colocar(self, cx, cy, radio):
        n = len(self.capas)
        for i, elipse in enumerate(self.capas):
            r = radio * (1 - i / n)
            elipse.pos = (cx - r, cy - r)
            elipse.size = (2 * r, 2 * r)


class RectColor(Widget):
    """Rectángulo de color sólido (barras de acento, separadores)."""

    def __init__(self, color=BORDE, **kwargs):
        super().__init__(**kwargs)
        with self.canvas:
            Color(*color)
            self.rect = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self._act, size=self._act)

    def _act(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size


class LineaH(Widget):
    """Línea horizontal fina centrada verticalmente."""

    def __init__(self, color=(0.16, 0.36, 0.52, 0.45), **kwargs):
        super().__init__(**kwargs)
        with self.canvas:
            Color(*color)
            self.linea = Line(points=[], width=1)
        self.bind(pos=self._act, size=self._act)

    def _act(self, *args):
        self.linea.points = [self.x, self.center_y, self.right, self.center_y]


# ============================================================
# FONDO ANIMADO
# ============================================================

class FondoTecnologico(Animado):
    """Rejilla, resplandores, partículas con constelaciones y un barrido."""
    N_PARTICULAS = 42
    N_ENLACES = 36
    N_LINEAS_REJILLA = 64

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        azar = random.Random(11)
        self._part = []
        with self.canvas:
            Color(*FONDO)
            self.base = Rectangle(pos=self.pos, size=self.size)

            self.res_1 = _Resplandor((0.05, 0.30, 0.70), 0.045, 9)
            self.res_2 = _Resplandor((0.38, 0.12, 0.80), 0.040, 9)

            Color(0.10, 0.45, 0.80, 0.07)
            self.rejilla = [
                Line(points=[], width=1)
                for _ in range(self.N_LINEAS_REJILLA)
            ]

            Color(0.10, 0.70, 1.0, 0.035)
            self.banda = Rectangle(pos=(0, 0), size=(0, 0))
            Color(0.15, 0.75, 1.0, 0.16)
            self.barrido = Line(points=[], width=1.2)

            self.enlaces = []
            for _ in range(self.N_ENLACES):
                c = Color(0.2, 0.7, 1.0, 0)
                self.enlaces.append((c, Line(points=[], width=1)))

            colores = ((0.30, 0.85, 1.0), (0.25, 0.55, 1.0), (0.65, 0.40, 1.0))
            for _ in range(self.N_PARTICULAS):
                rgb = azar.choice(colores)
                alfa = azar.uniform(0.35, 0.80)
                c = Color(rgb[0], rgb[1], rgb[2], alfa)
                tam = dp(azar.uniform(1.8, 3.8))
                e = Ellipse(pos=(0, 0), size=(tam, tam))
                self._part.append({
                    "nx": azar.random(), "ny": azar.random(),
                    "vx": azar.uniform(-0.012, 0.012),
                    "vy": azar.uniform(0.004, 0.020),
                    "tam": tam, "a": alfa, "c": c, "e": e,
                    "fase": azar.uniform(0, 6.28),
                    "vel": azar.uniform(0.8, 2.2),
                    "x": 0, "y": 0,
                })
        self.bind(pos=self.actualizar, size=self.actualizar)

    def actualizar(self, *args):
        w, h = self.width, self.height
        self.base.pos = self.pos
        self.base.size = self.size
        self.res_1.colocar(self.x + w * 0.10, self.y + h * 0.78,
                           max(w, h) * 0.42)
        self.res_2.colocar(self.right - w * 0.04, self.y + h * 0.12,
                           max(w, h) * 0.40)

        for linea in self.rejilla:
            linea.points = []
        if w < 10 or h < 10:
            return
        paso = max(dp(58), (w + h) / 58.0)
        i = 0
        n = 0
        while i * paso <= w and n < len(self.rejilla):
            x = self.x + i * paso
            self.rejilla[n].points = [x, self.y, x, self.top]
            i += 1
            n += 1
        j = 0
        while j * paso <= h and n < len(self.rejilla):
            y = self.y + j * paso
            self.rejilla[n].points = [self.x, y, self.right, y]
            j += 1
            n += 1

    def animar(self, t, dt):
        w, h = self.width, self.height
        if w < 10 or h < 10:
            return

        # Barrido que baja lentamente por la pantalla.
        ciclo = 9.0
        f = (t % ciclo) / ciclo
        y = self.top + dp(40) - f * (h + dp(80))
        self.barrido.points = [self.x, y, self.right, y]
        self.banda.pos = (self.x, y)
        self.banda.size = (w, dp(70))

        # Partículas.
        parts = self._part
        for p in parts:
            p["nx"] = (p["nx"] + p["vx"] * dt) % 1.0
            p["ny"] = (p["ny"] + p["vy"] * dt) % 1.0
            x = self.x + p["nx"] * w
            yy = self.y + p["ny"] * h
            p["x"], p["y"] = x, yy
            p["e"].pos = (x - p["tam"] / 2, yy - p["tam"] / 2)
            p["c"].a = p["a"] * (0.55 + 0.45 * math.sin(t * p["vel"] + p["fase"]))

        # Constelaciones: unen las partículas cercanas.
        dmax = dp(120)
        dmax2 = dmax * dmax
        usados = 0
        total = len(self.enlaces)
        n = len(parts)
        for i in range(n):
            a = parts[i]
            for j in range(i + 1, n):
                if usados >= total:
                    break
                b = parts[j]
                dx = a["x"] - b["x"]
                dy = a["y"] - b["y"]
                d2 = dx * dx + dy * dy
                if d2 < dmax2:
                    c, linea = self.enlaces[usados]
                    c.a = (1 - math.sqrt(d2) / dmax) * 0.30
                    linea.points = [a["x"], a["y"], b["x"], b["y"]]
                    usados += 1
            if usados >= total:
                break
        for k in range(usados, total):
            self.enlaces[k][0].a = 0


# ============================================================
# PANELES
# ============================================================

class PanelNeon(BoxLayout):
    """Panel redondeado con borde y resplandor. Con acentos=True dibuja
    dos esquinas luminosas de estilo sci-fi."""

    def __init__(self, color=PANEL, borde=BORDE, radio=16,
                 resplandor=0.5, acentos=False, **kwargs):
        super().__init__(**kwargs)
        self.radio = radio
        self.acentos = acentos
        borde = tuple(borde)
        alfa_borde = borde[3] if len(borde) > 3 else 1.0

        with self.canvas.before:
            self._glow = []
            if resplandor > 0:
                for ancho, a in ((dp(7), 0.035), (dp(4.5), 0.055),
                                 (dp(2.5), 0.09)):
                    Color(borde[0], borde[1], borde[2],
                          min(1.0, a * resplandor * 2 * alfa_borde))
                    self._glow.append(Line(
                        rounded_rectangle=self._rr(), width=ancho
                    ))
            Color(*color)
            self.fondo = RoundedRectangle(
                pos=self.pos, size=self.size, radius=[dp(radio)]
            )
            Color(*borde)
            self.marco = Line(rounded_rectangle=self._rr(), width=1.1)
            if acentos:
                Color(borde[0], borde[1], borde[2], 1.0)
                self.acento_1 = Line(points=[], width=dp(1.8))
                self.acento_2 = Line(points=[], width=dp(1.8))
        self.bind(pos=self.actualizar, size=self.actualizar)
        self.actualizar()

    def _rr(self):
        return (self.x, self.y, self.width, self.height, dp(self.radio))

    def actualizar(self, *args):
        rr = self._rr()
        for linea in self._glow:
            linea.rounded_rectangle = rr
        self.fondo.pos = self.pos
        self.fondo.size = self.size
        self.marco.rounded_rectangle = rr
        if self.acentos:
            r = dp(self.radio)
            largo = dp(44)
            self.acento_1.points = [
                self.x + r, self.top, self.x + r + largo, self.top
            ]
            self.acento_2.points = [
                self.right - r - largo, self.y, self.right - r, self.y
            ]


# ============================================================
# BOTONES
# ============================================================

class BotonNeon(HoverBehavior, Button):
    """Botón con resplandor, hover y efecto al pulsar."""
    nivel = NumericProperty(0)  # 0 reposo, 1 hover, 1.4 pulsado

    def __init__(self, color=AZUL, **kwargs):
        super().__init__(**kwargs)
        self.color_acento = color
        self.background_normal = ""
        self.background_down = ""
        self.background_color = (0, 0, 0, 0)
        self.color = BLANCO
        self.font_name = FUENTE
        self.font_size = sp(13)
        self.bold = True
        self.halign = "center"
        self.valign = "middle"

        with self.canvas.before:
            self._glow = []
            for ancho, a in ((dp(6), 0.03), (dp(3.5), 0.05)):
                c = Color(color[0], color[1], color[2], a)
                self._glow.append((c, Line(
                    rounded_rectangle=self._rr(), width=ancho
                ), a))
            self._c_fondo = Color(
                color[0] * 0.14, color[1] * 0.14, color[2] * 0.18, 1
            )
            self.fondo = RoundedRectangle(
                pos=self.pos, size=self.size, radius=[dp(13)]
            )
            self._c_marco = Color(color[0], color[1], color[2], 0.78)
            self.marco = Line(rounded_rectangle=self._rr(), width=1.15)
        self.bind(pos=self.actualizar, size=self.actualizar)

    def _rr(self):
        return (self.x, self.y, self.width, self.height, dp(13))

    def actualizar(self, *args):
        rr = self._rr()
        for _, linea, _ in self._glow:
            linea.rounded_rectangle = rr
        self.fondo.pos = self.pos
        self.fondo.size = self.size
        self.marco.rounded_rectangle = rr
        self.text_size = (self.width - dp(18), self.height - dp(12))

    def on_nivel(self, _, v):
        a = self.color_acento
        f = 0.14 + 0.10 * v
        self._c_fondo.rgba = (a[0] * f, a[1] * f, a[2] * (f + 0.04), 1)
        self._c_marco.a = 0.78 + 0.22 * min(v, 1.0)
        for c, _, base in self._glow:
            c.a = min(1.0, base * (0.6 + 1.6 * v))

    def _ir_a(self, destino, duracion):
        Animation.cancel_all(self, "nivel")
        Animation(nivel=destino, duration=duracion, t="out_quad").start(self)

    def al_hover(self, dentro):
        if self.state != "down":
            self._ir_a(1 if dentro else 0, 0.14)

    def on_press(self):
        self._ir_a(1.4, 0.06)

    def on_release(self):
        self._ir_a(1 if self.hovering else 0, 0.16)


class BotonCerrar(HoverBehavior, ButtonBehavior, Widget):
    """Botón X dibujado con líneas (no depende de glifos de la fuente)."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        with self.canvas:
            self._c_aro = Color(*mezcla(GRIS, 1, 0.55))
            self.aro = Line(circle=(0, 0, 1), width=1.1)
            self._c_x = Color(*GRIS)
            self.x1 = Line(points=[], width=1.5)
            self.x2 = Line(points=[], width=1.5)
        self.bind(pos=self.actualizar, size=self.actualizar)

    def actualizar(self, *args):
        cx, cy = self.center
        r = min(self.width, self.height) / 2 - dp(1)
        s = r * 0.38
        self.aro.circle = (cx, cy, r)
        self.x1.points = [cx - s, cy - s, cx + s, cy + s]
        self.x2.points = [cx - s, cy + s, cx + s, cy - s]

    def al_hover(self, dentro):
        color = ROSA if dentro else GRIS
        self._c_x.rgba = color
        self._c_aro.rgba = mezcla(color, 1, 0.9 if dentro else 0.55)


# ============================================================
# CAMPO DE TEXTO
# ============================================================

class CampoNexus(TextInput):
    def __init__(self, pista, alto=dp(48), multilinea=False, **kwargs):
        super().__init__(**kwargs)
        self.hint_text = pista
        self.multiline = multilinea
        self.size_hint_y = None
        self.height = alto
        self.background_normal = ""
        self.background_active = ""
        self.background_color = (0, 0, 0, 0)
        self.foreground_color = BLANCO
        self.hint_text_color = (0.62, 0.72, 0.85, 1)
        self.cursor_color = CIAN
        self.selection_color = (0.08, 0.35, 0.75, 0.65)
        self.padding = [dp(14), dp(13)]
        self.font_name = FUENTE
        self.font_size = sp(14)
        self.write_tab = False

        with self.canvas.before:
            Color(*PANEL_3)
            self.fondo = RoundedRectangle(
                pos=self.pos, size=self.size, radius=[dp(11)]
            )
            # IMPORTANTE: Kivy dibuja el texto con el último color activo.
            # Sin esta línea el texto heredaba el color oscuro del fondo
            # (PANEL_3) y se volvía invisible. Se restablece al color del texto.
            self._c_texto = Color(*BLANCO)
        with self.canvas.after:
            self._c_borde = Color(*BORDE)
            self.borde = Line(rounded_rectangle=self._rr(), width=1.1)
        self.bind(pos=self.actualizar, size=self.actualizar,
                  focus=self._al_enfocar)
        self.bind(text=self._color_texto, focus=self._color_texto)
        self._color_texto()

    def _color_texto(self, *args):
        vacio = not self.text and not self.focus
        self._c_texto.rgba = self.hint_text_color if vacio else BLANCO

    def _rr(self):
        return (self.x, self.y, self.width, self.height, dp(11))

    def actualizar(self, *args):
        self.fondo.pos = self.pos
        self.fondo.size = self.size
        self.borde.rounded_rectangle = self._rr()

    def _al_enfocar(self, _, enfocado):
        Animation.cancel_all(self._c_borde)
        destino = CIAN if enfocado else BORDE
        Animation(rgba=destino, duration=0.15).start(self._c_borde)


# ============================================================
# ICONOS Y LOGO
# ============================================================

def _arco(cx, cy, rx, ry, a0, a1, n=20):
    """Puntos de un arco elíptico (ángulos en grados, 0 = derecha)."""
    puntos = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        puntos += [cx + rx * math.cos(a), cy + ry * math.sin(a)]
    return puntos


class IconoNexus:
    """Icono vectorial dentro de una insignia circular con anillo giratorio.
    NO es un widget: dibuja en el canvas activo (crear dentro de 'with canvas:')
    y se coloca con colocar(cx, cy, d). Así no depende de ningún layout.
    Tipos: crear (persona +), lista (personajes), buscar (lupa), datos (base)."""

    def __init__(self, tipo="crear", color=CIAN):
        self.tipo = tipo
        self._giro = 0.0
        self._c_halo = Color(color[0], color[1], color[2], 0.06)
        self.halo = Ellipse(pos=(0, 0), size=(0, 0))
        self._c_disco = Color(color[0], color[1], color[2], 0.12)
        self.disco = Ellipse(pos=(0, 0), size=(0, 0))
        Color(color[0], color[1], color[2], 0.40)
        self.anillo = Line(circle=(0, 0, 1), width=dp(1.0))
        Color(color[0], color[1], color[2], 0.85)
        self.aro = Line(circle=(0, 0, 1), width=dp(1.2))
        Color(*color)
        self.figuras = [Line(points=[], width=dp(1.9)) for _ in range(8)]
        self.circulos = [
            Line(circle=(0, 0, 0), width=dp(1.9)) for _ in range(3)
        ]
        # Marcas que giran alrededor de la insignia (4 arcos cortos).
        Color(color[0], color[1], color[2], 0.75)
        self.marcas = [
            Line(circle=(0, 0, 1, 0, 20), width=dp(1.6)) for _ in range(3)
        ]

    def set_nivel(self, v):
        self._c_halo.a = 0.06 + 0.10 * v
        self._c_disco.a = 0.12 + 0.10 * v

    def animar(self, dt, nivel):
        self._giro = (self._giro + dt * (14 + 70 * nivel)) % 360

    def colocar(self, cx, cy, d):
        if d < 4:
            return
        self.halo.size = (d, d)
        self.halo.pos = (cx - d / 2, cy - d / 2)
        disco = d * 0.78
        self.disco.size = (disco, disco)
        self.disco.pos = (cx - disco / 2, cy - disco / 2)
        self.anillo.circle = (cx, cy, d / 2 - dp(1))
        self.aro.circle = (cx, cy, disco / 2)
        for k, marca in enumerate(self.marcas):
            a = self._giro + k * 120
            marca.circle = (cx, cy, d / 2 - dp(1), a, a + 22)

        s = d * 0.16
        for figura in self.figuras:
            figura.points = []
        for circulo in self.circulos:
            circulo.circle = (0, 0, 0)

        if self.tipo == "crear":
            hx, hy = cx - s * 0.35, cy + s * 0.55
            self.circulos[0].circle = (hx, hy, s * 0.62)
            self.figuras[0].points = _arco(
                hx, cy - s * 1.25, s * 1.5, s * 1.1, 0, 180
            )
            bx, by, k = cx + s * 1.05, cy + s * 0.85, s * 0.5
            self.figuras[1].points = [bx - k, by, bx + k, by]
            self.figuras[2].points = [bx, by - k, bx, by + k]
        elif self.tipo == "lista":
            for i in range(3):
                y = cy + s * (1.15 - i * 1.15)
                self.circulos[i].circle = (cx - s * 1.35, y, s * 0.3)
                self.figuras[i].points = [cx - s * 0.8, y, cx + s * 1.5, y]
        elif self.tipo == "buscar":
            lx, ly, r = cx - s * 0.3, cy + s * 0.3, s * 1.25
            self.circulos[0].circle = (lx, ly, r)
            k = 0.7071
            self.figuras[0].points = [
                lx + r * k, ly - r * k,
                lx + (r + s * 1.0) * k, ly - (r + s * 1.0) * k
            ]
            self.figuras[1].points = _arco(lx, ly, r * 0.62, 100, 170, 10)
        elif self.tipo == "categorias":
            # Capas apiladas: una categoría agrupa personajes.
            for i, yc in enumerate((cy + s * 0.75, cy - s * 0.15, cy - s * 1.05)):
                if i == 0:
                    self.figuras[0].points = [
                        cx - s * 1.5, yc, cx, yc + s * 0.8,
                        cx + s * 1.5, yc, cx, yc - s * 0.8, cx - s * 1.5, yc
                    ]
                else:
                    self.figuras[i].points = [
                        cx - s * 1.5, yc, cx, yc - s * 0.8, cx + s * 1.5, yc
                    ]
        elif self.tipo == "asignar":
            # Personaje (nodo) vinculado a una categoría (caja) con una flecha.
            self.circulos[0].circle = (cx - s * 1.3, cy, s * 0.62)
            bx, h = cx + s * 1.3, s * 0.65
            self.figuras[0].points = [
                bx - h, cy - h, bx + h, cy - h, bx + h, cy + h,
                bx - h, cy + h, bx - h, cy - h
            ]
            self.figuras[1].points = [cx - s * 0.65, cy, cx + s * 0.62, cy]
            self.figuras[2].points = [
                cx + s * 0.25, cy + s * 0.37, cx + s * 0.65, cy,
                cx + s * 0.25, cy - s * 0.37
            ]
        elif self.tipo == "datos":
            rx, ry = s * 1.35, s * 0.45
            arriba, medio, abajo = cy + s * 1.15, cy, cy - s * 1.15
            self.figuras[0].points = _arco(cx, arriba, rx, ry, 0, 360, 28)
            self.figuras[1].points = _arco(cx, medio, rx, ry, 180, 360)
            self.figuras[2].points = _arco(cx, abajo, rx, ry, 180, 360)
            self.figuras[3].points = [cx - rx, arriba, cx - rx, abajo]
            self.figuras[4].points = [cx + rx, arriba, cx + rx, abajo]


class LogoNexus(Animado):
    """Logo de NEXUS: hexágono con nodos en los vértices (red), monograma N,
    arcos orbitales que giran y un resplandor que respira."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        with self.canvas:
            self.res = _Resplandor((0.05, 0.55, 1.0), 0.05, 8)

            # Arcos orbitales exteriores.
            Color(0.62, 0.30, 1.0, 0.85)
            self.arco_1 = Line(circle=(0, 0, 1, 0, 60), width=dp(1.6))
            Color(*CIAN)
            self.arco_2 = Line(circle=(0, 0, 1, 180, 230), width=dp(1.6))

            # Hexágonos.
            Color(0.12, 0.42, 1.0, 0.45)
            self.hex_interior = Line(points=[], width=dp(1.0), close=True)
            Color(*CIAN)
            self.hex_exterior = Line(points=[], width=dp(2.0), close=True)

            # Radios sutiles desde los vértices hacia el centro.
            Color(0.10, 0.82, 1.0, 0.16)
            self.radios = [Line(points=[], width=dp(1.0)) for _ in range(6)]

            # Nodos en los seis vértices.
            self.nodos = []
            for _ in range(6):
                c = Color(0.55, 0.95, 1.0, 0.9)
                self.nodos.append((c, Ellipse(pos=(0, 0), size=(0, 0))))

            # Monograma N.
            Color(0.93, 0.98, 1.0, 1)
            self.letra = Line(points=[], width=dp(2.6), joint="miter")
            self._c_chispa = Color(0.10, 0.82, 1.0, 1)
            self.chispa = Ellipse(pos=(0, 0), size=(0, 0))
        self.bind(pos=self.actualizar, size=self.actualizar)

    def actualizar(self, *args):
        cx, cy = self.center
        d = min(self.width, self.height)
        if d < 4:
            return
        R = d * 0.40

        def vertice(k, radio):
            a = math.radians(90 + 60 * k)
            return cx + radio * math.cos(a), cy + radio * math.sin(a)

        ext, inte = [], []
        for k in range(6):
            x, y = vertice(k, R)
            ext += [x, y]
            xi, yi = vertice(k, R * 0.72)
            inte += [xi, yi]
            self.radios[k].points = [x, y, cx, cy]
            c, e = self.nodos[k]
            t = dp(5)
            e.size = (t, t)
            e.pos = (x - t / 2, y - t / 2)
        self.hex_exterior.points = ext
        self.hex_interior.points = inte

        h, w = R * 0.40, R * 0.30
        self.letra.points = [
            cx - w, cy - h, cx - w, cy + h,
            cx + w, cy - h, cx + w, cy + h
        ]
        self._radio_arcos = R * 1.18

    def animar(self, t, dt):
        d = min(self.width, self.height)
        if d < 4:
            return
        cx, cy = self.center
        pulso = 0.5 + 0.5 * math.sin(t * 1.8)
        self.res.colocar(cx, cy, d * (0.62 + 0.08 * pulso))

        r = getattr(self, "_radio_arcos", d * 0.47)
        a1 = (t * 50) % 360
        a2 = (180 - t * 36) % 360
        self.arco_1.circle = (cx, cy, r, a1, a1 + 60)
        self.arco_2.circle = (cx, cy, r, a2, a2 + 50)

        # Un destello recorre los nodos del hexágono.
        for k, (c, _) in enumerate(self.nodos):
            onda = max(0.0, math.sin(t * 2.6 - k * 1.05))
            c.a = 0.35 + 0.65 * onda ** 2

        # Chispa en el centro de la N.
        s = dp(3.5) + dp(2.5) * pulso
        self.chispa.size = (s, s)
        self.chispa.pos = (cx - s / 2, cy - s / 2)
        self._c_chispa.a = 0.55 + 0.45 * pulso


class NucleoHolografico(Animado):
    """Núcleo animado: anillos que giran, arcos, radar, órbitas y pulsos."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        with self.canvas:
            self.aura = _Resplandor((0.05, 0.45, 1.0), 0.05, 10)

            Color(0.20, 0.50, 0.90, 0.40)
            self.marcas = Line(
                circle=(0, 0, 10), width=dp(3),
                dash_length=dp(1.1), dash_offset=dp(6)
            )
            Color(0.04, 0.48, 1.0, 0.60)
            self.anillo_1 = Line(circle=(0, 0, 10), width=dp(1.3))
            Color(0.05, 0.82, 1.0, 0.40)
            self.anillo_2 = Line(circle=(0, 0, 10), width=dp(1.0))
            Color(0.50, 0.22, 1.0, 0.60)
            self.anillo_3 = Line(
                circle=(0, 0, 10), width=dp(1.0),
                dash_length=dp(6), dash_offset=dp(4)
            )

            Color(*CIAN)
            self.arco_1 = Line(circle=(0, 0, 10, 0, 70), width=dp(2.2))
            Color(*ROSA)
            self.arco_2 = Line(circle=(0, 0, 10, 0, 50), width=dp(2.0))
            Color(*AZUL)
            self.arco_3 = Line(circle=(0, 0, 10, 0, 100), width=dp(2.0))

            self._c_pulso = Color(0.10, 0.80, 1.0, 0)
            self.pulso = Line(circle=(0, 0, 10), width=dp(1.2))

            self.radar = []
            for _ in range(6):
                c = Color(0.10, 0.85, 1.0, 0)
                self.radar.append((c, Line(points=[], width=dp(1.3))))

            self._c_relleno = Color(0.10, 0.80, 1.0, 0.10)
            self.rombo_relleno = Quad(points=[0] * 8)
            Color(*CIAN)
            self.rombo = Line(points=[], width=dp(2.0), close=True)

            self.orbitas = []
            for color, tam in ((CIAN, 7), (MORADO, 6), (ROSA, 5)):
                Color(*color)
                self.orbitas.append(
                    (Ellipse(pos=(0, 0), size=(dp(tam), dp(tam))), dp(tam))
                )

            Color(0.05, 0.82, 1.0, 0.85)
            self.circuito_1 = Line(points=[], width=dp(1.0))
            self.circuito_2 = Line(points=[], width=dp(1.0))
            self._c_nodos = Color(0.10, 0.90, 1.0, 0.9)
            self.nodo_1 = Ellipse(pos=(0, 0), size=(dp(5), dp(5)))
            self.nodo_2 = Ellipse(pos=(0, 0), size=(dp(5), dp(5)))
        self.bind(pos=self.actualizar, size=self.actualizar)

    def actualizar(self, *args):
        cx, cy = self.center
        r = min(self.width, self.height) * 0.28
        self.circuito_1.points = [
            self.x + dp(14), cy + r * 1.05,
            self.x + dp(56), cy + r * 1.05,
            self.x + dp(80), cy + r * 0.80
        ]
        self.circuito_2.points = [
            self.right - dp(14), cy - r * 1.05,
            self.right - dp(56), cy - r * 1.05,
            self.right - dp(80), cy - r * 0.80
        ]
        self.nodo_1.pos = (self.x + dp(14) - dp(2.5), cy + r * 1.05 - dp(2.5))
        self.nodo_2.pos = (self.right - dp(14) - dp(2.5), cy - r * 1.05 - dp(2.5))

    def animar(self, t, dt):
        cx, cy = self.center
        r = min(self.width, self.height) * 0.28
        if r < 8:
            return
        pulso = 0.5 + 0.5 * math.sin(t * 1.5)

        self.aura.colocar(cx, cy, r * (1.75 + 0.10 * pulso))
        self.marcas.circle = (cx, cy, r * 1.24)
        self.marcas.dash_offset = (-t * 8) % 1000  # Kivy exige >= 0
        self.anillo_1.circle = (cx, cy, r)
        self.anillo_2.circle = (cx, cy, r * 0.78)
        self.anillo_3.circle = (cx, cy, r * 1.13)
        self.anillo_3.dash_offset = (t * 20) % 1000

        a1 = (t * 42) % 360
        a2 = (-t * 63) % 360
        a3 = (t * 24 + 120) % 360
        self.arco_1.circle = (cx, cy, r * 1.32, a1, a1 + 75)
        self.arco_2.circle = (cx, cy, r * 0.62, a2, a2 + 55)
        self.arco_3.circle = (cx, cy, r * 0.90, a3, a3 + 95)

        # Pulso que se expande y se desvanece.
        f = (t % 3.4) / 3.4
        self.pulso.circle = (cx, cy, r * (1.0 + 0.85 * f))
        self._c_pulso.a = 0.40 * (1 - f)

        # Radar con estela.
        barrido = t * 1.3
        largo = r * 0.78
        for k, (c, linea) in enumerate(self.radar):
            ang = barrido - k * 0.10
            c.a = 0.60 * (1 - k / len(self.radar))
            linea.points = [
                cx, cy,
                cx + largo * math.cos(ang), cy + largo * math.sin(ang)
            ]

        # Rombo central que gira despacio.
        d = r * 0.36 * (1 + 0.06 * pulso)
        giro = t * 0.35 + math.pi / 4
        puntos = []
        for k in range(4):
            ang = giro + k * math.pi / 2
            puntos += [cx + d * 1.25 * math.cos(ang),
                       cy + d * 1.25 * math.sin(ang)]
        self.rombo.points = puntos
        self.rombo_relleno.points = puntos

        # Puntos en órbita.
        for (elipse, tam), radio, vel, fase in zip(
            self.orbitas,
            (r * 1.13, r * 0.78, r * 1.32),
            (0.9, -1.3, 0.6),
            (0.0, 2.0, 4.0)
        ):
            ang = t * vel + fase
            elipse.pos = (
                cx + radio * math.cos(ang) - tam / 2,
                cy + radio * math.sin(ang) - tam / 2
            )

        self._c_nodos.a = 0.45 + 0.50 * pulso


class IndicadorEstado(Animado):
    """Puntito de estado con halo que late."""

    def __init__(self, color=VERDE, **kwargs):
        super().__init__(**kwargs)
        with self.canvas:
            self._c_halo = Color(color[0], color[1], color[2], 0.25)
            self.halo = Ellipse(pos=(0, 0), size=(0, 0))
            Color(*color)
            self.punto = Ellipse(pos=(0, 0), size=(0, 0))
        self.bind(pos=self.actualizar, size=self.actualizar)

    def actualizar(self, *args):
        d = dp(7)
        cx, cy = self.center
        self.punto.size = (d, d)
        self.punto.pos = (cx - d / 2, cy - d / 2)

    def animar(self, t, dt):
        f = 0.5 + 0.5 * math.sin(t * 2.4)
        h = dp(7) + dp(9) * f
        cx, cy = self.center
        self.halo.size = (h, h)
        self.halo.pos = (cx - h / 2, cy - h / 2)
        self._c_halo.a = 0.05 + 0.30 * (1 - f)


# ============================================================
# TARJETAS
# ============================================================

class TarjetaAccion(HoverBehavior, ButtonBehavior, BoxLayout):
    """Tarjeta pulsable con hover, resplandor y barra de acento animada."""
    nivel = NumericProperty(0)

    def __init__(self, titulo, subtitulo, icono, color, callback,
                 indice="01", compacto=False, **kwargs):
        super().__init__(
            orientation="vertical",
            padding=([dp(10), dp(14), dp(10), dp(26)] if compacto
                     else [dp(18), dp(14), dp(18), dp(26)]),
            spacing=dp(4),
            **kwargs
        )
        self.color_acento = color
        self.callback = callback

        with self.canvas.before:
            self._glow = []
            for ancho, a in ((dp(8), 0.025), (dp(5), 0.04), (dp(2.6), 0.07)):
                c = Color(color[0], color[1], color[2], a)
                self._glow.append((c, Line(
                    rounded_rectangle=self._rr(), width=ancho
                ), a))
            self._c_fondo = Color(color[0] * .10, color[1] * .10,
                                  color[2] * .15, 1)
            self.fondo = RoundedRectangle(
                pos=self.pos, size=self.size, radius=[dp(15)]
            )
            self._c_marco = Color(color[0] * .72, color[1] * .72,
                                  color[2] * .72, .9)
            self.marco = Line(rounded_rectangle=self._rr(), width=1.05)
            Color(color[0], color[1], color[2], 1)
            self.esquina = Line(points=[], width=dp(2.2))
            self._c_barra = Color(color[0], color[1], color[2], 0.9)
            self.barra = Line(points=[], width=dp(1.6))
            self.icono = IconoNexus(icono, color)

        zona = FloatLayout()
        zona.add_widget(etiqueta(
            indice, 11, mezcla(color, 0.85, 0.9), True, mono=True,
            halign="right", valign="top", size_hint=(None, None),
            size=(dp(40), dp(18)), pos_hint={"right": 1, "top": 1}
        ))
        self.add_widget(zona)
        self.add_widget(etiqueta(
            titulo, 12 if compacto else 15, BLANCO, True, halign="center",
            shorten=True, size_hint=(1, None), height=dp(26)
        ))
        self.add_widget(etiqueta(
            subtitulo, 9 if compacto else 10, GRIS, halign="center",
            shorten=True, size_hint=(1, None), height=dp(18)
        ))

        self.bind(pos=self.actualizar, size=self.actualizar)
        self.bind(on_release=self._ejecutar_callback)
        self.actualizar()
        self._evento_icono = Clock.schedule_interval(self._anim_icono, 1 / 30.)

    def _rr(self):
        return (self.x, self.y, self.width, self.height, dp(15))

    def actualizar(self, *args):
        rr = self._rr()
        for _, linea, _ in self._glow:
            linea.rounded_rectangle = rr
        self.fondo.pos = self.pos
        self.fondo.size = self.size
        self.marco.rounded_rectangle = rr
        r = dp(15)
        self.esquina.points = [
            self.x + r, self.top, self.x + r + dp(40), self.top
        ]
        self._actualizar_barra()
        self._colocar_icono()

    def _colocar_icono(self):
        # Zona libre: desde bajo el título hasta el borde superior.
        arriba = self.top - dp(14)
        abajo = self.y + dp(26) + dp(26) + dp(18) + dp(8)
        alto = arriba - abajo
        d = max(dp(40), min(dp(92), alto * 0.92))
        self.icono.colocar(self.center_x, abajo + alto / 2, d)

    def _anim_icono(self, dt):
        self.icono.animar(dt, self.nivel)
        self._colocar_icono()

    def _actualizar_barra(self):
        pad = dp(18)
        y = self.y + dp(13)
        largo = (self.width - 2 * pad) * (0.14 + 0.86 * min(self.nivel, 1.0))
        mitad = largo / 2
        self.barra.points = [self.center_x - mitad, y, self.center_x + mitad, y]

    def on_nivel(self, _, v):
        a = self.color_acento
        f = 0.10 + 0.07 * v
        self._c_fondo.rgba = (a[0] * f, a[1] * f, a[2] * (f + 0.05), 1)
        self._c_marco.rgba = (a[0] * (.72 + .28 * min(v, 1)),
                              a[1] * (.72 + .28 * min(v, 1)),
                              a[2] * (.72 + .28 * min(v, 1)), .9)
        for c, _, base in self._glow:
            c.a = min(1.0, base * (0.5 + 2.2 * v))
        self.icono.set_nivel(v)
        self._actualizar_barra()

    def _ir_a(self, destino, duracion):
        Animation.cancel_all(self, "nivel")
        Animation(nivel=destino, duration=duracion, t="out_quad").start(self)

    def al_hover(self, dentro):
        if self.state != "down":
            self._ir_a(1 if dentro else 0, 0.18)

    def on_press(self):
        self._ir_a(1.5, 0.07)

    def on_release(self):
        self._ir_a(1 if self.hovering else 0, 0.20)

    def _ejecutar_callback(self, *args):
        if callable(self.callback):
            self.callback()


class ContadorLabel(Label):
    """Número grande que sube animado hasta su valor."""
    valor = NumericProperty(0)

    def __init__(self, color=CIAN, tamano=34, **kwargs):
        kwargs.setdefault("font_name", FUENTE)
        super().__init__(
            text="00", font_size=sp(tamano), color=color, bold=True,
            halign="left", valign="middle", **kwargs
        )
        self.bind(size=lambda o, v: setattr(o, "text_size", v))

    def on_valor(self, _, v):
        self.text = str(int(round(v))).zfill(2)

    def animar_a(self, destino, duracion=0.9):
        Animation.cancel_all(self, "valor")
        Animation(valor=destino, duration=duracion, t="out_cubic").start(self)


class TarjetaEstadistica(PanelNeon):
    """Mosaico con un título pequeño y un contador animado."""

    def __init__(self, titulo, color, detalle="", compacto=False, **kwargs):
        super().__init__(
            color=PANEL_2, borde=mezcla(color, 0.8, 0.9), radio=14,
            orientation="vertical",
            padding=[dp(12) if compacto else dp(18), dp(10)],
            spacing=dp(0), acentos=True, **kwargs
        )
        self.add_widget(etiqueta(
            titulo, 9, GRIS, True, mono=True, halign="left",
            size_hint_y=None, height=dp(18)
        ))
        self.contador = ContadorLabel(color=color, tamano=30 if compacto else 34)
        self.add_widget(self.contador)
        if detalle:
            self.add_widget(etiqueta(
                detalle, 8, mezcla(color, 0.85, 0.9), mono=True,
                halign="left", size_hint_y=None, height=dp(14)
            ))


class BarraProgreso(Widget):
    """Barra horizontal animada. valor va de 0 a 1."""
    valor = NumericProperty(0)

    def __init__(self, color=CIAN, **kwargs):
        super().__init__(**kwargs)
        with self.canvas:
            Color(color[0], color[1], color[2], 0.14)
            self.pista = RoundedRectangle(pos=self.pos, size=self.size,
                                          radius=[dp(4)])
            Color(*color)
            self.relleno = RoundedRectangle(pos=self.pos, size=(0, 0),
                                            radius=[dp(4)])
        self.bind(pos=self.actualizar, size=self.actualizar,
                  valor=self.actualizar)

    def actualizar(self, *args):
        self.pista.pos = self.pos
        self.pista.size = self.size
        self.relleno.pos = self.pos
        self.relleno.size = (
            max(0.0, min(1.0, self.valor)) * self.width, self.height
        )

    def animar_a(self, destino, duracion=0.8):
        Animation.cancel_all(self, "valor")
        Animation(valor=destino, duration=duracion, t="out_cubic").start(self)


class Avatar(Label):
    """Círculo con las iniciales del personaje."""

    def __init__(self, texto="?", color=CIAN, tamano=14, **kwargs):
        kwargs.setdefault("font_name", FUENTE)
        super().__init__(
            text=texto, font_size=sp(tamano), bold=True, color=color,
            **kwargs
        )
        with self.canvas.before:
            Color(color[0], color[1], color[2], 0.13)
            self.disco = Ellipse(pos=self.pos, size=self.size)
            Color(color[0], color[1], color[2], 0.90)
            self.aro = Line(circle=(0, 0, 1), width=dp(1.3))
        self.bind(pos=self.actualizar, size=self.actualizar)

    def actualizar(self, *args):
        d = min(self.width, self.height)
        cx, cy = self.center
        self.disco.pos = (cx - d / 2, cy - d / 2)
        self.disco.size = (d, d)
        self.aro.circle = (cx, cy, max(1, d / 2 - dp(1)))


# ============================================================
# VENTANA MODAL
# ============================================================

def scroll_nexus(color=CIAN, **kwargs):
    return ScrollView(
        do_scroll_x=False,
        bar_width=dp(4),
        bar_color=(color[0], color[1], color[2], 0.70),
        bar_inactive_color=(color[0], color[1], color[2], 0.22),
        scroll_type=["bars", "content"],
        **kwargs
    )


class VentanaNexus(ModalView):
    """Ventana modal con cabecera, título, botón cerrar y panel con brillo."""

    def __init__(self, titulo, contenido, ancho=0.8, alto=0.8,
                 borde=CIAN, subtitulo="", **kwargs):
        super().__init__(
            size_hint=(ancho, alto),
            auto_dismiss=True,
            background="",
            background_color=(0, 0, 0, 0),
            overlay_color=(0.0, 0.008, 0.03, 0.84),
            **kwargs
        )
        panel = PanelNeon(
            color=PANEL, borde=mezcla(borde, 0.85, 0.95), radio=18,
            resplandor=0.9, acentos=True, orientation="vertical"
        )

        cabecera = BoxLayout(
            orientation="horizontal", size_hint_y=None, height=dp(64),
            padding=[dp(22), dp(12), dp(16), dp(10)], spacing=dp(12)
        )
        cabecera.add_widget(RectColor(
            color=borde, size_hint=(None, 1), width=dp(4)
        ))
        textos = BoxLayout(orientation="vertical", spacing=dp(1))
        textos.add_widget(etiqueta(
            titulo, 16, BLANCO, True, halign="left"
        ))
        if subtitulo:
            textos.add_widget(etiqueta(
                subtitulo, 9, mezcla(borde, 1, 0.95), mono=True,
                halign="left", size_hint_y=None, height=dp(16)
            ))
        cabecera.add_widget(textos)
        cerrar = BotonCerrar(
            size_hint=(None, None), size=(dp(32), dp(32)),
            pos_hint={"center_y": 0.5}
        )
        cerrar.bind(on_release=lambda *_: self.dismiss())
        cabecera.add_widget(cerrar)

        panel.add_widget(cabecera)
        panel.add_widget(RectColor(
            color=mezcla(borde, 0.55, 0.55), size_hint_y=None, height=dp(1)
        ))
        panel.add_widget(contenido)
        self.add_widget(panel)
