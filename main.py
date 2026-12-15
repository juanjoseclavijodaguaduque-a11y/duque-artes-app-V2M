import json
import os
import re
import threading
import unicodedata
from datetime import datetime
import flet as ft

try:
    import winsound
except Exception:
    winsound = None

Icons = getattr(ft, "Icons", getattr(ft, "icons", None))
ImageFit = getattr(ft, "BoxFit", getattr(ft, "ImageFit", None))

CARPETA_DATOS = os.getenv("FLET_APP_STORAGE_DATA", ".")
os.makedirs(CARPETA_DATOS, exist_ok=True)
ARCHIVO_DATOS = os.path.join(CARPETA_DATOS, "duque_artes_final.json")
RUTA_LOGO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo.png")

TEMAS_MODO = {
    "Catalogo": {
        "fondo": "#F3EBF9",
        "tarjeta": "#FFFFFF",
        "borde": "#D9C4EC",
        "acento": "#6A1B9A",
        "acento_oscuro": "#4A148C",
        "chip_bg": "#E6D3F5",
    },
    "Personalizado": {
        "fondo": "#F6EAF8",
        "tarjeta": "#FFFFFF",
        "borde": "#E2C4E8",
        "acento": "#8E24AA",
        "acento_oscuro": "#5C1370",
        "chip_bg": "#EDD3F2",
    },
    "Restauracion": {
        "fondo": "#EFEBF7",
        "tarjeta": "#FFFFFF",
        "borde": "#D8CFEB",
        "acento": "#5C4985",
        "acento_oscuro": "#3E2F5E",
        "chip_bg": "#E2DAF0",
    },
}

TEMAS_PESTANA = {
    1: {  # Catálogo (Malva / Orquídea suave)
        "fondo": "#F5ECF7",
        "tarjeta": "#FFFFFF",
        "borde": "#E1CBE6",
        "acento": "#7B1FA2",
        "acento_oscuro": "#4A148C",
        "chip_bg": "#EAD4F0",
    },
    2: {  # Finanzas (Violeta / Índigo suave)
        "fondo": "#EEEBFA",
        "tarjeta": "#FFFFFF",
        "borde": "#D2CBF0",
        "acento": "#512DA8",
        "acento_oscuro": "#311B92",
        "chip_bg": "#DFD8F7",
    },
    3: {  # Insumos (Lavanda suave minimalista)
        "fondo": "#EFEBF7",
        "tarjeta": "#FFFFFF",
        "borde": "#D8CFEB",
        "acento": "#5C4985",
        "acento_oscuro": "#3E2F5E",
        "chip_bg": "#E2DAF0",
    },
}

TEXTO_PRINCIPAL = "#23192D"
TEXTO_SUAVE = "#655A70"
CORAL_ALERTA = "#B84A39"
CORAL_BG = "#FCECE9"

DIAS_ES = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
MESES_ES = [
    "enero", "febrero", "marzo", "abril", "mayo", "junio",
    "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"
]

# =========================================================
# BASE DE CONOCIMIENTO COMPLETA DE DUQUE ARTES (SIN LÍMITES)
# =========================================================
BASE_CONOCIMIENTO = [
    {
        "categoria": "Visión General",
        "titulo": "¿Qué es esta aplicación y cómo se conecta todo?",
        "tags": "que es aplicacion app para que sirve funciona inicio resumen conexion modulos pestanas",
        "respuesta": (
            "Es el sistema integral de gestión de Duque Artes diseñado para no perder dinero al cotizar ni olvidar cuentas. "
            "Todo está conectado entre sí:\n"
            "1. Lo que guardas en 'Insumos' aparece automáticamente en el menú de materiales de 'Cotizar'.\n"
            "2. Lo que armas en 'Cotizar' lo puedes guardar en 'Catálogo' para reutilizarlo con un toque.\n"
            "3. Cada vez que tocas 'Registrar Venta' en Cotizar, la venta sube sola a 'Finanzas' y separa automáticamente tu porcentaje de ahorro."
        ),
    },
    {
        "categoria": "Cotizador",
        "titulo": "¿Cómo cotizar una pieza paso a paso?",
        "tags": "cotizar calcular precio cuanto cobrar pieza paso a paso encargo trabajo",
        "respuesta": (
            "1. Elige arriba el tipo de trabajo (Catálogo, Personalizado o Restauración).\n"
            "2. Escribe el nombre del producto o encargo (ej. 'Virgen del Carmen 40cm').\n"
            "3. Selecciona cada material del menú desplegable, pon la cantidad usada (en ml, gr, cm o und) y toca el botón '+'.\n"
            "4. Si usaste algo que no está en la lista, escríbelo en la fila de 'Otro material no listado', pon su costo y toca '+'.\n"
            "5. Ajusta tus Horas de trabajo, el Valor de tu hora y el Margen (%). El precio final al cliente se calcula solo abajo."
        ),
    },
    {
        "categoria": "Cotizador",
        "titulo": "Diferencia entre Catálogo (Morado), Personalizado (Amatista) y Restauración (Ciruela)",
        "tags": "catalogo personalizado restauracion morado amatista ciruela colores modos diferencia recargo porcentaje",
        "respuesta": (
            "Cada modo cambia el tono morado de toda la pantalla para que sepas qué tarifa estás aplicando:\n"
            "• Catálogo (Morado Clásico): Para productos estándar del taller (pañaleras, cajas, cuadros repetibles). Cobra materiales + 10% desgaste + horas normales + margen.\n"
            "• Personalizado (Amatista +20%): Para pedidos únicos con nombres, fechas o diseños creados desde cero. Suma un 20% extra sobre el costo base por exclusividad y diseño.\n"
            "• Restauración (Ciruela +35% en tu hora): Para reparar Sagradas Familias o piezas delicadas. Multiplica el valor de tu hora por 1.35 porque cobras precisión y técnica artística."
        ),
    },
    {
        "categoria": "Cotizador",
        "titulo": "¿Qué es el 'Margen (%)' y en qué se diferencia de 'Tu hora ($)'?",
        "tags": "margen porcentaje ganancia utilidad tu hora sueldo mano de obra diferencia",
        "respuesta": (
            "Son dos pagos distintos y ambos te pertenecen:\n"
            "• Tu hora ($): Es tu sueldo como artista por el tiempo físico que pasas pintando, lijando o restaurando.\n"
            "• Margen (%): Es la ganancia neta de la empresa Duque Artes por encima de los costos. Sirve para comprar nuevos insumos, moldes, publicidad o reinvertir sin tocar tu sueldo."
        ),
    },
    {
        "categoria": "Cotizador",
        "titulo": "¿Qué significa 'Materiales + desgaste taller' (10% indirecto)?",
        "tags": "desgaste taller indirectos 10% agua luz pinceles servilletas solvente",
        "respuesta": (
            "Al sumar tus materiales, la app agrega automáticamente un 10% adicional de costos indirectos. "
            "Eso cubre el desgaste de pinceles, agua, energía, estopas, cinta de enmascarar y limpieza que siempre se gastan en el taller aunque no los midas gota por gota."
        ),
    },
    {
        "categoria": "Cotizador",
        "titulo": "¿Cómo agregar un material rápido que no está en mi inventario?",
        "tags": "otro material no listado libre rapido sin guardar inventario",
        "respuesta": (
            "En la pestaña Cotizar, justo debajo del menú desplegable, tienes la fila 'Otro material no listado'. "
            "Escribe ahí el nombre (ej. 'Aplique dorado especial') y en la casilla del lado pon cuánto te costó lo que usaste en esa pieza (ej. 4500), luego toca '+'. "
            "Se suma directo a esa cotización sin ensuciar tu inventario fijo."
        ),
    },
    {
        "categoria": "Catálogo",
        "titulo": "¿Cómo guardar una pieza en el Catálogo y volver a cargarla?",
        "tags": "guardar catalogo receta plantilla cargar cotizador repetir producto",
        "respuesta": (
            "Cuando termines de armar los materiales y horas de un producto en Cotizar, toca el botón blanco 'Guardar en Catálogo'. "
            "Luego, cuando otro cliente te pida esa misma pieza, ve a la pestaña 'Catálogo' y toca 'Cargar en Cotizador': "
            "todos los materiales, horas, modo y margen vuelven a cargarse listos para ajustar o registrar la venta."
        ),
    },
    {
        "categoria": "Catálogo",
        "titulo": "¿Qué pasa si borro un producto del Catálogo?",
        "tags": "borrar eliminar producto catalogo",
        "respuesta": (
            "Tocar el ícono de basura en una tarjeta del Catálogo elimina esa plantilla guardada, pero NO borra tus ventas anteriores ni tus insumos del inventario."
        ),
    },
    {
        "categoria": "Finanzas y Ahorro",
        "titulo": "¿Cómo funciona el Ahorro Automático al registrar una venta?",
        "tags": "ahorro automatico porcentaje venta regla alcancia meta cuanto aparta",
        "respuesta": (
            "Cuando tocas 'Registrar Venta' en Cotizar, la app toma tu ganancia real (tu pago por horas + la ganancia neta del margen) y le aplica tu porcentaje de ahorro configurado (por defecto 20%). "
            "Ese valor se suma solo a tu 'Ahorro acumulado' en Finanzas para que siempre separes plata sin darte cuenta."
        ),
    },
    {
        "categoria": "Finanzas y Ahorro",
        "titulo": "¿Cómo cambiar mi Meta Personal o el porcentaje de ahorro por venta?",
        "tags": "cambiar meta personal porcentaje ahorro regla modificar",
        "respuesta": (
            "Ve a la pestaña 'Finanzas', baja hasta la tarjeta 'Ahorro y meta personal', "
            "cambia el valor en 'Meta personal ($)' o en '% ahorro por venta' (por ejemplo 15, 20 o 30) y toca 'Cambiar Meta Personal'. "
            "La barra de progreso y las próximas cotizaciones se actualizarán al instante."
        ),
    },
    {
        "categoria": "Finanzas y Ahorro",
        "titulo": "¿Cómo anotar un gasto del taller o un gasto personal?",
        "tags": "anotar gasto registrar compra facturas salidas en que se va la plata",
        "respuesta": (
            "Entra a 'Finanzas', ve a la tarjeta 'Anotar un gasto', escribe qué compraste (ej. '3 frascos de acrílico y 2 lijas'), "
            "escribe el monto, elige la categoría (Materiales y Pinturas, Empaques y Envíos, Herramientas y Taller o Gastos Personales) y toca 'Registrar Gasto'. "
            "Las barras de '¿En qué se va la plata?' calcularán automáticamente qué porcentaje gastas en cada rubro."
        ),
    },
    {
        "categoria": "Finanzas y Ahorro",
        "titulo": "¿Qué significa 'Libre' en el resumen de Finanzas?",
        "tags": "libre balance neto vendido gastado diferencia finanzas",
        "respuesta": (
            "En el cuadro superior de Finanzas ves tres cifras:\n"
            "• Vendido: Todo el dinero que ha entrado por ventas registradas.\n"
            "• Gastado: Todo el que has anotado en compras y gastos.\n"
            "• Libre: Es la resta exacta (Vendido menos Gastado), es decir, el dinero real que te queda disponible."
        ),
    },
    {
        "categoria": "Insumos",
        "titulo": "¿Cómo agregar un material nuevo al Banco de Insumos?",
        "tags": "insumos agregar material nuevo frasco precio cantidad ml gr und costo unitario",
        "respuesta": (
            "Ve a la pestaña 'Insumos' (fondo lavanda). Escribe el nombre del material completo tal como lo compras (ej. 'Resina cristal 250g'), "
            "pon cuánto te costó el envase completo, escribe la cantidad que trae (ej. 250) y elige la unidad (ml, gr, cm o und). "
            "Al tocar 'Guardar Nuevo Material', la app divide el precio entre la cantidad para saber cuánto vale 1 solo gramo o mililitro."
        ),
    },
    {
        "categoria": "Insumos",
        "titulo": "¿Por qué la app pide la cantidad total del frasco en Insumos?",
        "tags": "por que cantidad total frasco costo unitario dividir",
        "respuesta": (
            "Porque si compras un galón de laca en $36.000 (1.000 ml) y en una pañalera usas 40 ml, no debes cobrarle el galón entero al cliente ni adivinar al ojo. "
            "La app calcula que cada ml vale $36, así que 40 ml cuestan exactamente $1.440."
        ),
    },
    {
        "categoria": "Autoguardado y Datos",
        "titulo": "¿Se borran mis datos si cierro la aplicación o apago el celular?",
        "tags": "autoguardado borra cerrar ventana apagar celular seguridad datos json",
        "respuesta": (
            "No se borra absolutamente nada. La app tiene doble autoguardado:\n"
            "1. Todas tus ventas, gastos, ahorros, insumos y catálogo se escriben al instante en la memoria interna del dispositivo.\n"
            "2. Incluso si estás cotizando una pieza a medias y cierras la app, el borrador se guarda letra por letra y aparece intacto cuando vuelvas a abrirla."
        ),
    },
    {
        "categoria": "Autoguardado y Datos",
        "titulo": "¿Necesito internet o pagar alguna suscripción para usar esta app?",
        "tags": "internet wifi datos gratis suscripcion vencimiento offline",
        "respuesta": (
            "No necesitas internet, ni cuentas, ni claves, ni suscripciones. Funciona 100% sin conexión en computador y en celular/tablet Android para siempre."
        ),
    },
]


def normalizar_texto(texto):
    texto = texto.lower().strip()
    texto = "".join(
        c for c in unicodedata.normalize("NFD", texto)
        if unicodedata.category(c) != "Mn"
    )
    texto = re.sub(r"[^a-z0-9\s%]", " ", texto)
    return " ".join(texto.split())


STOPWORDS_ES = {
    "el", "la", "los", "las", "un", "una", "unos", "unas", "de", "del", "al",
    "a", "en", "con", "por", "para", "que", "es", "son", "se", "su", "sus",
    "mi", "mis", "tu", "tus", "como", "cual", "cuales", "donde", "cuando",
    "y", "o", "pero", "si", "no", "lo", "le", "les", "me", "te", "nos",
    "hago", "hacer", "sirve", "tiene", "ver", "esto", "eso", "esta", "este",
    "tipo", "mas", "muy", "ya", "hay"
}


def buscar_en_guia(consulta, categoria_filtro="Todas"):
    q_norm = normalizar_texto(consulta)
    palabras = [p for p in q_norm.split() if p not in STOPWORDS_ES and len(p) > 1]
    resultados = []
    for item in BASE_CONOCIMIENTO:
        if categoria_filtro != "Todas" and item["categoria"] != categoria_filtro:
            continue
        if not palabras:
            resultados.append((1, item))
            continue
        titulo_n = normalizar_texto(item["titulo"])
        tags_n = normalizar_texto(item["tags"])
        resp_n = normalizar_texto(item["respuesta"])
        cat_n = normalizar_texto(item["categoria"])
        puntaje = 0
        if q_norm in titulo_n:
            puntaje += 15
        if q_norm in resp_n:
            puntaje += 8
        for pal in palabras:
            raiz = pal[:5] if len(pal) >= 5 else pal
            if pal in titulo_n or raiz in titulo_n:
                puntaje += 6
            if pal in tags_n or raiz in tags_n:
                puntaje += 5
            if pal in cat_n:
                puntaje += 3
            if pal in resp_n or raiz in resp_n:
                puntaje += 2
        if puntaje > 0:
            resultados.append((puntaje, item))
    resultados.sort(key=lambda x: x[0], reverse=True)
    return [r[1] for r in resultados]


def fecha_legible(dt=None):
    ahora = dt or datetime.now()
    dia_sem = DIAS_ES[ahora.weekday()]
    mes = MESES_ES[ahora.month - 1]
    hora = ahora.strftime("%I:%M %p").lstrip("0")
    return f"{dia_sem} {ahora.day} de {mes} de {ahora.year} • {hora}"


def sonar_celebracion(tipo="venta"):
    if winsound is None:
        return

    def _melodia():
        try:
            if tipo == "venta":
                notas = [(587, 85), (784, 85), (988, 105), (1175, 210)]
            elif tipo == "ahorro":
                notas = [(659, 85), (880, 175)]
            else:
                notas = [(523, 75), (659, 110)]
            for freq, dur in notas:
                winsound.Beep(freq, dur)
        except Exception:
            pass

    threading.Thread(target=_melodia, daemon=True).start()


def pad_sym(horizontal=0, vertical=0):
    if hasattr(ft, "Padding") and hasattr(ft.Padding, "symmetric"):
        return ft.Padding.symmetric(horizontal=horizontal, vertical=vertical)
    return ft.padding.symmetric(horizontal=horizontal, vertical=vertical)


def borde_all(width=1, color=None):
    if hasattr(ft, "Border") and hasattr(ft.Border, "all"):
        return ft.Border.all(width, color)
    return ft.border.all(width, color)


def pesos(valor):
    return f"${valor:,.0f}".replace(",", ".")


INSUMOS_INICIALES = [
    {"nombre": "Pintura acrílica al frío (frasco)", "precio": 6500, "cantidad": 60, "unidad": "ml"},
    {"nombre": "Pintura óleo (tubo)", "precio": 18000, "cantidad": 37, "unidad": "ml"},
    {"nombre": "Pintura metalizada / dorado", "precio": 12000, "cantidad": 60, "unidad": "ml"},
    {"nombre": "Laca brillante en spray / galón", "precio": 36000, "cantidad": 1000, "unidad": "ml"},
    {"nombre": "Barniz mate protector", "precio": 28000, "cantidad": 500, "unidad": "ml"},
    {"nombre": "Sellador lijable para madera", "precio": 26000, "cantidad": 1000, "unidad": "ml"},
    {"nombre": "Resina epóxica (gemelos A+B)", "precio": 48000, "cantidad": 500, "unidad": "gr"},
    {"nombre": "Masilla epóxica para restaurar", "precio": 16000, "cantidad": 100, "unidad": "gr"},
    {"nombre": "Estuco plástico / resanador", "precio": 11000, "cantidad": 500, "unidad": "gr"},
    {"nombre": "Porcelanicrón / masa flexible", "precio": 14000, "cantidad": 500, "unidad": "gr"},
    {"nombre": "Base madera MDF (pañalera/caja)", "precio": 15000, "cantidad": 1, "unidad": "und"},
    {"nombre": "Nombre / letra cortada en MDF", "precio": 9000, "cantidad": 1, "unidad": "und"},
    {"nombre": "Figura base en yeso o resina", "precio": 18000, "cantidad": 1, "unidad": "und"},
    {"nombre": "Pegante para madera (Colbón)", "precio": 9500, "cantidad": 250, "unidad": "gr"},
    {"nombre": "Pegante industrial E6000 / silicona", "precio": 15000, "cantidad": 110, "unidad": "ml"},
    {"nombre": "Lija de agua (pliego)", "precio": 2500, "cantidad": 1, "unidad": "und"},
    {"nombre": "Lija esponja / bloque", "precio": 4500, "cantidad": 1, "unidad": "und"},
    {"nombre": "Laminilla pan de oro (hoja)", "precio": 1800, "cantidad": 1, "unidad": "und"},
    {"nombre": "Pincel / desgaste herramientas", "precio": 12000, "cantidad": 10, "unidad": "und"},
    {"nombre": "Thinner / disolvente limpieza", "precio": 9000, "cantidad": 1000, "unidad": "ml"},
    {"nombre": "Caja de cartón para entrega", "precio": 3000, "cantidad": 1, "unidad": "und"},
    {"nombre": "Papel seda / burbuja protección", "precio": 1500, "cantidad": 1, "unidad": "und"},
    {"nombre": "Cinta decorativa / moño", "precio": 8000, "cantidad": 500, "unidad": "cm"},
    {"nombre": "Tarjeta / sticker marca Duque Artes", "precio": 800, "cantidad": 1, "unidad": "und"},
]


def cargar_datos():
    if os.path.exists(ARCHIVO_DATOS):
        with open(ARCHIVO_DATOS, "r", encoding="utf-8") as f:
            data = json.load(f)
            if "borrador_cotizador" not in data:
                data["borrador_cotizador"] = {
                    "pieza": "",
                    "modo": "Catalogo",
                    "horas": "3",
                    "valor_hora": "12000",
                    "margen": "40",
                    "items_pieza": [],
                }
            return data
    insumos = [
        {
            "nombre": item["nombre"],
            "precio": float(item["precio"]),
            "cantidad": float(item["cantidad"]),
            "unidad": item["unidad"],
            "costo_unitario": float(item["precio"]) / float(item["cantidad"]),
        }
        for item in INSUMOS_INICIALES
    ]
    return {
        "insumos": insumos,
        "catalogo": [
            {
                "nombre": "Pañalera madera decorada",
                "modo": "Catalogo",
                "horas": 3.5,
                "margen": 40.0,
                "materiales": [
                    {"nombre": "Base madera MDF (pañalera/caja)", "cantidad": 1, "unidad": "und", "subtotal": 15000.0},
                    {"nombre": "Pintura acrílica al frío (frasco)", "cantidad": 45, "unidad": "ml", "subtotal": 4875.0},
                    {"nombre": "Laca brillante en spray / galón", "cantidad": 40, "unidad": "ml", "subtotal": 1440.0},
                    {"nombre": "Caja de cartón para entrega", "cantidad": 1, "unidad": "und", "subtotal": 3000.0},
                ],
            },
            {
                "nombre": "Restauración Sagrada Familia",
                "modo": "Restauracion",
                "horas": 6.0,
                "margen": 45.0,
                "materiales": [
                    {"nombre": "Masilla epóxica para restaurar", "cantidad": 35, "unidad": "gr", "subtotal": 5600.0},
                    {"nombre": "Pintura acrílica al frío (frasco)", "cantidad": 30, "unidad": "ml", "subtotal": 3250.0},
                    {"nombre": "Pintura metalizada / dorado", "cantidad": 15, "unidad": "ml", "subtotal": 3000.0},
                    {"nombre": "Laca brillante en spray / galón", "cantidad": 35, "unidad": "ml", "subtotal": 1260.0},
                ],
            },
            {
                "nombre": "Nombre infantil personalizado",
                "modo": "Personalizado",
                "horas": 2.5,
                "margen": 40.0,
                "materiales": [
                    {"nombre": "Nombre / letra cortada en MDF", "cantidad": 1, "unidad": "und", "subtotal": 9000.0},
                    {"nombre": "Pintura acrílica al frío (frasco)", "cantidad": 25, "unidad": "ml", "subtotal": 2708.0},
                    {"nombre": "Porcelanicrón / masa flexible", "cantidad": 40, "unidad": "gr", "subtotal": 1120.0},
                ],
            },
        ],
        "gastos": [],
        "ventas": [],
        "ahorro": {
            "meta_nombre": "Ahorro libre Duque Artes",
            "meta_monto": 1000000.0,
            "ahorrado": 0.0,
            "porcentaje_regla": 20.0,
        },
        "borrador_cotizador": {
            "pieza": "",
            "modo": "Catalogo",
            "horas": "3",
            "valor_hora": "12000",
            "margen": "40",
            "items_pieza": [],
        },
    }


def guardar_datos(datos):
    with open(ARCHIVO_DATOS, "w", encoding="utf-8") as f:
        json.dump(datos, f, indent=4, ensure_ascii=False)


def tarjeta(contenido, bg="#FFFFFF", padding=15, borde_color="#E1D5EE"):
    return ft.Container(
        content=contenido,
        bgcolor=bg,
        padding=padding,
        border_radius=18,
        border=borde_all(1, borde_color),
    )


def boton_suave(texto, icono, bg, fg, on_click, expand=False):
    items = []
    if icono:
        items.append(ft.Icon(icono, color=fg, size=18))
    items.append(ft.Text(texto, color=fg, weight=ft.FontWeight.W_600, size=13))
    return ft.Container(
        content=ft.Row(items, alignment=ft.MainAxisAlignment.CENTER, spacing=6),
        bgcolor=bg,
        padding=pad_sym(horizontal=12, vertical=12),
        border_radius=14,
        ink=True,
        expand=expand,
        on_click=on_click,
    )


def campo(label, value="", keyboard=None, width=None, expand=False, on_change=None, prefix_icon=None):
    return ft.TextField(
        label=label,
        value=value,
        keyboard_type=keyboard,
        width=width,
        expand=expand,
        on_change=on_change,
        prefix_icon=prefix_icon,
        text_size=14,
        color=TEXTO_PRINCIPAL,
        bgcolor="#FFFFFF",
        border_color="#D9C4EC",
        focused_border_color="#6A1B9A",
        border_radius=14,
        content_padding=pad_sym(horizontal=14, vertical=11),
    )


def crear_dropdown(label, value=None, options=None, width=None, expand=False, border_color="#D9C4EC"):
    kwargs = {
        "label": label,
        "value": value,
        "options": options if options is not None else [],
        "width": width,
        "expand": expand,
        "border_color": border_color,
        "border_radius": 14,
    }
    try:
        return ft.Dropdown(fill_color="#FFFFFF", filled=True, **kwargs)
    except TypeError:
        try:
            return ft.Dropdown(bgcolor="#FFFFFF", **kwargs)
        except TypeError:
            return ft.Dropdown(**kwargs)


def widget_logo_duque_artes():
    if os.path.exists(RUTA_LOGO):
        fit_val = ImageFit.COVER if ImageFit is not None else None
        return ft.Container(
            width=48,
            height=48,
            border_radius=24,
            clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
            border=borde_all(1.5, "#7B1FA2"),
            content=ft.Image(src=RUTA_LOGO, width=48, height=48, fit=fit_val),
        )
    return ft.Container(
        width=48,
        height=48,
        border_radius=24,
        bgcolor="#F3EBF9",
        border=borde_all(1.5, "#7B1FA2"),
        alignment=ft.Alignment(0, 0) if hasattr(ft, "Alignment") else ft.alignment.center,
        content=ft.Stack(
            controls=[
                ft.Container(
                    top=14,
                    left=4,
                    right=4,
                    height=11,
                    border_radius=6,
                    bgcolor="#DFC5F2",
                ),
                ft.Column(
                    alignment=ft.MainAxisAlignment.CENTER,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=0,
                    controls=[
                        ft.Text("Duque", size=10, weight=ft.FontWeight.BOLD, color="#3B1D54"),
                        ft.Row(
                            alignment=ft.MainAxisAlignment.CENTER,
                            spacing=2,
                            controls=[
                                ft.Icon(Icons.PALETTE_OUTLINED, size=10, color="#6A1B9A"),
                                ft.Text("Artes", size=9, weight=ft.FontWeight.W_600, color="#3B1D54"),
                            ],
                        ),
                    ],
                ),
            ]
        ),
    )


def main(page: ft.Page):
    page.title = "DUQUE ARTES"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 0
    try:
        page.theme = ft.Theme(color_scheme_seed="#6A1B9A")
    except Exception:
        pass
    try:
        page.window.width = 430
        page.window.height = 840
    except Exception:
        pass

    datos = cargar_datos()
    borrador = datos["borrador_cotizador"]

    estado = {
        "pestana": 0,
        "modo": borrador.get("modo", "Catalogo"),
        "items_pieza": list(borrador.get("items_pieza", [])),
        "calculo_actual": None,
        "guia_abierta": False,
        "categoria_guia": "Todas",
    }

    def tema_actual():
        if estado["pestana"] == 0:
            return TEMAS_MODO[estado["modo"]]
        return TEMAS_PESTANA[estado["pestana"]]

    def aplicar_tema_global():
        t = tema_actual()
        page.bgcolor = t["fondo"]
        nav_bar.indicator_color = t["chip_bg"]
        btn_tuerca_top.bgcolor = t["chip_bg"]
        btn_tuerca_top.border = borde_all(1, t["acento"])
        txt_titulo_app.color = t["acento_oscuro"]
        icono_guardado.color = t["acento"]
        icono_tuerca_top.color = t["acento_oscuro"]
        lbl_tuerca_top.color = t["acento_oscuro"]

    def autoguardar_borrador():
        datos["borrador_cotizador"] = {
            "pieza": txt_pieza.value,
            "modo": estado["modo"],
            "horas": txt_horas.value,
            "valor_hora": txt_valor_hora.value,
            "margen": txt_margen.value,
            "items_pieza": list(estado["items_pieza"]),
        }
        guardar_datos(datos)

    # =========================================================
    # CENTRO DE AYUDA, BÚSQUEDA Y DOCUMENTACIÓN (TUERCA ⚙️)
    # =========================================================
    lista_resultados_guia = ft.Column(spacing=8)
    fila_filtros_guia = ft.Row(scroll=ft.ScrollMode.AUTO, spacing=6)
    lbl_contador_guia = ft.Text("", size=11, color=TEXTO_SUAVE, weight=ft.FontWeight.W_600)

    def renderizar_guia(e=None):
        consulta = txt_buscar_guia.value or ""
        cat = estado["categoria_guia"]
        encontrados = buscar_en_guia(consulta, cat)
        lista_resultados_guia.controls.clear()
        if not encontrados:
            encontrados = buscar_en_guia(consulta, "Todas")
        if not encontrados:
            lbl_contador_guia.value = "Mostrando temas principales (no hubo coincidencia exacta):"
            encontrados = BASE_CONOCIMIENTO[:5]
        else:
            lbl_contador_guia.value = f"{len(encontrados)} {'guía encontrada' if len(encontrados) == 1 else 'guías encontradas'}:"

        for art in encontrados:
            lista_resultados_guia.controls.append(
                ft.Container(
                    bgcolor="#F8F4FC",
                    border=borde_all(1, "#E1D5EE"),
                    border_radius=14,
                    padding=12,
                    content=ft.Column(
                        spacing=4,
                        controls=[
                            ft.Container(
                                bgcolor="#E6D3F5",
                                padding=pad_sym(horizontal=8, vertical=3),
                                border_radius=8,
                                content=ft.Text(art["categoria"], size=10, weight=ft.FontWeight.BOLD, color="#4A148C"),
                            ),
                            ft.Text(art["titulo"], size=13, weight=ft.FontWeight.BOLD, color=TEXTO_PRINCIPAL),
                            ft.Text(art["respuesta"], size=12, color=TEXTO_PRINCIPAL, selectable=True),
                        ],
                    ),
                )
            )
        if e is not None:
            page.update()

    def seleccionar_cat_guia(nueva_cat):
        estado["categoria_guia"] = nueva_cat
        dibujar_chips_guia()
        renderizar_guia()
        page.update()

    def dibujar_chips_guia():
        fila_filtros_guia.controls.clear()
        cats = ["Todas", "Visión General", "Cotizador", "Catálogo", "Finanzas y Ahorro", "Insumos", "Autoguardado y Datos"]
        for c in cats:
            activo = estado["categoria_guia"] == c
            fila_filtros_guia.controls.append(
                ft.Container(
                    bgcolor="#6A1B9A" if activo else "#F3EBF9",
                    border=borde_all(1, "#6A1B9A" if activo else "#D9C4EC"),
                    border_radius=12,
                    padding=pad_sym(horizontal=10, vertical=6),
                    ink=True,
                    on_click=lambda e, cat=c: seleccionar_cat_guia(cat),
                    content=ft.Text(
                        c,
                        size=11,
                        weight=ft.FontWeight.W_600,
                        color="#FFFFFF" if activo else "#4A148C",
                    ),
                )
            )

    txt_buscar_guia = campo(
        "Busca aquí: ej. cómo cobrar restauración, margen, ahorro...",
        expand=True,
        on_change=renderizar_guia,
        prefix_icon=Icons.SEARCH_ROUNDED,
    )

    def limpiar_busqueda_guia(e):
        txt_buscar_guia.value = ""
        estado["categoria_guia"] = "Todas"
        dibujar_chips_guia()
        renderizar_guia()
        page.update()

    def alternar_panel_guia(e=None):
        estado["guia_abierta"] = not estado["guia_abierta"]
        panel_guia_completa.visible = estado["guia_abierta"]
        if estado["guia_abierta"]:
            dibujar_chips_guia()
            renderizar_guia()
        page.update()

    panel_guia_completa = ft.Container(
        visible=False,
        bgcolor="#FFFFFF",
        border=borde_all(1.5, "#7B1FA2"),
        border_radius=18,
        padding=14,
        content=ft.Column(
            spacing=8,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Row(
                            spacing=6,
                            controls=[
                                ft.Icon(Icons.SETTINGS_SUGGEST_ROUNDED, size=19, color="#6A1B9A"),
                                ft.Text("Guía Completa y Buscador Duque Artes", size=13, weight=ft.FontWeight.BOLD, color="#4A148C"),
                            ],
                        ),
                        ft.IconButton(
                            icon=Icons.CLOSE,
                            icon_size=18,
                            icon_color=TEXTO_SUAVE,
                            tooltip="Cerrar guía",
                            on_click=alternar_panel_guia,
                        ),
                    ],
                ),
                ft.Row(
                    spacing=6,
                    controls=[
                        txt_buscar_guia,
                        ft.Container(
                            content=ft.Icon(Icons.REFRESH_ROUNDED, color="#4A148C", size=18),
                            bgcolor="#F3EBF9",
                            padding=13,
                            border_radius=14,
                            ink=True,
                            tooltip="Ver todas las guías",
                            on_click=limpiar_busqueda_guia,
                        ),
                    ],
                ),
                fila_filtros_guia,
                lbl_contador_guia,
                ft.Container(
                    height=310,
                    content=ft.Column(
                        scroll=ft.ScrollMode.AUTO,
                        controls=[lista_resultados_guia],
                    ),
                ),
            ],
        ),
    )

    txt_titulo_app = ft.Text("DUQUE ARTES", size=20, weight=ft.FontWeight.BOLD, color="#4A148C")
    icono_guardado = ft.Icon(Icons.CLOUD_DONE_OUTLINED, size=15, color="#6A1B9A", tooltip="Autoguardado activo")
    icono_tuerca_top = ft.Icon(Icons.SETTINGS_OUTLINED, size=17, color="#4A148C")
    lbl_tuerca_top = ft.Text("Guía", size=12, weight=ft.FontWeight.W_600, color="#4A148C")

    btn_tuerca_top = ft.Container(
        bgcolor="#E6D3F5",
        padding=pad_sym(horizontal=12, vertical=8),
        border_radius=14,
        border=borde_all(1, "#6A1B9A"),
        ink=True,
        tooltip="Abrir guía completa y buscador",
        on_click=alternar_panel_guia,
        content=ft.Row(spacing=5, controls=[icono_tuerca_top, lbl_tuerca_top]),
    )

    def encabezado_duque_artes():
        return ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Row(
                    spacing=10,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        widget_logo_duque_artes(),
                        ft.Column(
                            spacing=1,
                            controls=[
                                ft.Row(
                                    spacing=5,
                                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                    controls=[txt_titulo_app, icono_guardado],
                                ),
                                ft.Text(fecha_legible().split(" • ")[0], size=11, color=TEXTO_SUAVE),
                            ],
                        ),
                    ],
                ),
                btn_tuerca_top,
            ],
        )

    # =========================================================
    # 1. PESTAÑA COTIZAR (TONOS MORADOS POR MODO)
    # =========================================================
    def al_cambiar_nombre(e=None):
        autoguardar_borrador()
        recalcular_en_vivo()

    txt_pieza = campo(
        "Nombre del producto o encargo (ej. Virgen, Cuadro)",
        value=borrador.get("pieza", ""),
        on_change=al_cambiar_nombre,
    )

    dd_material = crear_dropdown(
        label="Material del inventario",
        expand=True,
        border_color="#D9C4EC",
    )
    txt_cant_usada = campo("Cant.", keyboard=ft.KeyboardType.NUMBER, width=85)
    txt_mat_libre_nombre = campo("Otro material no listado (escríbelo aquí)", expand=True)
    txt_mat_libre_costo = campo("Costo usado ($)", keyboard=ft.KeyboardType.NUMBER, width=125)

    lista_items_ui = ft.Column(spacing=6)
    lbl_aviso_cotizar = ft.Text("", size=12, weight=ft.FontWeight.W_600)
    badge_modo = ft.Container(padding=pad_sym(horizontal=12, vertical=8), border_radius=12)
    tarjeta_resultado = ft.Container(padding=15, border_radius=18)
    lbl_titulo_precio = ft.Text("Precio sugerido al cliente", size=12, weight=ft.FontWeight.W_600)
    lbl_precio_final = ft.Text("$0", size=30, weight=ft.FontWeight.BOLD)
    lbl_desglose_1 = ft.Text("", size=12, color=TEXTO_PRINCIPAL)
    lbl_desglose_2 = ft.Text("", size=12, color=TEXTO_PRINCIPAL)
    lbl_desglose_3 = ft.Text("", size=12, weight=ft.FontWeight.W_600)
    lbl_ahorro_sug = ft.Text("", size=12, weight=ft.FontWeight.BOLD, color="#5C4985")

    btn_registrar_venta_ui = ft.Container(
        padding=pad_sym(horizontal=12, vertical=12),
        border_radius=14,
        ink=True,
        expand=True,
        content=ft.Row(
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=6,
            controls=[
                ft.Icon(Icons.CHECK_CIRCLE_OUTLINE, color="#FFFFFF", size=18),
                ft.Text("Registrar Venta", color="#FFFFFF", weight=ft.FontWeight.W_600, size=13),
            ],
        ),
    )

    def recalcular_en_vivo(e=None):
        autoguardar_borrador()
        try:
            horas = float((txt_horas.value or "0").replace(",", "."))
            valor_h = float((txt_valor_hora.value or "0").replace(",", "."))
            margen = float((txt_margen.value or "0").replace(",", "."))
        except ValueError:
            return

        t = TEMAS_MODO[estado["modo"]]
        costo_mat = sum(x["subtotal"] for x in estado["items_pieza"])
        indirectos = costo_mat * 0.10
        modo = estado["modo"]
        factor_mo = 1.35 if modo == "Restauracion" else 1.0
        mano_obra = max(horas, 0) * max(valor_h, 0) * factor_mo
        costo_base = costo_mat + indirectos + mano_obra
        recargo_pers = costo_base * 0.20 if modo == "Personalizado" else 0.0
        ganancia_taller = (costo_base * (max(margen, 0) / 100.0)) + recargo_pers
        precio_final = costo_base + ganancia_taller
        sueldo_y_ganancia = mano_obra + ganancia_taller
        pct_ahorro = datos["ahorro"]["porcentaje_regla"]
        ahorro_sug = sueldo_y_ganancia * (pct_ahorro / 100.0)
        nombre_auto = txt_pieza.value.strip() or f"Pieza {modo} #{len(datos['ventas']) + 1}"

        estado["calculo_actual"] = {
            "pieza": nombre_auto,
            "modo": modo,
            "horas": max(horas, 0),
            "margen": max(margen, 0),
            "total": precio_final,
            "ganancia": sueldo_y_ganancia,
            "ahorro": ahorro_sug,
        }

        tarjeta_resultado.bgcolor = t["chip_bg"]
        tarjeta_resultado.border = borde_all(1.5, t["acento"])
        lbl_titulo_precio.color = t["acento_oscuro"]
        lbl_precio_final.value = pesos(precio_final)
        lbl_precio_final.color = t["acento_oscuro"]
        lbl_desglose_1.value = f"• Materiales + desgaste taller: {pesos(costo_mat + indirectos)}"
        lbl_desglose_2.value = f"• Tu pago por tiempo ({horas:g}h): {pesos(mano_obra)}"
        lbl_desglose_3.value = f"• Ganancia neta Duque Artes ({margen:g}%): {pesos(ganancia_taller)}"
        lbl_desglose_3.color = t["acento"]
        lbl_ahorro_sug.value = f"• Ahorro sugerido ({pct_ahorro:.0f}%): {pesos(ahorro_sug)}"
        btn_registrar_venta_ui.bgcolor = t["acento"]
        page.update()

    txt_horas = campo("Horas", value=borrador.get("horas", "3"), keyboard=ft.KeyboardType.NUMBER, expand=True, on_change=recalcular_en_vivo)
    txt_valor_hora = campo("Tu hora ($)", value=borrador.get("valor_hora", "12000"), keyboard=ft.KeyboardType.NUMBER, expand=True, on_change=recalcular_en_vivo)
    txt_margen = campo("Margen (%)", value=borrador.get("margen", "40"), keyboard=ft.KeyboardType.NUMBER, expand=True, on_change=recalcular_en_vivo)

    fila_modos = ft.Row(spacing=8)

    def seleccionar_modo(nuevo_modo):
        estado["modo"] = nuevo_modo
        aplicar_tema_global()
        dibujar_modos()
        recalcular_en_vivo()

    def dibujar_modos():
        info_modos = {
            "Catalogo": "CATÁLOGO (MORADO): Piezas fijas del taller. Cobra materiales + horas normales + margen.",
            "Personalizado": "PERSONALIZADO (AMATISTA +20%): Suma 20% extra por diseño único y colores a medida.",
            "Restauracion": "RESTAURACIÓN (CIRUELA +35% HORA): Aumenta el valor de tu hora por trabajo delicado.",
        }
        t = TEMAS_MODO[estado["modo"]]
        badge_modo.bgcolor = t["chip_bg"]
        badge_modo.content = ft.Text(info_modos[estado["modo"]], size=12, color=t["acento_oscuro"], weight=ft.FontWeight.W_600)
        fila_modos.controls.clear()
        opciones = [
            ("Catalogo", "Catálogo"),
            ("Personalizado", "Personalizado"),
            ("Restauracion", "Restauración"),
        ]
        for clave, titulo in opciones:
            activo = estado["modo"] == clave
            tm = TEMAS_MODO[clave]
            fila_modos.controls.append(
                ft.Container(
                    content=ft.Text(
                        titulo,
                        size=12,
                        weight=ft.FontWeight.W_700 if activo else ft.FontWeight.W_500,
                        color=tm["acento_oscuro"] if activo else TEXTO_SUAVE,
                        text_align=ft.TextAlign.CENTER,
                    ),
                    bgcolor=tm["chip_bg"] if activo else "#FFFFFF",
                    border=borde_all(2 if activo else 1, tm["acento"] if activo else "#D9C4EC"),
                    border_radius=12,
                    padding=pad_sym(vertical=10, horizontal=6),
                    expand=True,
                    ink=True,
                    on_click=lambda e, c=clave: seleccionar_modo(c),
                )
            )

    def recargar_dropdown():
        dd_material.options = [
            ft.dropdown.Option(key=str(i), text=f"{ins['nombre']} ({pesos(ins['costo_unitario'])}/{ins['unidad']})")
            for i, ins in enumerate(datos["insumos"])
        ]

    def refrescar_items_pieza():
        lista_items_ui.controls.clear()
        t = TEMAS_MODO[estado["modo"]]
        if not estado["items_pieza"]:
            lista_items_ui.controls.append(
                ft.Text("Lista vacía: elige un material arriba o escribe uno libre abajo y toca +.", size=12, color=TEXTO_SUAVE)
            )
            return
        for idx, it in enumerate(estado["items_pieza"]):
            lista_items_ui.controls.append(
                ft.Container(
                    bgcolor=t["fondo"],
                    padding=pad_sym(horizontal=12, vertical=6),
                    border_radius=10,
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Text(f"{it['nombre']} ({it['cantidad']} {it['unidad']})", size=13, expand=True, color=TEXTO_PRINCIPAL),
                            ft.Text(pesos(it["subtotal"]), size=13, weight=ft.FontWeight.W_600, color=t["acento"]),
                            ft.IconButton(
                                icon=Icons.CLOSE,
                                icon_size=16,
                                icon_color=TEXTO_SUAVE,
                                on_click=lambda e, i=idx: quitar_material(i),
                            ),
                        ],
                    ),
                )
            )

    def quitar_material(idx):
        estado["items_pieza"].pop(idx)
        refrescar_items_pieza()
        recalcular_en_vivo()

    def agregar_material_inventario(e):
        if dd_material.value is None:
            lbl_aviso_cotizar.value = "Elige un material del menú desplegable."
            lbl_aviso_cotizar.color = CORAL_ALERTA
            page.update()
            return
        try:
            cant = float((txt_cant_usada.value or "0").replace(",", "."))
            if cant <= 0:
                raise ValueError
        except ValueError:
            lbl_aviso_cotizar.value = "Escribe una cantidad mayor a 0 antes de tocar +."
            lbl_aviso_cotizar.color = CORAL_ALERTA
            page.update()
            return
        ins = datos["insumos"][int(dd_material.value)]
        estado["items_pieza"].append(
            {
                "nombre": ins["nombre"],
                "cantidad": cant,
                "unidad": ins["unidad"],
                "subtotal": cant * ins["costo_unitario"],
            }
        )
        txt_cant_usada.value = ""
        lbl_aviso_cotizar.value = ""
        refrescar_items_pieza()
        recalcular_en_vivo()

    def agregar_material_libre(e):
        nombre_libre = txt_mat_libre_nombre.value.strip()
        try:
            costo_libre = float((txt_mat_libre_costo.value or "0").replace(",", "."))
            if not nombre_libre or costo_libre <= 0:
                raise ValueError
        except ValueError:
            lbl_aviso_cotizar.value = "Escribe el nombre del material nuevo y su costo en pesos."
            lbl_aviso_cotizar.color = CORAL_ALERTA
            page.update()
            return
        estado["items_pieza"].append(
            {
                "nombre": nombre_libre,
                "cantidad": 1,
                "unidad": "und",
                "subtotal": costo_libre,
            }
        )
        txt_mat_libre_nombre.value = ""
        txt_mat_libre_costo.value = ""
        lbl_aviso_cotizar.value = f"Material libre '{nombre_libre}' agregado."
        lbl_aviso_cotizar.color = "#6A1B9A"
        refrescar_items_pieza()
        recalcular_en_vivo()

    def guardar_en_catalogo(e):
        nombre = txt_pieza.value.strip() or f"Producto {estado['modo']} #{len(datos['catalogo']) + 1}"
        try:
            horas = float((txt_horas.value or "3").replace(",", "."))
            margen = float((txt_margen.value or "40").replace(",", "."))
        except ValueError:
            horas, margen = 3.0, 40.0
        datos["catalogo"].insert(
            0,
            {
                "nombre": nombre,
                "modo": estado["modo"],
                "horas": horas,
                "margen": margen,
                "materiales": list(estado["items_pieza"]),
            },
        )
        guardar_datos(datos)
        txt_pieza.value = nombre
        autoguardar_borrador()
        lbl_aviso_cotizar.value = f"'{nombre}' guardado en la pestaña Catálogo."
        lbl_aviso_cotizar.color = "#6A1B9A"
        page.update()
        sonar_celebracion("info")

    def registrar_venta(e):
        calc = estado["calculo_actual"]
        if not calc or calc["total"] <= 0:
            lbl_aviso_cotizar.value = "Agrega horas o materiales para registrar la venta."
            lbl_aviso_cotizar.color = CORAL_ALERTA
            page.update()
            return
        fecha_texto = fecha_legible()
        datos["ventas"].insert(
            0,
            {
                "fecha": fecha_texto,
                "pieza": calc["pieza"],
                "modo": calc["modo"],
                "total": calc["total"],
                "ganancia": calc["ganancia"],
                "ahorro": calc["ahorro"],
            },
        )
        datos["ahorro"]["ahorrado"] += calc["ahorro"]
        estado["items_pieza"].clear()
        txt_pieza.value = ""
        autoguardar_borrador()
        refrescar_items_pieza()
        recalcular_en_vivo()
        lbl_aviso_cotizar.value = f"¡Venta registrada! {pesos(calc['total'])} el {fecha_texto} (+{pesos(calc['ahorro'])} ahorrados)."
        lbl_aviso_cotizar.color = "#512DA8"
        page.update()
        sonar_celebracion("venta")

    btn_registrar_venta_ui.on_click = registrar_venta

    tarjeta_resultado.content = ft.Column(
        spacing=6,
        controls=[
            lbl_titulo_precio,
            lbl_precio_final,
            ft.Divider(height=8, color="#D9C4EC"),
            lbl_desglose_1,
            lbl_desglose_2,
            lbl_desglose_3,
            lbl_ahorro_sug,
            ft.Container(height=4),
            ft.Row(
                spacing=8,
                controls=[
                    boton_suave("Guardar en Catálogo", Icons.BOOKMARK_ADD_OUTLINED, "#FFFFFF", TEXTO_PRINCIPAL, guardar_en_catalogo, expand=True),
                    btn_registrar_venta_ui,
                ],
            ),
        ],
    )

    vista_cotizar = ft.Column(
        scroll=ft.ScrollMode.AUTO,
        expand=True,
        spacing=12,
        controls=[
            fila_modos,
            badge_modo,
            tarjeta(
                borde_color="#D9C4EC",
                contenido=ft.Column(
                    spacing=10,
                    controls=[
                        txt_pieza,
                        ft.Row(
                            spacing=6,
                            controls=[
                                dd_material,
                                txt_cant_usada,
                                ft.Container(
                                    content=ft.Icon(Icons.ADD, color="#6A1B9A", size=22),
                                    bgcolor="#E6D3F5",
                                    padding=13,
                                    border_radius=14,
                                    ink=True,
                                    tooltip="Agregar material",
                                    on_click=agregar_material_inventario,
                                ),
                            ],
                        ),
                        ft.Row(
                            spacing=6,
                            controls=[
                                txt_mat_libre_nombre,
                                txt_mat_libre_costo,
                                ft.Container(
                                    content=ft.Icon(Icons.ADD, color="#5C4985", size=22),
                                    bgcolor="#E2DAF0",
                                    padding=13,
                                    border_radius=14,
                                    ink=True,
                                    tooltip="Agregar material libre",
                                    on_click=agregar_material_libre,
                                ),
                            ],
                        ),
                        lista_items_ui,
                        ft.Row([txt_horas, txt_valor_hora, txt_margen], spacing=8),
                    ],
                ),
            ),
            tarjeta_resultado,
            lbl_aviso_cotizar,
        ],
    )

    # =========================================================
    # 2. PESTAÑA CATÁLOGO (FONDO MALVA / ORQUÍDEA)
    # =========================================================
    lista_catalogo_ui = ft.Column(spacing=10)

    def cargar_desde_catalogo(producto):
        txt_pieza.value = producto["nombre"]
        txt_horas.value = str(producto["horas"])
        txt_margen.value = str(producto["margen"])
        estado["modo"] = producto["modo"]
        estado["items_pieza"] = [dict(m) for m in producto["materiales"]]
        estado["pestana"] = 0
        nav_bar.selected_index = 0
        aplicar_tema_global()
        dibujar_modos()
        refrescar_items_pieza()
        recalcular_en_vivo()
        contenedor_pestana.content = vista_cotizar
        lbl_aviso_cotizar.value = f"'{producto['nombre']}' cargado en el cotizador."
        lbl_aviso_cotizar.color = "#6A1B9A"
        page.update()

    def eliminar_de_catalogo(idx):
        datos["catalogo"].pop(idx)
        guardar_datos(datos)
        refrescar_catalogo()
        page.update()

    def refrescar_catalogo():
        lista_catalogo_ui.controls.clear()
        tc = TEMAS_PESTANA[1]
        if not datos["catalogo"]:
            lista_catalogo_ui.controls.append(
                tarjeta(
                    bg="#FFFFFF",
                    borde_color=tc["borde"],
                    contenido=ft.Text(
                        "Tu catálogo está vacío. Ve a 'Cotizar', arma cualquier producto y toca 'Guardar en Catálogo' para tenerlo aquí a la mano.",
                        size=13,
                        color=tc["acento_oscuro"],
                    ),
                )
            )
            return
        for idx, p in enumerate(datos["catalogo"]):
            costo_mats = sum(m["subtotal"] for m in p["materiales"])
            lista_catalogo_ui.controls.append(
                tarjeta(
                    padding=14,
                    borde_color=tc["borde"],
                    contenido=ft.Column(
                        spacing=8,
                        controls=[
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                controls=[
                                    ft.Column(
                                        spacing=2,
                                        expand=True,
                                        controls=[
                                            ft.Text(p["nombre"], size=15, weight=ft.FontWeight.BOLD, color=TEXTO_PRINCIPAL),
                                            ft.Text(
                                                f"Tipo: {p['modo']} • {p['horas']}h • Margen {p['margen']}%",
                                                size=12,
                                                color=TEXTO_SUAVE,
                                            ),
                                        ],
                                    ),
                                    ft.IconButton(
                                        icon=Icons.DELETE_OUTLINE,
                                        icon_size=18,
                                        icon_color=TEXTO_SUAVE,
                                        on_click=lambda e, i=idx: eliminar_de_catalogo(i),
                                    ),
                                ],
                            ),
                            ft.Text(
                                f"Costo materiales ({len(p['materiales'])}): {pesos(costo_mats)}",
                                size=12,
                                color=tc["acento"],
                                weight=ft.FontWeight.W_600,
                            ),
                            boton_suave(
                                "Cargar en Cotizador",
                                Icons.PLAY_ARROW_ROUNDED,
                                tc["chip_bg"],
                                tc["acento_oscuro"],
                                lambda e, pl=p: cargar_desde_catalogo(pl),
                            ),
                        ],
                    ),
                )
            )

    vista_catalogo = ft.Column(
        scroll=ft.ScrollMode.AUTO,
        expand=True,
        spacing=12,
        controls=[
            ft.Text("Catálogo de Productos", size=20, weight=ft.FontWeight.BOLD, color="#4A148C"),
            ft.Text("Piezas guardadas para cotizar con un toque", size=13, color=TEXTO_SUAVE),
            lista_catalogo_ui,
        ],
    )

    # =========================================================
    # 3. PESTAÑA FINANZAS (FONDO VIOLETA / ÍNDIGO SUAVE)
    # =========================================================
    txt_gasto_desc = campo("¿En qué gastaste? (escribe cualquier concepto)")
    txt_gasto_monto = campo("Monto ($)", keyboard=ft.KeyboardType.NUMBER, expand=True)
    dd_gasto_cat = crear_dropdown(
        label="Categoría",
        value="Materiales y Pinturas",
        expand=True,
        border_color="#D2CBF0",
        options=[
            ft.dropdown.Option("Materiales y Pinturas"),
            ft.dropdown.Option("Empaques y Envíos"),
            ft.dropdown.Option("Herramientas y Taller"),
            ft.dropdown.Option("Gastos Personales"),
        ],
    )
    txt_abono = campo("Ahorro manual hoy ($)", keyboard=ft.KeyboardType.NUMBER, expand=True)
    txt_meta_monto = campo("Meta personal ($)", keyboard=ft.KeyboardType.NUMBER, expand=True)
    txt_regla_pct = campo("% ahorro por venta", keyboard=ft.KeyboardType.NUMBER, expand=True)
    lbl_aviso_finanzas = ft.Text("", size=12, weight=ft.FontWeight.W_600)
    panel_finanzas = ft.Column(spacing=10)
    lista_ventas_ui = ft.Column(spacing=8)
    lista_gastos_ui = ft.Column(spacing=8)

    def refrescar_finanzas():
        panel_finanzas.controls.clear()
        lista_ventas_ui.controls.clear()
        lista_gastos_ui.controls.clear()
        tf = TEMAS_PESTANA[2]
        ah = datos["ahorro"]
        meta = max(ah["meta_monto"], 1.0)
        actual = ah["ahorrado"]
        progreso = min(actual / meta, 1.0)
        txt_meta_monto.value = str(int(ah["meta_monto"]))
        txt_regla_pct.value = str(int(ah["porcentaje_regla"]))
        total_vendido = sum(v["total"] for v in datos["ventas"])
        total_gastado = sum(g["monto"] for g in datos["gastos"])
        balance_neto = total_vendido - total_gastado

        panel_finanzas.controls.append(
            tarjeta(
                bg=tf["chip_bg"],
                borde_color=tf["acento"],
                contenido=ft.Column(
                    spacing=6,
                    controls=[
                        ft.Text("Ahorro acumulado", size=12, weight=ft.FontWeight.W_600, color=tf["acento_oscuro"]),
                        ft.Text(pesos(actual), size=26, weight=ft.FontWeight.BOLD, color=tf["acento_oscuro"]),
                        ft.ProgressBar(value=progreso, color=tf["acento"], bgcolor="#FFFFFF", height=9, border_radius=5),
                        ft.Text(f"Progreso hacia tu meta personal ({pesos(meta)}): {progreso*100:.0f}%", size=11, color=tf["acento"]),
                        ft.Divider(height=6, color=tf["borde"]),
                        ft.Row(
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            controls=[
                                ft.Text(f"Vendido: {pesos(total_vendido)}", size=12, weight=ft.FontWeight.W_600, color=tf["acento"]),
                                ft.Text(f"Gastado: {pesos(total_gastado)}", size=12, weight=ft.FontWeight.W_600, color=CORAL_ALERTA),
                                ft.Text(f"Libre: {pesos(balance_neto)}", size=12, weight=ft.FontWeight.BOLD, color=TEXTO_PRINCIPAL),
                            ],
                        ),
                    ],
                ),
            )
        )

        barras = ft.Column(spacing=7)
        barras.controls.append(ft.Text("¿En qué se va la plata?", size=14, weight=ft.FontWeight.BOLD, color=TEXTO_PRINCIPAL))
        categorias = [
            ("Materiales y Pinturas", "#512DA8"),
            ("Empaques y Envíos", "#8E24AA"),
            ("Herramientas y Taller", "#6A1B9A"),
            ("Gastos Personales", CORAL_ALERTA),
        ]
        for cat, col_b in categorias:
            suma = sum(g["monto"] for g in datos["gastos"] if g["categoria"] == cat)
            pct = (suma / total_gastado) if total_gastado > 0 else 0.0
            barras.controls.append(
                ft.Column(
                    spacing=2,
                    controls=[
                        ft.Row(
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            controls=[
                                ft.Text(cat, size=12, color=TEXTO_PRINCIPAL),
                                ft.Text(f"{pesos(suma)} ({pct*100:.0f}%)", size=12, weight=ft.FontWeight.W_600, color=TEXTO_PRINCIPAL),
                            ],
                        ),
                        ft.ProgressBar(value=pct, color=col_b, bgcolor=tf["fondo"], height=7, border_radius=4),
                    ],
                )
            )
        panel_finanzas.controls.append(tarjeta(barras, borde_color=tf["borde"]))

        if not datos["ventas"]:
            lista_ventas_ui.controls.append(ft.Text("Aún no has registrado ventas.", size=12, color=TEXTO_SUAVE))
        else:
            for v in datos["ventas"]:
                lista_ventas_ui.controls.append(
                    tarjeta(
                        padding=12,
                        borde_color=tf["borde"],
                        contenido=ft.Column(
                            spacing=3,
                            controls=[
                                ft.Row(
                                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                    controls=[
                                        ft.Text(f"Vendiste: {v['pieza']} ({v['modo']})", size=13, weight=ft.FontWeight.W_600, color=TEXTO_PRINCIPAL, expand=True),
                                        ft.Text(f"+{pesos(v['total'])}", size=14, weight=ft.FontWeight.BOLD, color=tf["acento"]),
                                    ],
                                ),
                                ft.Text(f"Fecha: {v['fecha']}", size=11, color=TEXTO_SUAVE),
                                ft.Text(f"Ahorro apartado en esta venta: {pesos(v['ahorro'])}", size=11, weight=ft.FontWeight.W_600, color=tf["acento"]),
                            ],
                        ),
                    )
                )

        if not datos["gastos"]:
            lista_gastos_ui.controls.append(ft.Text("Aún no has anotado gastos.", size=12, color=TEXTO_SUAVE))
        else:
            for idx, g in enumerate(datos["gastos"]):
                lista_gastos_ui.controls.append(
                    tarjeta(
                        padding=12,
                        borde_color=tf["borde"],
                        contenido=ft.Row(
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            controls=[
                                ft.Column(
                                    spacing=3,
                                    expand=True,
                                    controls=[
                                        ft.Text(f"Gastaste en: {g['descripcion']}", size=13, weight=ft.FontWeight.W_600, color=TEXTO_PRINCIPAL),
                                        ft.Text(f"Categoría: {g['categoria']}", size=11, color="#512DA8", weight=ft.FontWeight.W_500),
                                        ft.Text(f"Fecha: {g['fecha']}", size=11, color=TEXTO_SUAVE),
                                    ],
                                ),
                                ft.Text(f"-{pesos(g['monto'])}", size=14, weight=ft.FontWeight.BOLD, color=CORAL_ALERTA),
                                ft.IconButton(
                                    icon=Icons.DELETE_OUTLINE,
                                    icon_size=18,
                                    icon_color=TEXTO_SUAVE,
                                    on_click=lambda e, i=idx: eliminar_gasto(i),
                                ),
                            ],
                        ),
                    )
                )

    def agregar_gasto(e):
        desc = txt_gasto_desc.value.strip()
        try:
            monto = float((txt_gasto_monto.value or "0").replace(",", "."))
            if not desc or monto <= 0:
                raise ValueError
        except ValueError:
            lbl_aviso_finanzas.value = "Escribe qué compraste y un monto válido."
            lbl_aviso_finanzas.color = CORAL_ALERTA
            page.update()
            return
        fecha_txt = fecha_legible()
        datos["gastos"].insert(
            0,
            {
                "descripcion": desc,
                "monto": monto,
                "categoria": dd_gasto_cat.value,
                "fecha": fecha_txt,
            },
        )
        guardar_datos(datos)
        txt_gasto_desc.value = ""
        txt_gasto_monto.value = ""
        lbl_aviso_finanzas.value = f"Anotado: gastaste {pesos(monto)} en '{desc}' el {fecha_txt}."
        lbl_aviso_finanzas.color = "#512DA8"
        refrescar_finanzas()
        page.update()
        sonar_celebracion("info")

    def eliminar_gasto(idx):
        datos["gastos"].pop(idx)
        guardar_datos(datos)
        refrescar_finanzas()
        page.update()

    def abonar_ahorro(e):
        try:
            monto = float((txt_abono.value or "0").replace(",", "."))
            if monto <= 0:
                raise ValueError
        except ValueError:
            lbl_aviso_finanzas.value = "Ingresa un monto válido para ahorrar."
            lbl_aviso_finanzas.color = CORAL_ALERTA
            page.update()
            return
        datos["ahorro"]["ahorrado"] += monto
        guardar_datos(datos)
        txt_abono.value = ""
        lbl_aviso_finanzas.value = f"Guardaste {pesos(monto)} en tu ahorro el {fecha_legible()}."
        lbl_aviso_finanzas.color = "#512DA8"
        refrescar_finanzas()
        page.update()
        sonar_celebracion("ahorro")

    def actualizar_meta(e):
        try:
            m = float((txt_meta_monto.value or "0").replace(",", "."))
            p = float((txt_regla_pct.value or "0").replace(",", "."))
            if m <= 0 or p < 0 or p > 100:
                raise ValueError
        except ValueError:
            lbl_aviso_finanzas.value = "Revisa tu meta y porcentaje (0-100)."
            lbl_aviso_finanzas.color = CORAL_ALERTA
            page.update()
            return
        datos["ahorro"]["meta_monto"] = m
        datos["ahorro"]["porcentaje_regla"] = p
        guardar_datos(datos)
        lbl_aviso_finanzas.value = "Meta personal actualizada."
        lbl_aviso_finanzas.color = "#512DA8"
        refrescar_finanzas()
        recalcular_en_vivo()
        page.update()

    vista_finanzas = ft.Column(
        scroll=ft.ScrollMode.AUTO,
        expand=True,
        spacing=12,
        controls=[
            panel_finanzas,
            tarjeta(
                borde_color="#D2CBF0",
                contenido=ft.Column(
                    spacing=10,
                    controls=[
                        ft.Text("Anotar un gasto", size=14, weight=ft.FontWeight.BOLD, color=TEXTO_PRINCIPAL),
                        txt_gasto_desc,
                        ft.Row([txt_gasto_monto, dd_gasto_cat], spacing=8),
                        boton_suave("Registrar Gasto", Icons.ADD, CORAL_BG, CORAL_ALERTA, agregar_gasto),
                    ],
                ),
            ),
            tarjeta(
                borde_color="#D2CBF0",
                contenido=ft.Column(
                    spacing=10,
                    controls=[
                        ft.Text("Ahorro y meta personal", size=14, weight=ft.FontWeight.BOLD, color=TEXTO_PRINCIPAL),
                        ft.Row(
                            spacing=8,
                            controls=[
                                txt_abono,
                                boton_suave("Ahorrar", Icons.SAVINGS_OUTLINED, "#DFD8F7", "#311B92", abonar_ahorro),
                            ],
                        ),
                        ft.Row([txt_meta_monto, txt_regla_pct], spacing=8),
                        boton_suave("Cambiar Meta Personal", Icons.SAVE_OUTLINED, "#EEEBFA", TEXTO_PRINCIPAL, actualizar_meta),
                    ],
                ),
            ),
            lbl_aviso_finanzas,
            ft.Text("Ventas registradas", size=15, weight=ft.FontWeight.BOLD, color=TEXTO_PRINCIPAL),
            lista_ventas_ui,
            ft.Text("Gastos registrados", size=15, weight=ft.FontWeight.BOLD, color=TEXTO_PRINCIPAL),
            lista_gastos_ui,
        ],
    )

    # =========================================================
    # 4. PESTAÑA INSUMOS (FONDO LAVANDA SUAVE)
    # =========================================================
    txt_ins_nombre = campo("Escribe cualquier material nuevo")
    txt_ins_precio = campo("Precio ($)", keyboard=ft.KeyboardType.NUMBER, expand=True)
    txt_ins_cant = campo("Cantidad", keyboard=ft.KeyboardType.NUMBER, expand=True)
    dd_ins_unidad = crear_dropdown(
        label="Unidad",
        value="ml",
        width=95,
        border_color="#D8CFEB",
        options=[
            ft.dropdown.Option("ml"),
            ft.dropdown.Option("gr"),
            ft.dropdown.Option("cm"),
            ft.dropdown.Option("und"),
        ],
    )
    lbl_aviso_ins = ft.Text("", size=12, weight=ft.FontWeight.W_600)
    lista_insumos_ui = ft.Column(spacing=8)

    def refrescar_insumos():
        lista_insumos_ui.controls.clear()
        ti = TEMAS_PESTANA[3]
        for idx, item in enumerate(datos["insumos"]):
            lista_insumos_ui.controls.append(
                tarjeta(
                    padding=12,
                    borde_color=ti["borde"],
                    contenido=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Column(
                                spacing=2,
                                expand=True,
                                controls=[
                                    ft.Text(item["nombre"], size=13, weight=ft.FontWeight.W_600, color=TEXTO_PRINCIPAL),
                                    ft.Text(f"{pesos(item['precio'])} por {item['cantidad']:g} {item['unidad']}", size=11, color=TEXTO_SUAVE),
                                ],
                            ),
                            ft.Container(
                                content=ft.Text(f"{pesos(item['costo_unitario'])}/{item['unidad']}", size=12, weight=ft.FontWeight.BOLD, color=ti["acento"]),
                                bgcolor=ti["chip_bg"],
                                padding=pad_sym(horizontal=10, vertical=6),
                                border_radius=10,
                            ),
                            ft.IconButton(
                                icon=Icons.DELETE_OUTLINE,
                                icon_size=18,
                                icon_color=TEXTO_SUAVE,
                                on_click=lambda e, i=idx: eliminar_insumo(i),
                            ),
                        ],
                    ),
                )
            )

    def agregar_insumo(e):
        nombre = txt_ins_nombre.value.strip()
        try:
            precio = float((txt_ins_precio.value or "0").replace(",", "."))
            cant = float((txt_ins_cant.value or "0").replace(",", "."))
            if not nombre or precio <= 0 or cant <= 0:
                raise ValueError
        except ValueError:
            lbl_aviso_ins.value = "Escribe nombre, precio y cantidad válidos."
            lbl_aviso_ins.color = CORAL_ALERTA
            page.update()
            return
        datos["insumos"].insert(
            0,
            {
                "nombre": nombre,
                "precio": precio,
                "cantidad": cant,
                "unidad": dd_ins_unidad.value,
                "costo_unitario": precio / cant,
            },
        )
        guardar_datos(datos)
        txt_ins_nombre.value = ""
        txt_ins_precio.value = ""
        txt_ins_cant.value = ""
        lbl_aviso_ins.value = f"'{nombre}' agregado a tu banco de insumos."
        lbl_aviso_ins.color = "#5C4985"
        refrescar_insumos()
        recargar_dropdown()
        page.update()
        sonar_celebracion("info")

    def eliminar_insumo(idx):
        datos["insumos"].pop(idx)
        guardar_datos(datos)
        refrescar_insumos()
        recargar_dropdown()
        page.update()

    vista_insumos = ft.Column(
        scroll=ft.ScrollMode.AUTO,
        expand=True,
        spacing=12,
        controls=[
            ft.Text("Banco de Insumos (24 base + los tuyos)", size=19, weight=ft.FontWeight.BOLD, color="#3E2F5E"),
            tarjeta(
                borde_color="#D8CFEB",
                contenido=ft.Column(
                    spacing=10,
                    controls=[
                        txt_ins_nombre,
                        ft.Row([txt_ins_precio, txt_ins_cant, dd_ins_unidad], spacing=8),
                        boton_suave("Guardar Nuevo Material", Icons.ADD, "#E2DAF0", "#3E2F5E", agregar_insumo),
                    ],
                ),
            ),
            lbl_aviso_ins,
            lista_insumos_ui,
        ],
    )

    # =========================================================
    # ESTRUCTURA GENERAL + MARCA DE AGUA SUTIL ABAJO A LA DERECHA
    # =========================================================
    contenedor_pestana = ft.Container(content=vista_cotizar, expand=True)
    columna_principal = ft.Container(
        expand=True,
        padding=18,
        width=640,
        content=ft.Column(
            expand=True,
            spacing=12,
            controls=[
                encabezado_duque_artes(),
                panel_guia_completa,
                contenedor_pestana,
            ],
        ),
    )

    def cambiar_pestana(e):
        idx = e.control.selected_index
        estado["pestana"] = idx
        aplicar_tema_global()
        if idx == 0:
            recargar_dropdown()
            recalcular_en_vivo()
            contenedor_pestana.content = vista_cotizar
        elif idx == 1:
            refrescar_catalogo()
            contenedor_pestana.content = vista_catalogo
        elif idx == 2:
            refrescar_finanzas()
            contenedor_pestana.content = vista_finanzas
        else:
            refrescar_insumos()
            contenedor_pestana.content = vista_insumos
        page.update()

    nav_bar = ft.NavigationBar(
        selected_index=0,
        bgcolor="#FFFFFF",
        indicator_color="#E6D3F5",
        on_change=cambiar_pestana,
        destinations=[
            ft.NavigationBarDestination(icon=Icons.CALCULATE_OUTLINED, selected_icon=Icons.CALCULATE, label="Cotizar"),
            ft.NavigationBarDestination(icon=Icons.GRID_VIEW_OUTLINED, selected_icon=Icons.GRID_VIEW_ROUNDED, label="Catálogo"),
            ft.NavigationBarDestination(icon=Icons.SAVINGS_OUTLINED, selected_icon=Icons.SAVINGS, label="Finanzas"),
            ft.NavigationBarDestination(icon=Icons.INVENTORY_2_OUTLINED, selected_icon=Icons.INVENTORY_2, label="Insumos"),
        ],
    )

    page.navigation_bar = nav_bar
    aplicar_tema_global()
    dibujar_modos()
    recargar_dropdown()
    refrescar_items_pieza()
    recalcular_en_vivo()

    marca_agua = ft.Container(
        right=-12,
        bottom=6,
        ignore_interactions=True,
        content=ft.Icon(
            Icons.ATTACH_MONEY_ROUNDED,
            size=165,
            color="#6A1B9A",
            opacity=0.05,
        ),
    )

    capa_principal = ft.Stack(
        expand=True,
        controls=[
            marca_agua,
            ft.Row(
                alignment=ft.MainAxisAlignment.CENTER,
                vertical_alignment=ft.CrossAxisAlignment.STRETCH,
                expand=True,
                controls=[columna_principal],
            ),
        ],
    )

    page.add(capa_principal)


if __name__ == "__main__":
    if hasattr(ft, "run"):
        ft.run(main)
    else:
        ft.app(target=main)
