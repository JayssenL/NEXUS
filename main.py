"""
NEXUS - Character Management System
Archivo principal. Requiere nexus_ui.py en la misma carpeta.
"""

# La configuración de Kivy DEBE ir antes de importar la ventana.
# Así desaparece el aviso de minimum_width / minimum_height.
import os

from kivy.config import Config
from kivy.utils import platform

# MOVIL = teléfono (o prueba en PC con:  set NEXUS_MOVIL=1  y luego python main.py)
EN_TELEFONO = platform in ("android", "ios")
MOVIL = EN_TELEFONO or os.environ.get("NEXUS_MOVIL") == "1"

if not EN_TELEFONO:
    if MOVIL:  # simula un teléfono vertical en el PC
        Config.set("graphics", "width", "400")
        Config.set("graphics", "height", "820")
    else:
        Config.set("graphics", "width", "1180")
        Config.set("graphics", "height", "760")
        Config.set("graphics", "minimum_width", "900")
        Config.set("graphics", "minimum_height", "620")
    Config.set("input", "mouse", "mouse,disable_multitouch")  # sin puntos rojos
# Esc (en Android, el botón Atrás) cierra ventanas, no la app.
Config.set("kivy", "exit_on_escape", "0")

import datetime
import traceback

from kivy.app import App
from kivy.animation import Animation
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.screenmanager import FadeTransition, ScreenManager, Screen
from kivy.uix.widget import Widget

from nexus_ui import (
    FONDO, PANEL_2, CIAN, AZUL, MORADO, VERDE, ROSA, AMBAR,
    BLANCO, GRIS, mezcla, color_de, etiqueta, Parrafo,
    FondoTecnologico, PanelNeon, BotonNeon, CampoNexus, LogoNexus,
    NucleoHolografico, IndicadorEstado, TarjetaAccion, TarjetaEstadistica,
    BarraProgreso, Avatar, VentanaNexus, LineaH, scroll_nexus
)
from sistema import SistemaPersonajes


MESES = ["ENE", "FEB", "MAR", "ABR", "MAY", "JUN",
         "JUL", "AGO", "SEP", "OCT", "NOV", "DIC"]


def iniciales(personaje):
    return (personaje.nombre[:1] + personaje.apellido[:1]).upper()


# ============================================================
# PANTALLA PRINCIPAL
# ============================================================

class PantallaPrincipal(Screen):
    def __init__(self, sistema, **kwargs):
        super().__init__(**kwargs)
        self.sistema = sistema
        self._tarjetas = []

        base = FloatLayout()
        self.add_widget(base)
        base.add_widget(FondoTecnologico(
            size_hint=(1, 1), pos_hint={"x": 0, "y": 0}
        ))

        self.raiz = BoxLayout(
            orientation="vertical",
            padding=([dp(14), dp(12), dp(14), dp(10)] if MOVIL
                     else [dp(28), dp(20), dp(28), dp(14)]),
            spacing=dp(12) if MOVIL else dp(16),
            size_hint=(1, 1),
            pos_hint={"x": 0, "y": 0}
        )
        self.raiz.opacity = 0
        base.add_widget(self.raiz)

        self._construir_encabezado()
        self._construir_cuerpo()
        self._construir_pie()

        Clock.schedule_interval(self._tick_reloj, 1)
        self._tick_reloj(0)
        Clock.schedule_once(self._entrada, 0.15)

    # --------------------------------------------------------
    # CONSTRUCCIÓN
    # --------------------------------------------------------

    def _construir_encabezado(self):
        encabezado = BoxLayout(
            orientation="horizontal", size_hint_y=None,
            height=dp(66) if MOVIL else dp(78),
            spacing=dp(12) if MOVIL else dp(16)
        )
        encabezado.add_widget(LogoNexus(
            size_hint=(None, 1), width=dp(64) if MOVIL else dp(80)
        ))

        marca = BoxLayout(
            orientation="vertical",
            **({} if MOVIL else {"size_hint_x": None, "width": dp(380)})
        )
        marca.add_widget(etiqueta(
            "NEXUS", 30 if MOVIL else 36, BLANCO, True, halign="left"
        ))
        marca.add_widget(etiqueta(
            "CHARACTER MANAGEMENT SYSTEM", 9, CIAN, True, mono=True,
            halign="left", size_hint_y=None, height=dp(18)
        ))
        encabezado.add_widget(marca)
        if MOVIL:  # en el teléfono no hay reloj ni píldora de estado
            self.lbl_hora = self.lbl_fecha = None
            self.raiz.add_widget(encabezado)
            return
        encabezado.add_widget(Widget())

        reloj = BoxLayout(
            orientation="vertical", size_hint=(None, 1), width=dp(150)
        )
        self.lbl_hora = etiqueta(
            "", 21, BLANCO, True, mono=True, halign="right"
        )
        self.lbl_fecha = etiqueta(
            "", 10, GRIS, mono=True, halign="right",
            size_hint_y=None, height=dp(20)
        )
        reloj.add_widget(self.lbl_hora)
        reloj.add_widget(self.lbl_fecha)
        encabezado.add_widget(reloj)

        columna_estado = BoxLayout(
            orientation="vertical", size_hint=(None, 1), width=dp(170)
        )
        pastilla = PanelNeon(
            color=PANEL_2, borde=(0.08, 0.55, 0.48, 0.85), radio=19,
            resplandor=0.4, orientation="horizontal",
            size_hint=(1, None), height=dp(38),
            padding=[dp(14), dp(4), dp(10), dp(4)], spacing=dp(6)
        )
        pastilla.add_widget(IndicadorEstado(size_hint=(None, 1), width=dp(18)))
        pastilla.add_widget(etiqueta(
            "SISTEMA ACTIVO", 9, VERDE, True, mono=True, halign="left"
        ))
        columna_estado.add_widget(Widget())
        columna_estado.add_widget(pastilla)
        columna_estado.add_widget(Widget())
        encabezado.add_widget(columna_estado)

        self.raiz.add_widget(encabezado)

    def _construir_cuerpo(self):
        cuerpo = BoxLayout(orientation="horizontal", spacing=dp(18))

        izquierda = BoxLayout(
            orientation="vertical", spacing=dp(12) if MOVIL else dp(14),
            size_hint_x=1 if MOVIL else 0.68
        )

        # Estadísticas.
        fila_stats = BoxLayout(
            orientation="horizontal", spacing=dp(8) if MOVIL else dp(12),
            size_hint_y=None, height=dp(84) if MOVIL else dp(100)
        )
        self.contadores = []
        for titulo, color, detalle in (
            ("PERSONAJES", CIAN, "REGISTROS ACTIVOS"),
            ("CATEGORÍAS", MORADO, "GRUPOS CREADOS"),
            ("ASIGNACIONES", VERDE, "PERFILES VINCULADOS"),
        ):
            tarjeta = TarjetaEstadistica(
                titulo, color, "" if MOVIL else detalle, compacto=MOVIL
            )
            self.contadores.append(tarjeta.contador)
            fila_stats.add_widget(tarjeta)
        izquierda.add_widget(fila_stats)

        # Título de sección con línea.
        seccion = BoxLayout(
            orientation="horizontal", size_hint_y=None,
            height=dp(22), spacing=dp(10)
        )
        titulo_seccion = etiqueta(
            "CENTRO DE OPERACIONES", 11, GRIS, True, mono=True,
            size_hint_x=None
        )
        titulo_seccion.bind(
            texture_size=lambda w, s: setattr(w, "width", s[0] + dp(4))
        )
        seccion.add_widget(titulo_seccion)
        seccion.add_widget(LineaH())
        izquierda.add_widget(seccion)

        # Tarjetas de acción.
        acciones = GridLayout(
            cols=2 if MOVIL else 3, spacing=dp(12) if MOVIL else dp(14)
        )
        definiciones = (
            ("CREAR PERSONAJE", "Registrar una nueva identidad",
             "crear", AZUL, self.ventana_crear_personaje, "01"),
            ("MIS PERSONAJES", "Explorar y consultar registros",
             "lista", MORADO, self.ventana_mis_personajes, "02"),
            ("BUSCAR", "Localizar un personaje al instante",
             "buscar", VERDE, self.ventana_buscar, "03"),
            ("CATEGORÍAS", "Crear y gestionar grupos",
             "categorias", CIAN, self.ventana_categorias, "04"),
            ("ASIGNAR", "Vincular personaje, historia y poderes",
             "asignar", AMBAR, self.ventana_asignar, "05"),
            ("DATOS", "Resumen de la base de datos",
             "datos", ROSA, self.ventana_datos, "06"),
        )
        for titulo, sub, icono, color, funcion, indice in definiciones:
            tarjeta = TarjetaAccion(
                titulo, sub, icono, color,
                lambda f=funcion: self.ejecutar_seguro(f),
                indice=indice, compacto=MOVIL
            )
            tarjeta.opacity = 0
            self._tarjetas.append(tarjeta)
            acciones.add_widget(tarjeta)
        izquierda.add_widget(acciones)
        cuerpo.add_widget(izquierda)

        if MOVIL:  # el panel del núcleo solo cabe en pantallas anchas
            self.caja_recientes = None
            self.raiz.add_widget(cuerpo)
            return

        # Panel derecho: núcleo y últimos registros.
        derecha = PanelNeon(
            color=(0.018, 0.038, 0.085, 0.96),
            borde=(0.08, 0.30, 0.72, 0.9), radio=18, acentos=True,
            orientation="vertical", padding=[dp(14), dp(16)],
            spacing=dp(8), size_hint_x=0.32
        )
        cabecera = BoxLayout(
            orientation="horizontal", size_hint_y=None, height=dp(22)
        )
        cabecera.add_widget(etiqueta(
            "NEXUS CORE", 11, CIAN, True, mono=True, halign="left"
        ))
        cabecera.add_widget(etiqueta(
            "N/01", 10, GRIS, mono=True, halign="right"
        ))
        derecha.add_widget(cabecera)
        derecha.add_widget(NucleoHolografico())
        derecha.add_widget(etiqueta(
            "ÚLTIMOS REGISTROS", 9, CIAN, True, mono=True, halign="left",
            size_hint_y=None, height=dp(20)
        ))
        self.caja_recientes = BoxLayout(
            orientation="vertical", spacing=dp(6),
            size_hint_y=None, height=dp(3 * 38 + 2 * 6)
        )
        derecha.add_widget(self.caja_recientes)
        derecha.add_widget(etiqueta(
            "LOCAL SYSTEM  /  READY", 8, GRIS, mono=True,
            size_hint_y=None, height=dp(18)
        ))
        cuerpo.add_widget(derecha)
        self.raiz.add_widget(cuerpo)

        self.refrescar_recientes()

    def _construir_pie(self):
        pie = BoxLayout(
            orientation="horizontal", size_hint_y=None, height=dp(22)
        )
        pie.add_widget(etiqueta(
            "NEXUS  /  CHARACTER MANAGEMENT", 8, GRIS, mono=True,
            halign="left"
        ))
        pie.add_widget(etiqueta(
            "OFFLINE STORAGE  /  JSON", 8, GRIS, mono=True, halign="right"
        ))
        self.raiz.add_widget(pie)

    # --------------------------------------------------------
    # ANIMACIONES Y ESTADO
    # --------------------------------------------------------

    def _entrada(self, dt):
        Animation(opacity=1, duration=0.5, t="out_quad").start(self.raiz)
        for i, tarjeta in enumerate(self._tarjetas):
            Clock.schedule_once(
                lambda _dt, t=tarjeta: Animation(
                    opacity=1, duration=0.45, t="out_cubic"
                ).start(t),
                0.25 + 0.11 * i
            )
        self.actualizar_estadisticas()

    def _tick_reloj(self, dt):
        if self.lbl_hora is None:
            return
        ahora = datetime.datetime.now()
        self.lbl_hora.text = ahora.strftime("%H:%M:%S")
        self.lbl_fecha.text = f"{ahora.day:02d} {MESES[ahora.month - 1]} {ahora.year}"

    def actualizar_estadisticas(self):
        personajes = len(self.sistema.personajes)
        categorias = len(self.sistema.categorias)
        asignaciones = sum(
            len(c.perfiles) for c in self.sistema.categorias.values()
        )
        for contador, valor in zip(
            self.contadores, (personajes, categorias, asignaciones)
        ):
            contador.animar_a(valor)
        self.refrescar_recientes()

    def refrescar_recientes(self):
        if self.caja_recientes is None:
            return
        self.caja_recientes.clear_widgets()
        recientes = list(self.sistema.personajes.values())[-3:][::-1]
        if not recientes:
            self.caja_recientes.add_widget(etiqueta(
                "Sin registros todavía.", 10, GRIS, halign="left"
            ))
            return
        for personaje in recientes:
            color = color_de(personaje.id)
            fila = BoxLayout(
                orientation="horizontal", spacing=dp(10),
                size_hint_y=None, height=dp(38)
            )
            fila.add_widget(Avatar(
                iniciales(personaje), color, 11,
                size_hint=(None, 1), width=dp(38)
            ))
            info = BoxLayout(orientation="vertical")
            info.add_widget(etiqueta(
                f"{personaje.nombre} {personaje.apellido}", 11, BLANCO, True,
                halign="left", shorten=True
            ))
            info.add_widget(etiqueta(
                f"ID {str(personaje.id)[:14]}", 8, GRIS, mono=True,
                halign="left", shorten=True
            ))
            fila.add_widget(info)
            self.caja_recientes.add_widget(fila)

    def ejecutar_seguro(self, funcion):
        """Evita que un error de una ventana cierre toda la aplicación."""
        try:
            funcion()
        except Exception as error:
            traceback.print_exc()
            self.mostrar_aviso(
                "NO SE PUDO ABRIR ESTA SECCIÓN",
                f"Ocurrió un error al abrir la ventana.\n\n{error}",
                ROSA
            )

    # --------------------------------------------------------
    # VENTANAS Y UTILIDADES
    # --------------------------------------------------------

    def abrir_ventana(self, titulo, contenido, ancho=0.8, alto=0.8,
                      borde=CIAN, subtitulo=""):
        if MOVIL:
            ancho = 0.94
        ventana = VentanaNexus(
            titulo, contenido, ancho=ancho, alto=alto,
            borde=borde, subtitulo=subtitulo
        )
        ventana.open()
        return ventana

    def boton(self, texto, color=AZUL, alto=dp(44)):
        return BotonNeon(
            text=texto, color=color, size_hint_y=None, height=alto
        )

    def mostrar_aviso(self, titulo, mensaje, color=CIAN):
        contenido = BoxLayout(
            orientation="vertical", padding=dp(22), spacing=dp(16)
        )
        contenido.add_widget(etiqueta(
            mensaje, 13, BLANCO, halign="center", valign="middle"
        ))
        aceptar = self.boton("ACEPTAR", color, dp(46))
        contenido.add_widget(aceptar)
        ventana = self.abrir_ventana(
            titulo, contenido, ancho=0.46, alto=0.40, borde=color
        )
        aceptar.bind(on_release=lambda *_: ventana.dismiss())

    def fila_personaje(self, personaje, alto=dp(74), al_cerrar=None):
        color = color_de(personaje.id)
        cantidad = sum(
            1 for c in self.sistema.categorias.values()
            if personaje.id in c.perfiles
        )
        fila = PanelNeon(
            color=PANEL_2, borde=mezcla(color, 0.75, 0.85), radio=13,
            resplandor=0.3, orientation="horizontal",
            padding=[dp(14), dp(9), dp(14), dp(9)],
            spacing=dp(10) if MOVIL else dp(14),
            size_hint_y=None, height=alto
        )
        fila.add_widget(Avatar(
            iniciales(personaje), color, 15,
            size_hint=(None, 1), width=dp(44) if MOVIL else dp(54)
        ))
        info = BoxLayout(orientation="vertical", spacing=dp(2))
        info.add_widget(etiqueta(
            f"{personaje.nombre} {personaje.apellido}", 14, BLANCO, True,
            halign="left", shorten=True
        ))
        info.add_widget(etiqueta(
            f"ID {str(personaje.id)[:8 if MOVIL else 16]}  /  {cantidad} CAT.",
            9, GRIS, mono=True, halign="left", shorten=True
        ))
        fila.add_widget(info)
        ver = self.boton("VER", color, dp(38))
        ver.size_hint_x = None
        ver.width = dp(64) if MOVIL else dp(88)
        ver.pos_hint = {"center_y": 0.5}
        ver.bind(on_release=lambda _, p=personaje:
                 self.mostrar_detalle_personaje(p, al_cerrar))
        fila.add_widget(ver)
        return fila

    # --------------------------------------------------------
    # CREAR PERSONAJE
    # --------------------------------------------------------

    def ventana_crear_personaje(self):
        contenido = BoxLayout(
            orientation="vertical", spacing=dp(8),
            padding=[dp(26), dp(18), dp(26), dp(24)]
        )
        contenido.add_widget(etiqueta(
            "Registra una nueva identidad en la base de datos.",
            11, GRIS, halign="left", size_hint_y=None, height=dp(24)
        ))
        contenido.add_widget(etiqueta(
            "NOMBRE", 9, CIAN, True, mono=True, halign="left",
            size_hint_y=None, height=dp(20)
        ))
        nombre = CampoNexus("Escribe el nombre")
        contenido.add_widget(nombre)
        contenido.add_widget(etiqueta(
            "APELLIDO", 9, CIAN, True, mono=True, halign="left",
            size_hint_y=None, height=dp(20)
        ))
        apellido = CampoNexus("Escribe el apellido")
        contenido.add_widget(apellido)
        contenido.add_widget(Widget())
        guardar = self.boton("GUARDAR PERSONAJE", AZUL, dp(50))
        contenido.add_widget(guardar)

        ventana = self.abrir_ventana(
            "CREAR PERSONAJE", contenido, ancho=0.46, alto=0.66,
            borde=AZUL, subtitulo="NUEVA IDENTIDAD"
        )
        nombre.bind(on_text_validate=lambda *_: setattr(apellido, "focus", True))
        apellido.bind(on_text_validate=lambda *_: self.guardar_personaje(
            nombre.text, apellido.text, ventana
        ))
        guardar.bind(on_release=lambda *_: self.guardar_personaje(
            nombre.text, apellido.text, ventana
        ))
        Clock.schedule_once(lambda dt: setattr(nombre, "focus", True), 0.35)

    def guardar_personaje(self, nombre, apellido, ventana):
        nombre = nombre.strip()
        apellido = apellido.strip()
        if not nombre or not apellido:
            self.mostrar_aviso(
                "DATOS INCOMPLETOS",
                "Escribe el nombre y el apellido antes de guardar.",
                AMBAR
            )
            return
        try:
            personaje = self.sistema.crear_personaje(nombre, apellido)
            self.actualizar_estadisticas()
            ventana.dismiss()
            self.mostrar_aviso(
                "REGISTRO COMPLETADO",
                f"{personaje.nombre} {personaje.apellido}\n"
                "Se guardó correctamente en la base de datos.",
                VERDE
            )
        except Exception as error:
            self.mostrar_aviso("ERROR AL GUARDAR", str(error), ROSA)

    # --------------------------------------------------------
    # LISTA DE PERSONAJES
    # --------------------------------------------------------

    def ventana_mis_personajes(self):
        contenido = BoxLayout(
            orientation="vertical", spacing=dp(10),
            padding=[dp(20), dp(14), dp(20), dp(18)]
        )
        resumen = etiqueta(
            "", 10, CIAN, True, mono=True, halign="left",
            size_hint_y=None, height=dp(22)
        )
        contenido.add_widget(resumen)
        scroll = scroll_nexus(MORADO)
        lista = GridLayout(
            cols=1, spacing=dp(10), size_hint_y=None, padding=[0, 0, dp(8), 0]
        )
        lista.bind(minimum_height=lista.setter("height"))

        def pintar():
            lista.clear_widgets()
            personajes = sorted(
                self.sistema.personajes.values(),
                key=lambda p: (p.nombre.lower(), p.apellido.lower())
            )
            resumen.text = f"{len(personajes)} PERSONAJE(S) REGISTRADO(S)"
            if not personajes:
                lista.add_widget(etiqueta(
                    "Todavía no hay personajes registrados.",
                    12, GRIS, size_hint_y=None, height=dp(60)
                ))
            for personaje in personajes:
                lista.add_widget(self.fila_personaje(personaje, al_cerrar=pintar))

        pintar()
        scroll.add_widget(lista)
        contenido.add_widget(scroll)
        self.abrir_ventana(
            "MIS PERSONAJES", contenido, ancho=0.62, alto=0.88,
            borde=MORADO, subtitulo="BASE DE DATOS LOCAL"
        )

    # --------------------------------------------------------
    # PERFIL DEL PERSONAJE (con trasfondo por categoría)
    # --------------------------------------------------------

    def mostrar_detalle_personaje(self, personaje, al_cerrar=None):
        color = color_de(personaje.id)
        contenido = BoxLayout(
            orientation="vertical", spacing=dp(12),
            padding=[dp(22), dp(16), dp(22), dp(18)]
        )

        perfil_cab = BoxLayout(
            orientation="horizontal", spacing=dp(16),
            size_hint_y=None, height=dp(72)
        )
        perfil_cab.add_widget(Avatar(
            iniciales(personaje), color, 22,
            size_hint=(None, 1), width=dp(72)
        ))
        datos = BoxLayout(orientation="vertical", spacing=dp(2))
        datos.add_widget(etiqueta(
            f"{personaje.nombre} {personaje.apellido}", 20, BLANCO, True,
            halign="left", shorten=True
        ))
        datos.add_widget(etiqueta(
            f"ID  {personaje.id}", 9, GRIS, mono=True, halign="left",
            shorten=True, size_hint_y=None, height=dp(22)
        ))
        perfil_cab.add_widget(datos)
        contenido.add_widget(perfil_cab)

        titulo_cat = etiqueta(
            "", 10, CIAN, True, mono=True, halign="left",
            size_hint_y=None, height=dp(24)
        )
        contenido.add_widget(titulo_cat)
        zona = BoxLayout(orientation="vertical")
        contenido.add_widget(zona)

        def quitar_de(categoria):
            self.sistema.quitar_personaje_categoria(personaje.id, categoria.id)
            self.actualizar_estadisticas()
            pintar()

        def pintar():
            zona.clear_widgets()
            asignadas = [
                c for c in self.sistema.categorias.values()
                if personaje.id in c.perfiles
            ]
            titulo_cat.text = f"CATEGORÍAS ASIGNADAS  /  {len(asignadas):02d}"
            if not asignadas:
                zona.add_widget(etiqueta(
                    "Este personaje todavía no pertenece a ninguna categoría.\n"
                    "Pulsa el botón de abajo para asignarlo y darle\n"
                    "una historia y habilidades.",
                    11, GRIS, halign="center"
                ))
                return
            scroll = scroll_nexus(color)
            lista = GridLayout(
                cols=1, spacing=dp(10), size_hint_y=None,
                padding=[0, 0, dp(8), 0]
            )
            lista.bind(minimum_height=lista.setter("height"))
            for categoria in asignadas:
                trasfondo = categoria.obtener_trasfondo(personaje.id)
                tarjeta = PanelNeon(
                    color=PANEL_2, borde=mezcla(CIAN, 0.7, 0.8), radio=13,
                    resplandor=0.3, orientation="vertical",
                    padding=[dp(16), dp(12)], spacing=dp(6),
                    size_hint_y=None
                )
                tarjeta.bind(minimum_height=tarjeta.setter("height"))
                tarjeta.add_widget(etiqueta(
                    categoria.nombre.upper(), 12, CIAN, True,
                    halign="left", size_hint_y=None, height=dp(22)
                ))
                tarjeta.add_widget(etiqueta(
                    "HISTORIA", 8, GRIS, True, mono=True, halign="left",
                    size_hint_y=None, height=dp(14)
                ))
                tarjeta.add_widget(Parrafo(
                    trasfondo.historia or "Sin historia", 11, BLANCO
                ))
                tarjeta.add_widget(etiqueta(
                    "HABILIDADES", 8, GRIS, True, mono=True, halign="left",
                    size_hint_y=None, height=dp(14)
                ))
                tarjeta.add_widget(Parrafo(
                    trasfondo.habilidades or "Sin habilidades", 11, BLANCO
                ))
                acciones = BoxLayout(
                    orientation="horizontal", spacing=dp(10),
                    size_hint_y=None, height=dp(38)
                )
                editar = self.boton("EDITAR", AZUL, dp(38))
                quitar = self.boton("QUITAR", ROSA, dp(38))
                editar.bind(on_release=lambda _, c=categoria:
                            self.ventana_editar_trasfondo(personaje, c, pintar))
                quitar.bind(on_release=lambda _, c=categoria: self.confirmar(
                    "QUITAR DE CATEGORÍA",
                    f"¿Quitar a {personaje.nombre} de \"{c.nombre}\"?\n"
                    "Se perderá su historia y habilidades en esa categoría.",
                    ROSA, lambda: quitar_de(c)
                ))
                acciones.add_widget(editar)
                acciones.add_widget(quitar)
                tarjeta.add_widget(acciones)
                lista.add_widget(tarjeta)
            scroll.add_widget(lista)
            zona.add_widget(scroll)

        acciones_perfil = BoxLayout(
            orientation="horizontal", spacing=dp(10),
            size_hint_y=None, height=dp(48)
        )
        asignar = self.boton("ASIGNAR A CATEGORÍA", CIAN, dp(48))
        asignar.bind(on_release=lambda *_: self.ventana_asignar(
            personaje=personaje, al_terminar=pintar
        ))
        eliminar = self.boton("ELIMINAR", ROSA, dp(48))
        eliminar.size_hint_x = None
        eliminar.width = dp(96) if MOVIL else dp(120)
        acciones_perfil.add_widget(asignar)
        acciones_perfil.add_widget(eliminar)
        contenido.add_widget(acciones_perfil)
        pintar()

        ventana = self.abrir_ventana(
            "PERFIL DEL PERSONAJE", contenido, ancho=0.66, alto=0.90,
            borde=color, subtitulo="FICHA DE IDENTIDAD"
        )
        if al_cerrar:
            ventana.bind(on_dismiss=lambda *_: al_cerrar())

        def eliminar_personaje():
            self.sistema.eliminar_personaje(personaje.id)
            self.actualizar_estadisticas()
            ventana.dismiss()

        eliminar.bind(on_release=lambda *_: self.confirmar(
            "ELIMINAR PERSONAJE",
            f"¿Eliminar a {personaje.nombre} {personaje.apellido}?\n"
            "Se borrará de la base de datos y de todas sus categorías.\n"
            "Esta acción no se puede deshacer.",
            ROSA, eliminar_personaje
        ))

    def ventana_editar_trasfondo(self, personaje, categoria, al_guardar=None):
        trasfondo = categoria.obtener_trasfondo(personaje.id)
        if trasfondo is None:
            self.mostrar_aviso(
                "SIN ASIGNACIÓN",
                "Este personaje ya no pertenece a esa categoría.", AMBAR
            )
            return
        contenido = BoxLayout(
            orientation="vertical", spacing=dp(6),
            padding=[dp(22), dp(14), dp(22), dp(18)]
        )
        contenido.add_widget(etiqueta(
            f"{personaje.nombre} {personaje.apellido}  /  {categoria.nombre}",
            11, GRIS, halign="left", shorten=True,
            size_hint_y=None, height=dp(24)
        ))
        contenido.add_widget(etiqueta(
            "HISTORIA", 9, CIAN, True, mono=True, halign="left",
            size_hint_y=None, height=dp(20)
        ))
        campo_historia = CampoNexus(
            "Escribe la historia...", alto=dp(110), multilinea=True
        )
        campo_historia.text = trasfondo.historia
        contenido.add_widget(campo_historia)
        contenido.add_widget(etiqueta(
            "HABILIDADES", 9, CIAN, True, mono=True, halign="left",
            size_hint_y=None, height=dp(20)
        ))
        campo_habilidades = CampoNexus(
            "Poderes, habilidades, rasgos...", alto=dp(80), multilinea=True
        )
        campo_habilidades.text = trasfondo.habilidades
        contenido.add_widget(campo_habilidades)
        contenido.add_widget(Widget())
        guardar = self.boton("GUARDAR CAMBIOS", AZUL, dp(50))
        contenido.add_widget(guardar)

        ventana = self.abrir_ventana(
            "EDITAR TRASFONDO", contenido, ancho=0.52, alto=0.78,
            borde=AZUL, subtitulo=categoria.nombre.upper()
        )

        def guardar_cambios(*_):
            ok = self.sistema.modificar_trasfondo(
                personaje.id, categoria.id,
                historia=campo_historia.text.strip(),
                habilidades=campo_habilidades.text.strip()
            )
            if not ok:
                self.mostrar_aviso(
                    "NO SE PUDO GUARDAR",
                    "No se encontró la asignación de este personaje.", ROSA
                )
                return
            ventana.dismiss()
            if al_guardar:
                al_guardar()
        guardar.bind(on_release=guardar_cambios)

    # --------------------------------------------------------
    # CATEGORÍAS
    # --------------------------------------------------------

    def fila_categoria(self, categoria, al_cerrar=None):
        color = color_de(categoria.id)
        cantidad = len(categoria.perfiles)
        fila = PanelNeon(
            color=PANEL_2, borde=mezcla(color, 0.75, 0.85), radio=13,
            resplandor=0.3, orientation="horizontal",
            padding=[dp(14), dp(9), dp(14), dp(9)],
            spacing=dp(10) if MOVIL else dp(14),
            size_hint_y=None, height=dp(68)
        )
        fila.add_widget(Avatar(
            categoria.nombre[:1].upper(), color, 15,
            size_hint=(None, 1), width=dp(44) if MOVIL else dp(50)
        ))
        info = BoxLayout(orientation="vertical", spacing=dp(2))
        info.add_widget(etiqueta(
            categoria.nombre, 14, BLANCO, True, halign="left", shorten=True
        ))
        info.add_widget(etiqueta(
            f"{cantidad:02d} PERSONAJE(S)", 9, GRIS, mono=True,
            halign="left", shorten=True
        ))
        fila.add_widget(info)
        abrir = self.boton("ABRIR", color, dp(38))
        abrir.size_hint_x = None
        abrir.width = dp(72) if MOVIL else dp(88)
        abrir.pos_hint = {"center_y": 0.5}
        abrir.bind(on_release=lambda _, c=categoria:
                   self.ventana_categoria(c, al_cerrar))
        fila.add_widget(abrir)
        return fila

    def ventana_categorias(self):
        contenido = BoxLayout(
            orientation="vertical", spacing=dp(10),
            padding=[dp(20), dp(14), dp(20), dp(18)]
        )
        contenido.add_widget(etiqueta(
            "NUEVA CATEGORÍA", 9, CIAN, True, mono=True, halign="left",
            size_hint_y=None, height=dp(20)
        ))
        fila_nueva = BoxLayout(
            orientation="horizontal", spacing=dp(10),
            size_hint_y=None, height=dp(48)
        )
        campo = CampoNexus("Ej: MHA, Universo Marvel...")
        crear = self.boton("CREAR", CIAN, dp(48))
        crear.size_hint_x = None
        crear.width = dp(92)
        fila_nueva.add_widget(campo)
        fila_nueva.add_widget(crear)
        contenido.add_widget(fila_nueva)

        resumen = etiqueta(
            "", 10, CIAN, True, mono=True, halign="left",
            size_hint_y=None, height=dp(24)
        )
        contenido.add_widget(resumen)
        scroll = scroll_nexus(CIAN)
        lista = GridLayout(
            cols=1, spacing=dp(10), size_hint_y=None, padding=[0, 0, dp(8), 0]
        )
        lista.bind(minimum_height=lista.setter("height"))
        scroll.add_widget(lista)
        contenido.add_widget(scroll)

        def pintar():
            lista.clear_widgets()
            categorias = sorted(
                self.sistema.categorias.values(),
                key=lambda c: c.nombre.lower()
            )
            resumen.text = f"{len(categorias):02d} CATEGORÍA(S)"
            if not categorias:
                lista.add_widget(etiqueta(
                    "Todavía no hay categorías.\n"
                    "Escribe un nombre arriba y pulsa CREAR.",
                    11, GRIS, halign="center", size_hint_y=None, height=dp(70)
                ))
            for categoria in categorias:
                lista.add_widget(self.fila_categoria(categoria, al_cerrar=pintar))

        def crear_categoria(*_):
            nombre = campo.text.strip()
            if not nombre:
                self.mostrar_aviso(
                    "NOMBRE VACÍO", "Escribe un nombre para la categoría.",
                    AMBAR
                )
                return
            if any(c.nombre.lower() == nombre.lower()
                   for c in self.sistema.categorias.values()):
                self.mostrar_aviso(
                    "CATEGORÍA REPETIDA",
                    f"Ya existe una categoría llamada \"{nombre}\".", AMBAR
                )
                return
            try:
                self.sistema.crear_categoria(nombre)
            except Exception as error:
                self.mostrar_aviso("ERROR AL CREAR", str(error), ROSA)
                return
            campo.text = ""
            self.actualizar_estadisticas()
            pintar()

        campo.bind(on_text_validate=crear_categoria)
        crear.bind(on_release=crear_categoria)
        pintar()
        self.abrir_ventana(
            "CATEGORÍAS", contenido, ancho=0.62, alto=0.88,
            borde=CIAN, subtitulo="GRUPOS Y UNIVERSOS"
        )

    def fila_miembro(self, personaje, trasfondo, al_cerrar=None):
        color = color_de(personaje.id)
        fila = PanelNeon(
            color=PANEL_2, borde=mezcla(color, 0.75, 0.85), radio=13,
            resplandor=0.3, orientation="horizontal",
            padding=[dp(14), dp(9), dp(14), dp(9)],
            spacing=dp(10) if MOVIL else dp(14),
            size_hint_y=None, height=dp(70)
        )
        fila.add_widget(Avatar(
            iniciales(personaje), color, 14,
            size_hint=(None, 1), width=dp(44) if MOVIL else dp(50)
        ))
        info = BoxLayout(orientation="vertical", spacing=dp(2))
        info.add_widget(etiqueta(
            f"{personaje.nombre} {personaje.apellido}", 14, BLANCO, True,
            halign="left", shorten=True
        ))
        habilidades = (trasfondo.habilidades or "Sin habilidades").replace("\n", " ")
        info.add_widget(etiqueta(
            habilidades, 9, GRIS, mono=True, halign="left", shorten=True
        ))
        fila.add_widget(info)
        ver = self.boton("VER", color, dp(38))
        ver.size_hint_x = None
        ver.width = dp(64) if MOVIL else dp(88)
        ver.pos_hint = {"center_y": 0.5}
        ver.bind(on_release=lambda _, p=personaje:
                 self.mostrar_detalle_personaje(p, al_cerrar))
        fila.add_widget(ver)
        return fila

    def ventana_categoria(self, categoria, al_cerrar=None):
        color = color_de(categoria.id)
        contenido = BoxLayout(
            orientation="vertical", spacing=dp(10),
            padding=[dp(20), dp(14), dp(20), dp(18)]
        )
        resumen = etiqueta(
            "", 10, color, True, mono=True, halign="left",
            size_hint_y=None, height=dp(22)
        )
        contenido.add_widget(resumen)
        scroll = scroll_nexus(color)
        lista = GridLayout(
            cols=1, spacing=dp(10), size_hint_y=None, padding=[0, 0, dp(8), 0]
        )
        lista.bind(minimum_height=lista.setter("height"))
        scroll.add_widget(lista)
        contenido.add_widget(scroll)

        def pintar():
            lista.clear_widgets()
            miembros = []
            for id_personaje, trasfondo in categoria.perfiles.items():
                personaje = self.sistema.buscar_personaje(id_personaje)
                if personaje is not None:
                    miembros.append((personaje, trasfondo))
            miembros.sort(key=lambda m: (
                m[0].nombre.lower(), m[0].apellido.lower()
            ))
            resumen.text = f"{len(miembros):02d} MIEMBRO(S)"
            if not miembros:
                lista.add_widget(etiqueta(
                    "Esta categoría todavía no tiene personajes.\n"
                    "Pulsa ASIGNAR PERSONAJE para añadir el primero.",
                    11, GRIS, halign="center", size_hint_y=None, height=dp(70)
                ))
            for personaje, trasfondo in miembros:
                lista.add_widget(self.fila_miembro(personaje, trasfondo, pintar))

        acciones = BoxLayout(
            orientation="horizontal", spacing=dp(10),
            size_hint_y=None, height=dp(48)
        )
        asignar = self.boton("ASIGNAR PERSONAJE", CIAN, dp(48))
        eliminar = self.boton("ELIMINAR", ROSA, dp(48))
        eliminar.size_hint_x = None
        eliminar.width = dp(96) if MOVIL else dp(120)
        acciones.add_widget(asignar)
        acciones.add_widget(eliminar)
        contenido.add_widget(acciones)

        pintar()
        ventana = self.abrir_ventana(
            categoria.nombre.upper(), contenido, ancho=0.62, alto=0.88,
            borde=color, subtitulo="CATEGORÍA"
        )
        if al_cerrar:
            ventana.bind(on_dismiss=lambda *_: al_cerrar())

        def eliminar_categoria():
            self.sistema.eliminar_categoria(categoria.id)
            self.actualizar_estadisticas()
            ventana.dismiss()

        asignar.bind(on_release=lambda *_: self.ventana_asignar(
            categoria=categoria, al_terminar=pintar
        ))
        eliminar.bind(on_release=lambda *_: self.confirmar(
            "ELIMINAR CATEGORÍA",
            f"¿Eliminar la categoría \"{categoria.nombre}\"?\n"
            "Los personajes NO se borran, pero se perderá su historia\n"
            "y habilidades dentro de esta categoría.",
            ROSA, eliminar_categoria
        ))

    # --------------------------------------------------------
    # ASIGNAR PERSONAJE A CATEGORÍA (con historia y habilidades)
    # --------------------------------------------------------

    def confirmar(self, titulo, mensaje, color, al_confirmar):
        contenido = BoxLayout(
            orientation="vertical", padding=dp(22), spacing=dp(16)
        )
        contenido.add_widget(etiqueta(
            mensaje, 12, BLANCO, halign="center", valign="middle"
        ))
        fila = BoxLayout(
            orientation="horizontal", spacing=dp(12),
            size_hint_y=None, height=dp(46)
        )
        cancelar = self.boton("CANCELAR", GRIS, dp(46))
        aceptar = self.boton("CONFIRMAR", color, dp(46))
        fila.add_widget(cancelar)
        fila.add_widget(aceptar)
        contenido.add_widget(fila)
        ventana = self.abrir_ventana(
            titulo, contenido, ancho=0.52, alto=0.46, borde=color
        )
        cancelar.bind(on_release=lambda *_: ventana.dismiss())

        def confirmar_accion(*_):
            ventana.dismiss()
            al_confirmar()
        aceptar.bind(on_release=confirmar_accion)

    def fila_elegir(self, titulo, detalle, color, inicial, al_elegir):
        fila = PanelNeon(
            color=PANEL_2, borde=mezcla(color, 0.75, 0.85), radio=13,
            resplandor=0.3, orientation="horizontal",
            padding=[dp(14), dp(8), dp(14), dp(8)],
            spacing=dp(10) if MOVIL else dp(14),
            size_hint_y=None, height=dp(62)
        )
        fila.add_widget(Avatar(
            inicial, color, 13, size_hint=(None, 1),
            width=dp(42) if MOVIL else dp(46)
        ))
        info = BoxLayout(orientation="vertical", spacing=dp(2))
        info.add_widget(etiqueta(
            titulo, 13, BLANCO, True, halign="left", shorten=True
        ))
        info.add_widget(etiqueta(
            detalle, 9, GRIS, mono=True, halign="left", shorten=True
        ))
        fila.add_widget(info)
        elegir = self.boton("ELEGIR", color, dp(36))
        elegir.size_hint_x = None
        elegir.width = dp(72) if MOVIL else dp(86)
        elegir.pos_hint = {"center_y": 0.5}
        elegir.bind(on_release=lambda *_: al_elegir())
        fila.add_widget(elegir)
        return fila

    def elegir_personaje(self, al_elegir):
        contenido = BoxLayout(
            orientation="vertical", spacing=dp(10),
            padding=[dp(20), dp(14), dp(20), dp(18)]
        )
        campo = CampoNexus("Filtrar por nombre...")
        contenido.add_widget(campo)
        scroll = scroll_nexus(AZUL)
        lista = GridLayout(
            cols=1, spacing=dp(8), size_hint_y=None, padding=[0, 0, dp(8), 0]
        )
        lista.bind(minimum_height=lista.setter("height"))
        scroll.add_widget(lista)
        contenido.add_widget(scroll)
        ref = {}

        def pintar(texto=""):
            lista.clear_widgets()
            consulta = texto.strip().lower()
            personajes = sorted(
                self.sistema.personajes.values(),
                key=lambda p: (p.nombre.lower(), p.apellido.lower())
            )
            hay = False
            for personaje in personajes:
                completo = f"{personaje.nombre} {personaje.apellido}".lower()
                if consulta and consulta not in completo:
                    continue
                hay = True
                lista.add_widget(self.fila_elegir(
                    f"{personaje.nombre} {personaje.apellido}",
                    f"ID {str(personaje.id)[:8]}",
                    color_de(personaje.id), iniciales(personaje),
                    lambda p=personaje: elegir(p)
                ))
            if not hay:
                lista.add_widget(etiqueta(
                    "Sin coincidencias.", 11, GRIS,
                    size_hint_y=None, height=dp(50)
                ))

        def elegir(personaje):
            ref["v"].dismiss()
            al_elegir(personaje)

        campo.bind(text=lambda _, texto: pintar(texto))
        pintar()
        ref["v"] = self.abrir_ventana(
            "ELEGIR PERSONAJE", contenido, ancho=0.56, alto=0.84,
            borde=AZUL, subtitulo="SELECCIÓN"
        )

    def elegir_categoria(self, al_elegir):
        contenido = BoxLayout(
            orientation="vertical", spacing=dp(10),
            padding=[dp(20), dp(14), dp(20), dp(18)]
        )
        scroll = scroll_nexus(CIAN)
        lista = GridLayout(
            cols=1, spacing=dp(8), size_hint_y=None, padding=[0, 0, dp(8), 0]
        )
        lista.bind(minimum_height=lista.setter("height"))
        ref = {}

        def elegir(categoria):
            ref["v"].dismiss()
            al_elegir(categoria)

        for categoria in sorted(
            self.sistema.categorias.values(), key=lambda c: c.nombre.lower()
        ):
            lista.add_widget(self.fila_elegir(
                categoria.nombre,
                f"{len(categoria.perfiles):02d} PERSONAJE(S)",
                color_de(categoria.id), categoria.nombre[:1].upper(),
                lambda c=categoria: elegir(c)
            ))
        scroll.add_widget(lista)
        contenido.add_widget(scroll)
        ref["v"] = self.abrir_ventana(
            "ELEGIR CATEGORÍA", contenido, ancho=0.56, alto=0.84,
            borde=CIAN, subtitulo="SELECCIÓN"
        )

    def ventana_asignar(self, personaje=None, categoria=None, al_terminar=None):
        if not self.sistema.personajes:
            self.mostrar_aviso(
                "SIN PERSONAJES",
                "Primero crea al menos un personaje\ncon el botón CREAR PERSONAJE.",
                AMBAR
            )
            return
        if not self.sistema.categorias:
            self.mostrar_aviso(
                "SIN CATEGORÍAS",
                "Primero crea una categoría\ncon el botón CATEGORÍAS.", AMBAR
            )
            return

        estado = {"p": personaje, "c": categoria}
        contenido = BoxLayout(
            orientation="vertical", spacing=dp(10),
            padding=[dp(20), dp(12), dp(20), dp(16)]
        )
        scroll = scroll_nexus(CIAN)
        grid = GridLayout(
            cols=1, spacing=dp(8), size_hint_y=None, padding=[0, 0, dp(8), 0]
        )
        grid.bind(minimum_height=grid.setter("height"))

        def rotulo(texto):
            return etiqueta(
                texto, 9, CIAN, True, mono=True, halign="left",
                size_hint_y=None, height=dp(20)
            )

        grid.add_widget(rotulo("01  /  PERSONAJE"))
        sel_personaje = self.boton("", AZUL, dp(50))
        sel_personaje.shorten = True
        grid.add_widget(sel_personaje)
        grid.add_widget(rotulo("02  /  CATEGORÍA"))
        sel_categoria = self.boton("", MORADO, dp(50))
        sel_categoria.shorten = True
        grid.add_widget(sel_categoria)
        grid.add_widget(rotulo("03  /  HISTORIA EN ESTA CATEGORÍA"))
        campo_historia = CampoNexus(
            "Escribe la historia de este personaje en la categoría...",
            alto=dp(110), multilinea=True
        )
        grid.add_widget(campo_historia)
        grid.add_widget(rotulo("04  /  HABILIDADES"))
        campo_habilidades = CampoNexus(
            "Poderes, habilidades, rasgos...", alto=dp(80), multilinea=True
        )
        grid.add_widget(campo_habilidades)
        scroll.add_widget(grid)
        contenido.add_widget(scroll)
        asignar = self.boton("ASIGNAR PERSONAJE", CIAN, dp(50))
        contenido.add_widget(asignar)

        def refrescar():
            p, c = estado["p"], estado["c"]
            sel_personaje.text = (
                f"{p.nombre} {p.apellido}" if p else "ELEGIR PERSONAJE  >"
            )
            sel_categoria.text = c.nombre if c else "ELEGIR CATEGORÍA  >"

        def fijar_personaje(p):
            estado["p"] = p
            refrescar()

        def fijar_categoria(c):
            estado["c"] = c
            refrescar()

        sel_personaje.bind(on_release=lambda *_:
                           self.elegir_personaje(fijar_personaje))
        sel_categoria.bind(on_release=lambda *_:
                           self.elegir_categoria(fijar_categoria))
        refrescar()

        ventana = self.abrir_ventana(
            "ASIGNAR A CATEGORÍA", contenido, ancho=0.56, alto=0.90,
            borde=CIAN, subtitulo="PERSONAJE  +  CATEGORÍA  +  TRASFONDO"
        )

        def confirmar_asignacion(*_):
            p, c = estado["p"], estado["c"]
            if p is None or c is None:
                self.mostrar_aviso(
                    "FALTAN DATOS",
                    "Elige un personaje y una categoría\nantes de asignar.",
                    AMBAR
                )
                return
            try:
                ok = self.sistema.asignar_personaje(
                    p.id, c.id,
                    campo_historia.text.strip(),
                    campo_habilidades.text.strip()
                )
            except Exception as error:
                self.mostrar_aviso("ERROR AL ASIGNAR", str(error), ROSA)
                return
            if not ok:
                self.mostrar_aviso(
                    "YA ASIGNADO",
                    f"{p.nombre} ya pertenece a \"{c.nombre}\".\n"
                    "Puedes editar su historia desde su perfil.", AMBAR
                )
                return
            self.actualizar_estadisticas()
            ventana.dismiss()
            if al_terminar:
                al_terminar()
            self.mostrar_aviso(
                "ASIGNACIÓN COMPLETADA",
                f"{p.nombre} {p.apellido}\nahora forma parte de \"{c.nombre}\".",
                VERDE
            )
        asignar.bind(on_release=confirmar_asignacion)

    # --------------------------------------------------------
    # BUSCAR
    # --------------------------------------------------------

    def ventana_buscar(self):
        contenido = BoxLayout(
            orientation="vertical", spacing=dp(10),
            padding=[dp(20), dp(14), dp(20), dp(18)]
        )
        campo = CampoNexus("Escribe nombre, apellido o ID...")
        contenido.add_widget(campo)
        estado = etiqueta(
            "ESPERANDO CONSULTA", 9, GRIS, True, mono=True, halign="left",
            size_hint_y=None, height=dp(20)
        )
        contenido.add_widget(estado)

        scroll = scroll_nexus(VERDE)
        resultados = GridLayout(
            cols=1, spacing=dp(10), size_hint_y=None, padding=[0, 0, dp(8), 0]
        )
        resultados.bind(minimum_height=resultados.setter("height"))
        scroll.add_widget(resultados)
        contenido.add_widget(scroll)

        def actualizar(texto):
            resultados.clear_widgets()
            consulta = texto.strip().lower()
            if not consulta:
                estado.text = "ESPERANDO CONSULTA"
                estado.color = GRIS
                return
            encontrados = []
            for personaje in self.sistema.personajes.values():
                completo = f"{personaje.nombre} {personaje.apellido}".lower()
                if consulta in completo or consulta in str(personaje.id).lower():
                    encontrados.append(personaje)

            if not encontrados:
                estado.text = "SIN COINCIDENCIAS"
                estado.color = AMBAR
                resultados.add_widget(etiqueta(
                    "No se encontraron coincidencias.",
                    11, GRIS, size_hint_y=None, height=dp(50)
                ))
                return
            estado.text = f"{len(encontrados):02d} RESULTADO(S)"
            estado.color = VERDE
            for personaje in encontrados:
                resultados.add_widget(self.fila_personaje(
                    personaje, al_cerrar=lambda: actualizar(campo.text)
                ))

        campo.bind(text=lambda _, texto: actualizar(texto))
        self.abrir_ventana(
            "BUSCAR PERSONAJES", contenido, ancho=0.62, alto=0.88,
            borde=VERDE, subtitulo="BÚSQUEDA EN VIVO"
        )
        Clock.schedule_once(lambda dt: setattr(campo, "focus", True), 0.35)

    # --------------------------------------------------------
    # DATOS
    # --------------------------------------------------------

    def ventana_datos(self):
        categorias = list(self.sistema.categorias.values())
        total_personajes = len(self.sistema.personajes)
        total_categorias = len(categorias)
        total_asignaciones = sum(len(c.perfiles) for c in categorias)

        contenido = BoxLayout(
            orientation="vertical", spacing=dp(12),
            padding=[dp(22), dp(16), dp(22), dp(18)]
        )

        fila = BoxLayout(
            orientation="horizontal", spacing=dp(10),
            size_hint_y=None, height=dp(92)
        )
        for titulo, valor, color in (
            ("PERSONAJES", total_personajes, CIAN),
            ("CATEGORÍAS", total_categorias, MORADO),
            ("ASIGNACIONES", total_asignaciones, VERDE),
        ):
            tarjeta = TarjetaEstadistica(titulo, color)
            tarjeta.contador.valor = valor
            fila.add_widget(tarjeta)
        contenido.add_widget(fila)

        contenido.add_widget(etiqueta(
            "PERSONAJES POR CATEGORÍA", 10, CIAN, True, mono=True,
            halign="left", size_hint_y=None, height=dp(24)
        ))

        scroll = scroll_nexus(ROSA)
        lista = GridLayout(
            cols=1, spacing=dp(10), size_hint_y=None, padding=[0, 0, dp(8), 0]
        )
        lista.bind(minimum_height=lista.setter("height"))
        if not categorias:
            lista.add_widget(etiqueta(
                "Todavía no hay categorías creadas.", 11, GRIS,
                size_hint_y=None, height=dp(40)
            ))
        maximo = max([len(c.perfiles) for c in categorias] or [1]) or 1
        paleta = (AZUL, MORADO, VERDE, ROSA, CIAN)
        barras = []
        for i, categoria in enumerate(categorias):
            color = paleta[i % len(paleta)]
            cantidad = len(categoria.perfiles)
            bloque = BoxLayout(
                orientation="vertical", spacing=dp(4),
                size_hint_y=None, height=dp(40)
            )
            cabecera = BoxLayout(
                orientation="horizontal", size_hint_y=None, height=dp(20)
            )
            cabecera.add_widget(etiqueta(
                categoria.nombre, 11, BLANCO, True, halign="left",
                shorten=True
            ))
            cabecera.add_widget(etiqueta(
                f"{cantidad:02d}", 11, color, True, mono=True,
                halign="right", size_hint_x=None, width=dp(40)
            ))
            bloque.add_widget(cabecera)
            barra = BarraProgreso(
                color=color, size_hint_y=None, height=dp(8)
            )
            barras.append((barra, cantidad / maximo))
            bloque.add_widget(barra)
            lista.add_widget(bloque)
        scroll.add_widget(lista)
        contenido.add_widget(scroll)

        pie = BoxLayout(
            orientation="horizontal", spacing=dp(8),
            size_hint_y=None, height=dp(22)
        )
        pie.add_widget(IndicadorEstado(size_hint=(None, 1), width=dp(18)))
        pie.add_widget(etiqueta(
            "ALMACENAMIENTO LOCAL ACTIVO  /  nexus_datos.json",
            9, VERDE, True, mono=True, halign="left"
        ))
        contenido.add_widget(pie)

        self.abrir_ventana(
            "DATOS DE NEXUS", contenido, ancho=0.60, alto=0.88,
            borde=ROSA, subtitulo="RESUMEN DEL SISTEMA"
        )
        for barra, valor in barras:
            barra.animar_a(valor)


# ============================================================
# APLICACIÓN
# ============================================================

class AplicacionPersonajes(App):
    title = "NEXUS"

    def build(self):
        Window.clearcolor = FONDO
        # En Android la carpeta de la app es de solo lectura: los datos
        # se guardan en el almacenamiento privado de la aplicación.
        if EN_TELEFONO:
            ruta = os.path.join(self.user_data_dir, "nexus_datos.json")
        else:
            ruta = "nexus_datos.json"
        if MOVIL:
            Window.softinput_mode = "below_target"  # el teclado no tapa el campo
        self.sistema = SistemaPersonajes(ruta)
        administrador = ScreenManager(transition=FadeTransition(duration=0.25))
        administrador.add_widget(PantallaPrincipal(
            sistema=self.sistema, name="principal"
        ))
        return administrador


if __name__ == "__main__":
    AplicacionPersonajes().run()
