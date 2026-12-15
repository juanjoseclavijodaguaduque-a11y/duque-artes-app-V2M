import json
import os
import uuid
from datetime import datetime
import flet as ft


# ==========================================
# ALMACENAMIENTO OFFLINE SEGURO (ANDROID/PC)
# ==========================================
def get_data_path() -> str:
    base_dir = os.getenv("FLET_APP_STORAGE_DATA") or os.path.expanduser("~")
    os.makedirs(base_dir, exist_ok=True)
    return os.path.join(base_dir, "duque_artes_datos.json")


DATA_FILE = get_data_path()

THEMES = {
    "Salvia Artesanal": {
        "bg": "#FAF6F2",
        "card": "#FFFFFF",
        "soft": "#F1ECE6",
        "primary": "#6B8E78",
        "primary_light": "#E5EFE8",
        "accent": "#D98A6C",
        "text": "#2D3430",
        "muted": "#6E7772",
        "border": "#E4DDD4",
    },
    "Arena Cálida": {
        "bg": "#FDF8F3",
        "card": "#FFFFFF",
        "soft": "#F6EDE4",
        "primary": "#B57B56",
        "primary_light": "#F5E7DD",
        "accent": "#6E8B74",
        "text": "#362D27",
        "muted": "#7C6F66",
        "border": "#EADFD5",
    },
    "Lavanda Suave": {
        "bg": "#F8F6FB",
        "card": "#FFFFFF",
        "soft": "#EFEBF5",
        "primary": "#7B6D9E",
        "primary_light": "#EAE5F4",
        "accent": "#D4847C",
        "text": "#2E2A38",
        "muted": "#6F6A7D",
        "border": "#E3DDF0",
    },
}


def default_data() -> dict:
    return {
        "theme": "Salvia Artesanal",
        "tarifa_hora": 12000,
        "insumos": [
            {
                "id": "ins-1",
                "nombre": "Pintura Acrílica 60ml",
                "categoria": "Pintura",
                "costo_paquete": 8500,
                "unidades": 10,
                "stock": 8,
            },
            {
                "id": "ins-2",
                "nombre": "Laca / Barniz Protector",
                "categoria": "Acabado",
                "costo_paquete": 18000,
                "unidades": 15,
                "stock": 12,
            },
            {
                "id": "ins-3",
                "nombre": "Base Madera MDF / Pino",
                "categoria": "Madera",
                "costo_paquete": 15000,
                "unidades": 1,
                "stock": 4,
            },
            {
                "id": "ins-4",
                "nombre": "Lija al Agua + Masilla",
                "categoria": "Restauración",
                "costo_paquete": 9000,
                "unidades": 5,
                "stock": 5,
            },
        ],
        "catalogo": [
            {
                "id": "cat-1",
                "nombre": "Pañalera en Madera Pintada a Mano",
                "categoria": "Madera",
                "costo": 32000,
                "precio": 68000,
                "notas": "Diseño personalizado con acabado en barniz mate.",
            },
            {
                "id": "cat-2",
                "nombre": "Restauración de Figura / Escultura",
                "categoria": "Restauración",
                "costo": 25000,
                "precio": 60000,
                "notas": "Resane, igualación de color y sellado protector.",
            },
            {
                "id": "cat-3",
                "nombre": "Cuadro Decorativo Personalizado",
                "categoria": "Pintura",
                "costo": 28000,
                "precio": 65000,
                "notas": "Acrílico sobre bastidor de madera 30x40 cm.",
            },
        ],
        "pedidos": [
            {
                "id": "ped-1",
                "cliente": "Camila Ríos",
                "pieza": "Pañalera en Madera Pintada a Mano",
                "fecha_entrega": "2026-12-20",
                "total": 68000,
                "anticipo": 35000,
                "estado": "En proceso",
            }
        ],
        "finanzas": [
            {
                "id": "fin-1",
                "tipo": "Ingreso",
                "concepto": "Anticipo pedido Camila Ríos",
                "monto": 35000,
                "fecha": "2026-12-14",
            },
            {
                "id": "fin-2",
                "tipo": "Gasto",
                "concepto": "Compra acrílicos y pinceles",
                "monto": 22000,
                "fecha": "2026-12-13",
            },
        ],
    }


def load_data() -> dict:
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                loaded = json.load(f)
            base = default_data()
            for k, v in base.items():
                if k not in loaded:
                    loaded[k] = v
            return loaded
        except Exception:
            pass
    return default_data()


def fmt_cop(valor: float) -> str:
    try:
        return f"$ {int(round(float(valor))):,}".replace(",", ".")
    except Exception:
        return "$ 0"


def main(page: ft.Page):
    page.title = "Duque Artes · Gestión y Cotizador"
    page.padding = 0
    page.spacing = 0

    state = load_data()
    active_tab = ["cotizar"]
    search_query = [""]
    quote_items = []

    def palette() -> dict:
        return THEMES.get(state.get("theme", "Salvia Artesanal"), THEMES["Salvia Artesanal"])

    save_badge = ft.Text("Guardado ✓", size=11, weight=ft.FontWeight.W_600, color="#6B8E78")

    def autosave():
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(state, f, ensure_ascii=False, indent=2)
            save_badge.value = f"Guardado {datetime.now().strftime('%H:%M')} ✓"
        except Exception:
            save_badge.value = "Modo local activo"
        try:
            save_badge.update()
        except Exception:
            pass

    def show_toast(msg: str):
        sb = ft.SnackBar(content=ft.Text(msg, color="#FFFFFF"), bgcolor=palette()["primary"])
        if hasattr(page, "open"):
            page.open(sb)
        else:
            page.snack_bar = sb
            sb.open = True
            page.update()

    def open_dialog(dlg: ft.AlertDialog):
        if hasattr(page, "open"):
            page.open(dlg)
        else:
            page.dialog = dlg
            dlg.open = True
            page.update()

    def close_dialog(dlg: ft.AlertDialog):
        if hasattr(page, "close"):
            page.close(dlg)
        else:
            dlg.open = False
            page.update()

    # ==========================================
    # PANEL DE GUÍA INTERACTIVA Y AJUSTES (TUERCA)
    # ==========================================
    def open_settings_guide(e=None):
        p = palette()

        def change_theme(ev):
            state["theme"] = ev.control.value
            autosave()
            close_dialog(dlg)
            render_app()

        theme_dd = ft.Dropdown(
            label="Paleta visual pastel",
            value=state.get("theme", "Salvia Artesanal"),
            options=[ft.dropdown.Option(k) for k in THEMES.keys()],
            on_change=change_theme,
            border_radius=10,
        )

        guide_sections = ft.Column(
            spacing=10,
            scroll=ft.ScrollMode.AUTO,
            height=340,
            controls=[
                theme_dd,
                ft.Divider(height=8, color=p["border"]),
                ft.Text("Guía Rápida de Duque Artes", size=15, weight=ft.FontWeight.BOLD, color=p["text"]),
                ft.Container(
                    padding=10,
                    bgcolor=p["soft"],
                    border_radius=10,
                    content=ft.Column(
                        spacing=4,
                        controls=[
                            ft.Text("1. Cotizar sin perder dinero", weight=ft.FontWeight.BOLD, size=13, color=p["primary"]),
                            ft.Text(
                                "Selecciona materiales de tu banco de Insumos, suma tus horas de trabajo artístico y define el margen de ganancia. Puedes guardar la cotización en el Catálogo o convertirla directo en Pedido.",
                                size=12,
                                color=p["text"],
                            ),
                        ],
                    ),
                ),
                ft.Container(
                    padding=10,
                    bgcolor=p["soft"],
                    border_radius=10,
                    content=ft.Column(
                        spacing=4,
                        controls=[
                            ft.Text("2. Pedidos con Anticipos", weight=ft.FontWeight.BOLD, size=13, color=p["primary"]),
                            ft.Text(
                                "Registra el valor total y el anticipo recibido (ej. 50%). La app calcula el saldo pendiente y te permite registrar abonos adicionales con un toque.",
                                size=12,
                                color=p["text"],
                            ),
                        ],
                    ),
                ),
                ft.Container(
                    padding=10,
                    bgcolor=p["soft"],
                    border_radius=10,
                    content=ft.Column(
                        spacing=4,
                        controls=[
                            ft.Text("3. Buscador y Autoguardado Offline", weight=ft.FontWeight.BOLD, size=13, color=p["primary"]),
                            ft.Text(
                                "No necesitas internet. Todo queda guardado automáticamente en el teléfono. Usa la barra superior para filtrar piezas, clientes, insumos o movimientos.",
                                size=12,
                                color=p["text"],
                            ),
                        ],
                    ),
                ),
            ],
        )

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Row(
                controls=[
                    ft.Icon(name="settings", color=p["primary"]),
                    ft.Text("Centro de Ayuda y Estilo", size=17, weight=ft.FontWeight.BOLD),
                ]
            ),
            content=guide_sections,
            actions=[
                ft.TextButton("Cerrar", on_click=lambda _: close_dialog(dlg)),
            ],
        )
        open_dialog(dlg)

    # ==========================================
    # CONTENEDOR PRINCIPAL DE VISTAS
    # ==========================================
    body_container = ft.Container(expand=True, padding=ft.padding.symmetric(horizontal=14, vertical=10))
    nav_container = ft.Container()

    def matches_search(*texts) -> bool:
        q = search_query[0].strip().lower()
        if not q:
            return True
        return any(q in str(t).lower() for t in texts)

    # ------------------------------------------
    # VISTA 1: COTIZAR
    # ------------------------------------------
    def build_cotizar_view() -> ft.Control:
        p = palette()
        nombre_field = ft.TextField(label="Nombre de la obra o pieza", border_radius=10, bgcolor=p["card"], text_size=13)
        categoria_dd = ft.Dropdown(
            label="Categoría",
            value="Pintura",
            options=[
                ft.dropdown.Option("Pintura"),
                ft.dropdown.Option("Madera"),
                ft.dropdown.Option("Restauración"),
                ft.dropdown.Option("Decoración"),
            ],
            border_radius=10,
            bgcolor=p["card"],
            text_size=13,
        )
        horas_field = ft.TextField(
            label="Horas de trabajo",
            value="2",
            keyboard_type=ft.KeyboardType.NUMBER,
            border_radius=10,
            bgcolor=p["card"],
            text_size=13,
            expand=True,
        )
        tarifa_field = ft.TextField(
            label="Valor hora ($)",
            value=str(state.get("tarifa_hora", 12000)),
            keyboard_type=ft.KeyboardType.NUMBER,
            border_radius=10,
            bgcolor=p["card"],
            text_size=13,
            expand=True,
        )
        extra_field = ft.TextField(
            label="Empaque / Otros gastos ($)",
            value="3000",
            keyboard_type=ft.KeyboardType.NUMBER,
            border_radius=10,
            bgcolor=p["card"],
            text_size=13,
            expand=True,
        )
        margen_field = ft.TextField(
            label="Margen ganancia (%)",
            value="40",
            keyboard_type=ft.KeyboardType.NUMBER,
            border_radius=10,
            bgcolor=p["card"],
            text_size=13,
            expand=True,
        )

        insumo_options = [
            ft.dropdown.Option(
                key=ins["id"],
                text=f"{ins['nombre']} ({fmt_cop(ins['costo_paquete'] / max(1, ins['unidades']))}/u)",
            )
            for ins in state["insumos"]
        ]
        insumo_dd = ft.Dropdown(
            label="Agregar material del banco",
            options=insumo_options,
            border_radius=10,
            bgcolor=p["card"],
            text_size=12,
            expand=True,
        )
        cant_insumo_field = ft.TextField(
            label="Cant.",
            value="1",
            width=68,
            keyboard_type=ft.KeyboardType.NUMBER,
            border_radius=10,
            bgcolor=p["card"],
            text_size=12,
        )

        selected_list_col = ft.Column(spacing=6)
        lbl_costo_prod = ft.Text("$ 0", size=14, weight=ft.FontWeight.BOLD, color=p["text"])
        lbl_ganancia = ft.Text("$ 0", size=14, weight=ft.FontWeight.BOLD, color=p["primary"])
        lbl_precio_final = ft.Text("$ 0", size=22, weight=ft.FontWeight.BOLD, color=p["accent"])

        def recalcular(e=None):
            try:
                horas = float(horas_field.value or 0)
            except ValueError:
                horas = 0.0
            try:
                tarifa = float(tarifa_field.value or 0)
                state["tarifa_hora"] = int(tarifa)
            except ValueError:
                tarifa = 0.0
            try:
                extra = float(extra_field.value or 0)
            except ValueError:
                extra = 0.0
            try:
                margen = float(margen_field.value or 0)
            except ValueError:
                margen = 0.0

            costo_insumos = sum(item["subtotal"] for item in quote_items)
            costo_mano_obra = horas * tarifa
            costo_total = costo_insumos + costo_mano_obra + extra
            ganancia = costo_total * (margen / 100.0)
            precio_final = costo_total + ganancia

            lbl_costo_prod.value = fmt_cop(costo_total)
            lbl_ganancia.value = fmt_cop(ganancia)
            lbl_precio_final.value = fmt_cop(precio_final)

            selected_list_col.controls.clear()
            for idx, item in enumerate(quote_items):
                def make_remove(i):
                    return lambda _: (quote_items.pop(i), recalcular())

                selected_list_col.controls.append(
                    ft.Container(
                        padding=ft.padding.symmetric(horizontal=10, vertical=6),
                        bgcolor=p["soft"],
                        border_radius=8,
                        content=ft.Row(
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            controls=[
                                ft.Text(f"{item['nombre']} (x{item['cantidad']})", size=12, color=p["text"], expand=True),
                                ft.Text(fmt_cop(item["subtotal"]), size=12, weight=ft.FontWeight.W_600, color=p["primary"]),
                                ft.IconButton(
                                    icon="close",
                                    icon_size=16,
                                    icon_color="#C85A53",
                                    on_click=make_remove(idx),
                                ),
                            ],
                        ),
                    )
                )
            page.update()
            return costo_total, precio_final

        def add_insumo_to_quote(e):
            if not insumo_dd.value:
                show_toast("Selecciona un material primero")
                return
            try:
                cant = float(cant_insumo_field.value or 1)
            except ValueError:
                cant = 1.0
            found = next((x for x in state["insumos"] if x["id"] == insumo_dd.value), None)
            if found:
                unit_cost = found["costo_paquete"] / max(1, found["unidades"])
                quote_items.append(
                    {
                        "nombre": found["nombre"],
                        "cantidad": cant,
                        "subtotal": unit_cost * cant,
                    }
                )
                recalcular()

        for ctrl in (horas_field, tarifa_field, extra_field, margen_field):
            ctrl.on_change = recalcular

        def guardar_en_catalogo(e):
            costo_total, precio_final = recalcular()
            titulo = (nombre_field.value or "").strip() or f"Pieza {categoria_dd.value} Personalizada"
            state["catalogo"].insert(
                0,
                {
                    "id": str(uuid.uuid4())[:8],
                    "nombre": titulo,
                    "categoria": categoria_dd.value or "Pintura",
                    "costo": round(costo_total),
                    "precio": round(precio_final),
                    "notas": f"Cotizado con {len(quote_items)} insumos y {horas_field.value}h de trabajo.",
                },
            )
            autosave()
            show_toast("¡Guardado en el Catálogo!")

        def convertir_en_pedido(e):
            _, precio_final = recalcular()
            titulo = (nombre_field.value or "").strip() or f"Pieza {categoria_dd.value}"
            cliente_tf = ft.TextField(label="Nombre del cliente", border_radius=10)
            anticipo_tf = ft.TextField(
                label="Anticipo recibido ($)",
                value=str(int(round(precio_final * 0.5))),
                keyboard_type=ft.KeyboardType.NUMBER,
                border_radius=10,
            )
            entrega_tf = ft.TextField(
                label="Fecha de entrega (AAAA-MM-DD)",
                value=datetime.now().strftime("%Y-%m-%d"),
                border_radius=10,
            )

            def confirmar_pedido(_):
                cli = (cliente_tf.value or "").strip() or "Cliente WhatsApp"
                try:
                    ant = float(anticipo_tf.value or 0)
                except ValueError:
                    ant = 0.0
                state["pedidos"].insert(
                    0,
                    {
                        "id": str(uuid.uuid4())[:8],
                        "cliente": cli,
                        "pieza": titulo,
                        "fecha_entrega": entrega_tf.value or datetime.now().strftime("%Y-%m-%d"),
                        "total": round(precio_final),
                        "anticipo": round(ant),
                        "estado": "En proceso",
                    },
                )
                if ant > 0:
                    state["finanzas"].insert(
                        0,
                        {
                            "id": str(uuid.uuid4())[:8],
                            "tipo": "Ingreso",
                            "concepto": f"Anticipo {titulo} ({cli})",
                            "monto": round(ant),
                            "fecha": datetime.now().strftime("%Y-%m-%d"),
                        },
                    )
                autosave()
                close_dialog(dlg)
                show_toast("¡Pedido creado y anticipo registrado!")

            dlg = ft.AlertDialog(
                modal=True,
                title=ft.Text("Convertir en Pedido", size=16, weight=ft.FontWeight.BOLD),
                content=ft.Column(tight=True, spacing=10, controls=[cliente_tf, anticipo_tf, entrega_tf]),
                actions=[
                    ft.TextButton("Cancelar", on_click=lambda _: close_dialog(dlg)),
                    ft.ElevatedButton(
                        "Crear Pedido",
                        bgcolor=p["primary"],
                        color="#FFFFFF",
                        on_click=confirmar_pedido,
                    ),
                ],
            )
            open_dialog(dlg)

        recalcular()

        return ft.Column(
            scroll=ft.ScrollMode.AUTO,
            spacing=12,
            controls=[
                ft.Container(
                    padding=14,
                    bgcolor=p["card"],
                    border_radius=14,
                    border=ft.border.all(1, p["border"]),
                    content=ft.Column(
                        spacing=10,
                        controls=[
                            ft.Text("Cotizador Rápido de Obra", size=16, weight=ft.FontWeight.BOLD, color=p["text"]),
                            nombre_field,
                            categoria_dd,
                            ft.Row(
                                spacing=8,
                                controls=[
                                    insumo_dd,
                                    cant_insumo_field,
                                    ft.IconButton(
                                        icon="add_circle",
                                        icon_color=p["primary"],
                                        icon_size=30,
                                        tooltip="Agregar material",
                                        on_click=add_insumo_to_quote,
                                    ),
                                ],
                            ),
                            selected_list_col,
                            ft.Row(spacing=8, controls=[horas_field, tarifa_field]),
                            ft.Row(spacing=8, controls=[extra_field, margen_field]),
                        ],
                    ),
                ),
                ft.Container(
                    padding=14,
                    bgcolor=p["primary_light"],
                    border_radius=14,
                    border=ft.border.all(1, p["primary"]),
                    content=ft.Column(
                        spacing=8,
                        controls=[
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                controls=[
                                    ft.Text("Costo de producción:", size=13, color=p["text"]),
                                    lbl_costo_prod,
                                ],
                            ),
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                controls=[
                                    ft.Text("Ganancia estimada:", size=13, color=p["text"]),
                                    lbl_ganancia,
                                ],
                            ),
                            ft.Divider(height=6, color=p["border"]),
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                controls=[
                                    ft.Text("PRECIO SUGERIDO:", size=14, weight=ft.FontWeight.BOLD, color=p["text"]),
                                    lbl_precio_final,
                                ],
                            ),
                            ft.Row(
                                spacing=8,
                                controls=[
                                    ft.ElevatedButton(
                                        "A Catálogo",
                                        icon="storefront",
                                        bgcolor=p["card"],
                                        color=p["primary"],
                                        expand=True,
                                        on_click=guardar_en_catalogo,
                                    ),
                                    ft.ElevatedButton(
                                        "Crear Pedido",
                                        icon="receipt_long",
                                        bgcolor=p["primary"],
                                        color="#FFFFFF",
                                        expand=True,
                                        on_click=convertir_en_pedido,
                                    ),
                                ],
                            ),
                        ],
                    ),
                ),
            ],
        )

    # ------------------------------------------
    # VISTA 2: CATÁLOGO
    # ------------------------------------------
    def build_catalogo_view() -> ft.Control:
        p = palette()

        def open_add_catalogo(e=None):
            nom_tf = ft.TextField(label="Nombre de la pieza", border_radius=10)
            cat_dd = ft.Dropdown(
                label="Categoría",
                value="Pintura",
                options=[
                    ft.dropdown.Option("Pintura"),
                    ft.dropdown.Option("Madera"),
                    ft.dropdown.Option("Restauración"),
                    ft.dropdown.Option("Decoración"),
                ],
                border_radius=10,
            )
            costo_tf = ft.TextField(label="Costo base ($)", keyboard_type=ft.KeyboardType.NUMBER, border_radius=10)
            precio_tf = ft.TextField(label="Precio venta ($)", keyboard_type=ft.KeyboardType.NUMBER, border_radius=10)
            notas_tf = ft.TextField(label="Detalles / Medidas", border_radius=10)

            def save_item(_):
                if not (nom_tf.value or "").strip():
                    show_toast("Escribe el nombre de la pieza")
                    return
                try:
                    c = float(costo_tf.value or 0)
                except ValueError:
                    c = 0.0
                try:
                    pr = float(precio_tf.value or 0)
                except ValueError:
                    pr = 0.0
                state["catalogo"].insert(
                    0,
                    {
                        "id": str(uuid.uuid4())[:8],
                        "nombre": nom_tf.value.strip(),
                        "categoria": cat_dd.value or "Pintura",
                        "costo": round(c),
                        "precio": round(pr),
                        "notas": (notas_tf.value or "").strip(),
                    },
                )
                autosave()
                close_dialog(dlg)
                refresh_body()
                show_toast("Pieza agregada al catálogo")

            dlg = ft.AlertDialog(
                modal=True,
                title=ft.Text("Nueva Pieza en Catálogo", size=16, weight=ft.FontWeight.BOLD),
                content=ft.Column(tight=True, spacing=8, controls=[nom_tf, cat_dd, costo_tf, precio_tf, notas_tf]),
                actions=[
                    ft.TextButton("Cancelar", on_click=lambda _: close_dialog(dlg)),
                    ft.ElevatedButton("Guardar", bgcolor=p["primary"], color="#FFFFFF", on_click=save_item),
                ],
            )
            open_dialog(dlg)

        items_col = ft.Column(spacing=10)
        filtrados = [
            item
            for item in state["catalogo"]
            if matches_search(item["nombre"], item["categoria"], item.get("notas", ""))
        ]

        for item in filtrados:
            ganancia_pieza = item["precio"] - item["costo"]

            def make_delete(item_id):
                return lambda _: (
                    state.update({"catalogo": [x for x in state["catalogo"] if x["id"] != item_id]}),
                    autosave(),
                    refresh_body(),
                )

            def make_order(prod):
                def _order(_):
                    state["pedidos"].insert(
                        0,
                        {
                            "id": str(uuid.uuid4())[:8],
                            "cliente": "Cliente Nuevo",
                            "pieza": prod["nombre"],
                            "fecha_entrega": datetime.now().strftime("%Y-%m-%d"),
                            "total": prod["precio"],
                            "anticipo": 0,
                            "estado": "En proceso",
                        },
                    )
                    autosave()
                    show_toast("Agregado a Pedidos (puedes editar cliente y anticipo)")

                return _order

            items_col.controls.append(
                ft.Container(
                    padding=12,
                    bgcolor=p["card"],
                    border_radius=12,
                    border=ft.border.all(1, p["border"]),
                    content=ft.Column(
                        spacing=6,
                        controls=[
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                controls=[
                                    ft.Container(
                                        padding=ft.padding.symmetric(horizontal=8, vertical=3),
                                        bgcolor=p["primary_light"],
                                        border_radius=6,
                                        content=ft.Text(item["categoria"], size=11, color=p["primary"], weight=ft.FontWeight.BOLD),
                                    ),
                                    ft.Row(
                                        spacing=0,
                                        controls=[
                                            ft.IconButton(
                                                icon="add_shopping_cart",
                                                icon_size=19,
                                                icon_color=p["primary"],
                                                tooltip="Pasar a Pedido",
                                                on_click=make_order(item),
                                            ),
                                            ft.IconButton(
                                                icon="delete_outline",
                                                icon_size=19,
                                                icon_color="#C85A53",
                                                tooltip="Eliminar",
                                                on_click=make_delete(item["id"]),
                                            ),
                                        ],
                                    ),
                                ],
                            ),
                            ft.Text(item["nombre"], size=15, weight=ft.FontWeight.BOLD, color=p["text"]),
                            ft.Text(item.get("notas", ""), size=12, color=p["muted"]),
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                controls=[
                                    ft.Text(f"Costo: {fmt_cop(item['costo'])}", size=12, color=p["muted"]),
                                    ft.Text(f"Ganancia: {fmt_cop(ganancia_pieza)}", size=12, color=p["primary"], weight=ft.FontWeight.W_600),
                                    ft.Text(fmt_cop(item["precio"]), size=15, weight=ft.FontWeight.BOLD, color=p["accent"]),
                                ],
                            ),
                        ],
                    ),
                )
            )

        if not filtrados:
            items_col.controls.append(ft.Text("No hay piezas que coincidan con tu búsqueda.", color=p["muted"], size=13))

        return ft.Column(
            scroll=ft.ScrollMode.AUTO,
            spacing=10,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Text("Catálogo Duque Artes", size=16, weight=ft.FontWeight.BOLD, color=p["text"]),
                        ft.ElevatedButton(
                            "Nueva Pieza",
                            icon="add",
                            bgcolor=p["primary"],
                            color="#FFFFFF",
                            on_click=open_add_catalogo,
                        ),
                    ],
                ),
                items_col,
            ],
        )

    # ------------------------------------------
    # VISTA 3: PEDIDOS CON ANTICIPOS
    # ------------------------------------------
    def build_pedidos_view() -> ft.Control:
        p = palette()

        def open_new_pedido(e=None):
            cli_tf = ft.TextField(label="Nombre del cliente", border_radius=10)
            pieza_tf = ft.TextField(label="Pieza encargada", border_radius=10)
            fecha_tf = ft.TextField(
                label="Fecha entrega (AAAA-MM-DD)",
                value=datetime.now().strftime("%Y-%m-%d"),
                border_radius=10,
            )
            total_tf = ft.TextField(label="Valor total ($)", keyboard_type=ft.KeyboardType.NUMBER, border_radius=10)
            ant_tf = ft.TextField(label="Anticipo inicial ($)", value="0", keyboard_type=ft.KeyboardType.NUMBER, border_radius=10)

            def save_ped(_):
                try:
                    tot = float(total_tf.value or 0)
                except ValueError:
                    tot = 0.0
                try:
                    ant = float(ant_tf.value or 0)
                except ValueError:
                    ant = 0.0
                cli = (cli_tf.value or "").strip() or "Cliente"
                pza = (pieza_tf.value or "").strip() or "Encargo artesanal"
                state["pedidos"].insert(
                    0,
                    {
                        "id": str(uuid.uuid4())[:8],
                        "cliente": cli,
                        "pieza": pza,
                        "fecha_entrega": fecha_tf.value or datetime.now().strftime("%Y-%m-%d"),
                        "total": round(tot),
                        "anticipo": round(ant),
                        "estado": "En proceso",
                    },
                )
                if ant > 0:
                    state["finanzas"].insert(
                        0,
                        {
                            "id": str(uuid.uuid4())[:8],
                            "tipo": "Ingreso",
                            "concepto": f"Anticipo {pza} ({cli})",
                            "monto": round(ant),
                            "fecha": datetime.now().strftime("%Y-%m-%d"),
                        },
                    )
                autosave()
                close_dialog(dlg)
                refresh_body()
                show_toast("Pedido registrado")

            dlg = ft.AlertDialog(
                modal=True,
                title=ft.Text("Registrar Pedido", size=16, weight=ft.FontWeight.BOLD),
                content=ft.Column(tight=True, spacing=8, controls=[cli_tf, pieza_tf, fecha_tf, total_tf, ant_tf]),
                actions=[
                    ft.TextButton("Cancelar", on_click=lambda _: close_dialog(dlg)),
                    ft.ElevatedButton("Guardar", bgcolor=p["primary"], color="#FFFFFF", on_click=save_ped),
                ],
            )
            open_dialog(dlg)

        pedidos_col = ft.Column(spacing=10)
        filtrados = [
            ped
            for ped in state["pedidos"]
            if matches_search(ped["cliente"], ped["pieza"], ped["estado"])
        ]

        for ped in filtrados:
            saldo = max(0, ped["total"] - ped["anticipo"])

            def make_abonar(pedido_obj):
                def _abonar(_):
                    abono_tf = ft.TextField(
                        label="Monto a abonar ($)",
                        value=str(saldo),
                        keyboard_type=ft.KeyboardType.NUMBER,
                        border_radius=10,
                    )

                    def confirmar_abono(__):
                        try:
                            val = float(abono_tf.value or 0)
                        except ValueError:
                            val = 0.0
                        if val > 0:
                            pedido_obj["anticipo"] = round(pedido_obj["anticipo"] + val)
                            if pedido_obj["anticipo"] >= pedido_obj["total"]:
                                pedido_obj["estado"] = "Entregado y Pagado"
                            state["finanzas"].insert(
                                0,
                                {
                                    "id": str(uuid.uuid4())[:8],
                                    "tipo": "Ingreso",
                                    "concepto": f"Abono {pedido_obj['pieza']} ({pedido_obj['cliente']})",
                                    "monto": round(val),
                                    "fecha": datetime.now().strftime("%Y-%m-%d"),
                                },
                            )
                            autosave()
                            close_dialog(dlg_abono)
                            refresh_body()
                            show_toast("Abono sumado a Finanzas ✓")

                    dlg_abono = ft.AlertDialog(
                        modal=True,
                        title=ft.Text("Registrar Abono / Saldo", size=16, weight=ft.FontWeight.BOLD),
                        content=abono_tf,
                        actions=[
                            ft.TextButton("Cancelar", on_click=lambda __: close_dialog(dlg_abono)),
                            ft.ElevatedButton("Registrar", bgcolor=p["primary"], color="#FFFFFF", on_click=confirmar_abono),
                        ],
                    )
                    open_dialog(dlg_abono)

                return _abonar

            def make_del_ped(pid):
                return lambda _: (
                    state.update({"pedidos": [x for x in state["pedidos"] if x["id"] != pid]}),
                    autosave(),
                    refresh_body(),
                )

            badge_color = p["primary"] if saldo == 0 else p["accent"]

            pedidos_col.controls.append(
                ft.Container(
                    padding=12,
                    bgcolor=p["card"],
                    border_radius=12,
                    border=ft.border.all(1, p["border"]),
                    content=ft.Column(
                        spacing=6,
                        controls=[
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                controls=[
                                    ft.Text(ped["cliente"], size=15, weight=ft.FontWeight.BOLD, color=p["text"]),
                                    ft.Container(
                                        padding=ft.padding.symmetric(horizontal=8, vertical=3),
                                        bgcolor=badge_color,
                                        border_radius=6,
                                        content=ft.Text(ped["estado"], size=11, color="#FFFFFF", weight=ft.FontWeight.BOLD),
                                    ),
                                ],
                            ),
                            ft.Text(f"Pieza: {ped['pieza']}", size=13, color=p["text"]),
                            ft.Text(f"Entrega: {ped['fecha_entrega']}", size=12, color=p["muted"]),
                            ft.Divider(height=4, color=p["border"]),
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                controls=[
                                    ft.Text(f"Total: {fmt_cop(ped['total'])}", size=12, color=p["text"]),
                                    ft.Text(f"Anticipo: {fmt_cop(ped['anticipo'])}", size=12, color=p["primary"], weight=ft.FontWeight.W_600),
                                    ft.Text(f"Saldo: {fmt_cop(saldo)}", size=13, color="#C85A53" if saldo > 0 else p["primary"], weight=ft.FontWeight.BOLD),
                                ],
                            ),
                            ft.Row(
                                alignment=ft.MainAxisAlignment.END,
                                controls=[
                                    ft.TextButton(
                                        "Registrar Abono",
                                        icon="payments",
                                        on_click=make_abonar(ped),
                                    ),
                                    ft.IconButton(
                                        icon="delete_outline",
                                        icon_size=19,
                                        icon_color="#C85A53",
                                        on_click=make_del_ped(ped["id"]),
                                    ),
                                ],
                            ),
                        ],
                    ),
                )
            )

        if not filtrados:
            pedidos_col.controls.append(ft.Text("No hay pedidos registrados con ese filtro.", color=p["muted"], size=13))

        return ft.Column(
            scroll=ft.ScrollMode.AUTO,
            spacing=10,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Text("Pedidos y Anticipos", size=16, weight=ft.FontWeight.BOLD, color=p["text"]),
                        ft.ElevatedButton(
                            "Nuevo Pedido",
                            icon="add",
                            bgcolor=p["primary"],
                            color="#FFFFFF",
                            on_click=open_new_pedido,
                        ),
                    ],
                ),
                pedidos_col,
            ],
        )

    # ------------------------------------------
    # VISTA 4: FINANZAS
    # ------------------------------------------
    def build_finanzas_view() -> ft.Control:
        p = palette()
        ingresos = sum(m["monto"] for m in state["finanzas"] if m["tipo"] == "Ingreso")
        gastos = sum(m["monto"] for m in state["finanzas"] if m["tipo"] == "Gasto")
        balance = ingresos - gastos

        def open_movimiento(tipo_default: str):
            def _open(_):
                tipo_dd = ft.Dropdown(
                    label="Tipo de movimiento",
                    value=tipo_default,
                    options=[ft.dropdown.Option("Ingreso"), ft.dropdown.Option("Gasto")],
                    border_radius=10,
                )
                conc_tf = ft.TextField(label="Concepto (ej. Venta cuadro / Compra madera)", border_radius=10)
                monto_tf = ft.TextField(label="Monto ($)", keyboard_type=ft.KeyboardType.NUMBER, border_radius=10)

                def save_mov(__):
                    try:
                        m = float(monto_tf.value or 0)
                    except ValueError:
                        m = 0.0
                    if m <= 0:
                        show_toast("Ingresa un monto mayor a 0")
                        return
                    state["finanzas"].insert(
                        0,
                        {
                            "id": str(uuid.uuid4())[:8],
                            "tipo": tipo_dd.value or tipo_default,
                            "concepto": (conc_tf.value or "").strip() or tipo_default,
                            "monto": round(m),
                            "fecha": datetime.now().strftime("%Y-%m-%d"),
                        },
                    )
                    autosave()
                    close_dialog(dlg)
                    refresh_body()
                    show_toast("Movimiento guardado")

                dlg = ft.AlertDialog(
                    modal=True,
                    title=ft.Text(f"Registrar {tipo_default}", size=16, weight=ft.FontWeight.BOLD),
                    content=ft.Column(tight=True, spacing=8, controls=[tipo_dd, conc_tf, monto_tf]),
                    actions=[
                        ft.TextButton("Cancelar", on_click=lambda __: close_dialog(dlg)),
                        ft.ElevatedButton("Guardar", bgcolor=p["primary"], color="#FFFFFF", on_click=save_mov),
                    ],
                )
                open_dialog(dlg)

            return _open

        movs_col = ft.Column(spacing=8)
        filtrados = [
            m
            for m in state["finanzas"]
            if matches_search(m["concepto"], m["tipo"], m["fecha"])
        ]

        for mov in filtrados:
            es_ing = mov["tipo"] == "Ingreso"

            def make_del_mov(mid):
                return lambda _: (
                    state.update({"finanzas": [x for x in state["finanzas"] if x["id"] != mid]}),
                    autosave(),
                    refresh_body(),
                )

            movs_col.controls.append(
                ft.Container(
                    padding=10,
                    bgcolor=p["card"],
                    border_radius=10,
                    border=ft.border.all(1, p["border"]),
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Column(
                                spacing=2,
                                expand=True,
                                controls=[
                                    ft.Text(mov["concepto"], size=13, weight=ft.FontWeight.W_600, color=p["text"]),
                                    ft.Text(f"{mov['tipo']} · {mov['fecha']}", size=11, color=p["muted"]),
                                ],
                            ),
                            ft.Text(
                                f"{'+' if es_ing else '-'} {fmt_cop(mov['monto'])}",
                                size=13,
                                weight=ft.FontWeight.BOLD,
                                color=p["primary"] if es_ing else "#C85A53",
                            ),
                            ft.IconButton(
                                icon="delete_outline",
                                icon_size=18,
                                icon_color=p["muted"],
                                on_click=make_del_mov(mov["id"]),
                            ),
                        ],
                    ),
                )
            )

        return ft.Column(
            scroll=ft.ScrollMode.AUTO,
            spacing=10,
            controls=[
                ft.Row(
                    spacing=8,
                    controls=[
                        ft.Container(
                            expand=True,
                            padding=10,
                            bgcolor=p["card"],
                            border_radius=12,
                            border=ft.border.all(1, p["border"]),
                            content=ft.Column(
                                spacing=2,
                                controls=[
                                    ft.Text("Ingresos", size=11, color=p["muted"]),
                                    ft.Text(fmt_cop(ingresos), size=14, weight=ft.FontWeight.BOLD, color=p["primary"]),
                                ],
                            ),
                        ),
                        ft.Container(
                            expand=True,
                            padding=10,
                            bgcolor=p["card"],
                            border_radius=12,
                            border=ft.border.all(1, p["border"]),
                            content=ft.Column(
                                spacing=2,
                                controls=[
                                    ft.Text("Gastos", size=11, color=p["muted"]),
                                    ft.Text(fmt_cop(gastos), size=14, weight=ft.FontWeight.BOLD, color="#C85A53"),
                                ],
                            ),
                        ),
                        ft.Container(
                            expand=True,
                            padding=10,
                            bgcolor=p["primary_light"],
                            border_radius=12,
                            border=ft.border.all(1, p["primary"]),
                            content=ft.Column(
                                spacing=2,
                                controls=[
                                    ft.Text("Ganancia Neta", size=11, color=p["text"]),
                                    ft.Text(fmt_cop(balance), size=14, weight=ft.FontWeight.BOLD, color=p["text"]),
                                ],
                            ),
                        ),
                    ],
                ),
                ft.Row(
                    spacing=8,
                    controls=[
                        ft.ElevatedButton(
                            "+ Ingreso",
                            bgcolor=p["primary"],
                            color="#FFFFFF",
                            expand=True,
                            on_click=open_movimiento("Ingreso"),
                        ),
                        ft.ElevatedButton(
                            "+ Gasto",
                            bgcolor=p["accent"],
                            color="#FFFFFF",
                            expand=True,
                            on_click=open_movimiento("Gasto"),
                        ),
                    ],
                ),
                movs_col,
            ],
        )

    # ------------------------------------------
    # VISTA 5: INSUMOS
    # ------------------------------------------
    def build_insumos_view() -> ft.Control:
        p = palette()

        def open_add_insumo(e=None):
            nom_tf = ft.TextField(label="Nombre del material", border_radius=10)
            cat_dd = ft.Dropdown(
                label="Tipo",
                value="Pintura",
                options=[
                    ft.dropdown.Option("Pintura"),
                    ft.dropdown.Option("Madera"),
                    ft.dropdown.Option("Restauración"),
                    ft.dropdown.Option("Acabado"),
                    ft.dropdown.Option("Herramientas"),
                ],
                border_radius=10,
            )
            costo_tf = ft.TextField(label="Costo compra ($)", keyboard_type=ft.KeyboardType.NUMBER, border_radius=10)
            unid_tf = ft.TextField(
                label="Usos / Unidades por compra",
                value="1",
                keyboard_type=ft.KeyboardType.NUMBER,
                border_radius=10,
            )
            stock_tf = ft.TextField(
                label="Cantidad disponible",
                value="1",
                keyboard_type=ft.KeyboardType.NUMBER,
                border_radius=10,
            )

            def save_ins(_):
                if not (nom_tf.value or "").strip():
                    show_toast("Escribe el nombre del insumo")
                    return
                try:
                    c = float(costo_tf.value or 0)
                except ValueError:
                    c = 0.0
                try:
                    u = max(1, int(float(unid_tf.value or 1)))
                except ValueError:
                    u = 1
                try:
                    st = max(0, int(float(stock_tf.value or 1)))
                except ValueError:
                    st = 1

                state["insumos"].insert(
                    0,
                    {
                        "id": str(uuid.uuid4())[:8],
                        "nombre": nom_tf.value.strip(),
                        "categoria": cat_dd.value or "Pintura",
                        "costo_paquete": round(c),
                        "unidades": u,
                        "stock": st,
                    },
                )
                autosave()
                close_dialog(dlg)
                refresh_body()
                show_toast("Insumo agregado al banco")

            dlg = ft.AlertDialog(
                modal=True,
                title=ft.Text("Nuevo Insumo", size=16, weight=ft.FontWeight.BOLD),
                content=ft.Column(tight=True, spacing=8, controls=[nom_tf, cat_dd, costo_tf, unid_tf, stock_tf]),
                actions=[
                    ft.TextButton("Cancelar", on_click=lambda _: close_dialog(dlg)),
                    ft.ElevatedButton("Guardar", bgcolor=p["primary"], color="#FFFFFF", on_click=save_ins),
                ],
            )
            open_dialog(dlg)

        ins_col = ft.Column(spacing=8)
        filtrados = [
            ins
            for ins in state["insumos"]
            if matches_search(ins["nombre"], ins["categoria"])
        ]

        for ins in filtrados:
            unit_cost = ins["costo_paquete"] / max(1, ins["unidades"])

            def make_del_ins(iid):
                return lambda _: (
                    state.update({"insumos": [x for x in state["insumos"] if x["id"] != iid]}),
                    autosave(),
                    refresh_body(),
                )

            ins_col.controls.append(
                ft.Container(
                    padding=12,
                    bgcolor=p["card"],
                    border_radius=12,
                    border=ft.border.all(1, p["border"]),
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Column(
                                spacing=3,
                                expand=True,
                                controls=[
                                    ft.Text(ins["nombre"], size=14, weight=ft.FontWeight.BOLD, color=p["text"]),
                                    ft.Text(
                                        f"{ins['categoria']} · Paquete: {fmt_cop(ins['costo_paquete'])} ({ins['unidades']} usos)",
                                        size=11,
                                        color=p["muted"],
                                    ),
                                    ft.Text(
                                        f"Costo unitario: {fmt_cop(unit_cost)} · Stock: {ins['stock']}",
                                        size=12,
                                        weight=ft.FontWeight.W_600,
                                        color=p["primary"],
                                    ),
                                ],
                            ),
                            ft.IconButton(
                                icon="delete_outline",
                                icon_size=19,
                                icon_color="#C85A53",
                                on_click=make_del_ins(ins["id"]),
                            ),
                        ],
                    ),
                )
            )

        return ft.Column(
            scroll=ft.ScrollMode.AUTO,
            spacing=10,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Text("Banco de Insumos", size=16, weight=ft.FontWeight.BOLD, color=p["text"]),
                        ft.ElevatedButton(
                            "Nuevo Insumo",
                            icon="add",
                            bgcolor=p["primary"],
                            color="#FFFFFF",
                            on_click=open_add_insumo,
                        ),
                    ],
                ),
                ins_col,
            ],
        )

    # ==========================================
    # NAVEGACIÓN Y RENDER GENERAL
    # ==========================================
    def refresh_body():
        tab = active_tab[0]
        if tab == "cotizar":
            body_container.content = build_cotizar_view()
        elif tab == "catalogo":
            body_container.content = build_catalogo_view()
        elif tab == "pedidos":
            body_container.content = build_pedidos_view()
        elif tab == "finanzas":
            body_container.content = build_finanzas_view()
        else:
            body_container.content = build_insumos_view()
        build_nav()
        page.update()

    def build_nav():
        p = palette()
        tabs_meta = [
            ("cotizar", "Cotizar", "calculate"),
            ("catalogo", "Catálogo", "storefront"),
            ("pedidos", "Pedidos", "receipt_long"),
            ("finanzas", "Finanzas", "account_balance_wallet"),
            ("insumos", "Insumos", "inventory_2"),
        ]
        nav_buttons = []
        for key, label, icon_name in tabs_meta:
            is_active = active_tab[0] == key

            def make_switch(k):
                return lambda _: (active_tab.__setitem__(0, k), refresh_body())

            nav_buttons.append(
                ft.Container(
                    expand=True,
                    padding=ft.padding.symmetric(vertical=8, horizontal=2),
                    bgcolor=p["primary_light"] if is_active else "transparent",
                    border_radius=10,
                    on_click=make_switch(key),
                    content=ft.Column(
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=2,
                        controls=[
                            ft.Icon(
                                name=icon_name,
                                size=20,
                                color=p["primary"] if is_active else p["muted"],
                            ),
                            ft.Text(
                                label,
                                size=10,
                                weight=ft.FontWeight.BOLD if is_active else ft.FontWeight.NORMAL,
                                color=p["primary"] if is_active else p["muted"],
                            ),
                        ],
                    ),
                )
            )
        nav_container.bgcolor = p["card"]
        nav_container.border = ft.border.only(top=ft.BorderSide(1, p["border"]))
        nav_container.padding = ft.padding.symmetric(horizontal=6, vertical=6)
        nav_container.content = ft.Row(spacing=4, controls=nav_buttons)

    def on_search_change(e):
        search_query[0] = e.control.value or ""
        refresh_body()

    def render_app():
        p = palette()
        page.bgcolor = p["bg"]
        save_badge.color = p["primary"]

        header = ft.Container(
            bgcolor=p["card"],
            padding=ft.padding.only(left=14, right=10, top=14, bottom=10),
            border=ft.border.only(bottom=ft.BorderSide(1, p["border"])),
            content=ft.Column(
                spacing=8,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Column(
                                spacing=1,
                                controls=[
                                    ft.Text("Duque Artes", size=20, weight=ft.FontWeight.BOLD, color=p["text"]),
                                    save_badge,
                                ],
                            ),
                            ft.IconButton(
                                icon="settings",
                                icon_color=p["primary"],
                                tooltip="Guía de ayuda y tema",
                                on_click=open_settings_guide,
                            ),
                        ],
                    ),
                    ft.TextField(
                        hint_text="Buscar pieza, cliente, insumo o movimiento...",
                        value=search_query[0],
                        prefix_icon="search",
                        height=40,
                        text_size=13,
                        content_padding=ft.padding.symmetric(horizontal=12, vertical=0),
                        border_radius=12,
                        bgcolor=p["soft"],
                        border_color="transparent",
                        on_change=on_search_change,
                    ),
                ],
            ),
        )

        page.controls.clear()
        page.add(
            ft.Column(
                expand=True,
                spacing=0,
                controls=[header, body_container, nav_container],
            )
        )
        refresh_body()

    render_app()


if __name__ == "__main__":
    if hasattr(ft, "run"):
        ft.run(main)
    else:
        ft.app(target=main)
