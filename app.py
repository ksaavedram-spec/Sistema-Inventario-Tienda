
import gradio as gr
import json
import os
from collections import deque
from datetime import datetime

# ==========================================
# SISTEMA DE INVENTARIO PARA UNA TIENDA
# ==========================================

ARCHIVO = "inventario.json"

# Estructuras de datos
productos = []
movimientos = deque(maxlen=1000)


# ==========================================
# GUARDAR Y CARGAR INFORMACION
# ==========================================

def guardar_datos():
    datos = {
        "productos": productos,
        "movimientos": list(movimientos)
    }

    with open(ARCHIVO, "w", encoding="utf-8") as archivo:
        json.dump(datos, archivo, indent=4, ensure_ascii=False)


def cargar_datos():
    global productos, movimientos

    if os.path.exists(ARCHIVO):
        try:
            with open(ARCHIVO, "r", encoding="utf-8") as archivo:
                datos = json.load(archivo)

            productos = datos.get("productos", [])
            movimientos = deque(
                datos.get("movimientos", []),
                maxlen=1000
            )
        except (json.JSONDecodeError, OSError):
            productos = []
            movimientos = deque(maxlen=1000)


# ==========================================
# MOSTRAR PRODUCTOS EN LA TABLA
# ==========================================

def tabla_productos(lista=None):
    if lista is None:
        lista = productos

    return [
        [
            p["codigo"],
            p["nombre"],
            p["precio"],
            p["cantidad"]
        ]
        for p in lista
    ]


def tabla_movimientos():
    return [
        [
            m["fecha"],
            m["tipo"],
            m["codigo"],
            m["cantidad"]
        ]
        for m in movimientos
    ]


# ==========================================
# REGISTRAR PRODUCTOS
# ==========================================

def registrar_producto(codigo, nombre, precio, cantidad):

    codigo = str(codigo).strip()
    nombre = str(nombre).strip()

    if not codigo or not nombre:
        return "Complete todos los campos.", tabla_productos()

    if precio is None or cantidad is None:
        return "Ingrese el precio y la cantidad.", tabla_productos()

    if precio < 0 or cantidad < 0:
        return "El precio y la cantidad no pueden ser negativos.", tabla_productos()

    for producto in productos:
        if producto["codigo"] == codigo:
            return "Ya existe un producto con ese código.", tabla_productos()

    nuevo_producto = {
        "codigo": codigo,
        "nombre": nombre,
        "precio": float(precio),
        "cantidad": int(cantidad)
    }

    productos.append(nuevo_producto)

    guardar_datos()

    return "Producto registrado correctamente.", tabla_productos()


# ==========================================
# BUSCAR PRODUCTOS
# ==========================================

def buscar_producto(busqueda):

    busqueda = str(busqueda).strip().lower()

    if not busqueda:
        return tabla_productos(), "Mostrando todos los productos."

    encontrados = []

    for producto in productos:
        if (
            busqueda in producto["codigo"].lower()
            or busqueda in producto["nombre"].lower()
        ):
            encontrados.append(producto)

    if encontrados:
        return tabla_productos(encontrados), "Productos encontrados."

    return [], "No se encontraron productos."


# ==========================================
# MODIFICAR PRODUCTOS
# ==========================================

def modificar_producto(codigo, nombre, precio, cantidad):

    codigo = str(codigo).strip()
    nombre = str(nombre).strip()

    for producto in productos:

        if producto["codigo"] == codigo:

            if not nombre:
                return "Ingrese el nombre del producto.", tabla_productos()

            if precio is None or cantidad is None:
                return "Ingrese el precio y la cantidad.", tabla_productos()

            if precio < 0 or cantidad < 0:
                return "Los valores no pueden ser negativos.", tabla_productos()

            producto["nombre"] = nombre
            producto["precio"] = float(precio)
            producto["cantidad"] = int(cantidad)

            guardar_datos()

            return "Producto actualizado correctamente.", tabla_productos()

    return "No existe un producto con ese código.", tabla_productos()


# ==========================================
# ELIMINAR PRODUCTOS
# ==========================================

def eliminar_producto(codigo):

    codigo = str(codigo).strip()

    for producto in productos:

        if producto["codigo"] == codigo:

            productos.remove(producto)

            guardar_datos()

            return "Producto eliminado correctamente.", tabla_productos()

    return "No se encontró el producto.", tabla_productos()


# ==========================================
# REGISTRAR ENTRADAS Y SALIDAS
# ==========================================

def registrar_movimiento(tipo, codigo, cantidad):

    codigo = str(codigo).strip()

    if cantidad is None or cantidad <= 0:
        return "Ingrese una cantidad válida.", tabla_productos(), tabla_movimientos()

    for producto in productos:

        if producto["codigo"] == codigo:

            cantidad = int(cantidad)

            if tipo == "Entrada":

                producto["cantidad"] += cantidad

            elif tipo == "Salida":

                if cantidad > producto["cantidad"]:
                    return (
                        "No hay suficiente existencia.",
                        tabla_productos(),
                        tabla_movimientos()
                    )

                producto["cantidad"] -= cantidad

            movimiento = {
                "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "tipo": tipo,
                "codigo": codigo,
                "cantidad": cantidad
            }

            movimientos.append(movimiento)

            guardar_datos()

            return (
                f"{tipo} registrada correctamente.",
                tabla_productos(),
                tabla_movimientos()
            )

    return "Producto no encontrado.", tabla_productos(), tabla_movimientos()


# ==========================================
# CONSULTAR PRODUCTOS CON POCO INVENTARIO
# ==========================================

def consultar_bajo_stock(limite):

    if limite is None or limite < 0:
        return [], "Ingrese un límite válido."

    encontrados = []

    for producto in productos:

        if producto["cantidad"] <= int(limite):
            encontrados.append(producto)

    if encontrados:
        return tabla_productos(encontrados), "Productos con pocas unidades."

    return [], "No hay productos con pocas unidades."


# ==========================================
# INICIAR CARGA DE DATOS
# ==========================================

cargar_datos()


# ==========================================
# INTERFAZ GRAFICA
# ==========================================

with gr.Blocks(title="Sistema de Inventario") as aplicacion:

    gr.Markdown(
        """
        # SISTEMA DE INVENTARIO PARA UNA TIENDA

        Administra los productos, consulta existencias
        y controla las entradas y salidas de mercancía.
        """
    )

    with gr.Tab("Registrar producto"):

        gr.Markdown("### Datos del producto")

        codigo_reg = gr.Textbox(label="Código del producto")
        nombre_reg = gr.Textbox(label="Nombre del producto")
        precio_reg = gr.Number(label="Precio", minimum=0)
        cantidad_reg = gr.Number(label="Cantidad", minimum=0, precision=0)

        boton_registrar = gr.Button("Registrar producto")

        estado_reg = gr.Textbox(label="Resultado", interactive=False)

        tabla_reg = gr.Dataframe(
            headers=["Código", "Nombre", "Precio", "Cantidad"],
            value=tabla_productos(),
            interactive=False
        )

        boton_registrar.click(
            registrar_producto,
            inputs=[
                codigo_reg,
                nombre_reg,
                precio_reg,
                cantidad_reg
            ],
            outputs=[estado_reg, tabla_reg]
        )

    # --------------------------------------

    with gr.Tab("Consultar productos"):

        gr.Markdown("### Buscar productos")

        busqueda = gr.Textbox(
            label="Ingrese código o nombre del producto"
        )

        boton_buscar = gr.Button("Buscar")

        boton_mostrar = gr.Button("Mostrar todos")

        estado_busqueda = gr.Textbox(
            label="Resultado",
            interactive=False
        )

        tabla_busqueda = gr.Dataframe(
            headers=["Código", "Nombre", "Precio", "Cantidad"],
            interactive=False
        )

        boton_buscar.click(
            buscar_producto,
            inputs=busqueda,
            outputs=[tabla_busqueda, estado_busqueda]
        )

        boton_mostrar.click(
            lambda: (tabla_productos(), "Inventario completo."),
            outputs=[tabla_busqueda, estado_busqueda]
        )

    # --------------------------------------

    with gr.Tab("Modificar producto"):

        gr.Markdown("### Actualizar información")

        codigo_mod = gr.Textbox(label="Código del producto")
        nombre_mod = gr.Textbox(label="Nuevo nombre")
        precio_mod = gr.Number(label="Nuevo precio", minimum=0)
        cantidad_mod = gr.Number(
            label="Nueva cantidad",
            minimum=0,
            precision=0
        )

        boton_modificar = gr.Button("Actualizar producto")

        estado_mod = gr.Textbox(label="Resultado", interactive=False)

        tabla_mod = gr.Dataframe(
            headers=["Código", "Nombre", "Precio", "Cantidad"],
            value=tabla_productos(),
            interactive=False
        )

        boton_modificar.click(
            modificar_producto,
            inputs=[
                codigo_mod,
                nombre_mod,
                precio_mod,
                cantidad_mod
            ],
            outputs=[estado_mod, tabla_mod]
        )

    # --------------------------------------

    with gr.Tab("Eliminar producto"):

        gr.Markdown("### Eliminar un producto")

        codigo_eliminar = gr.Textbox(
            label="Código del producto que desea eliminar"
        )

        boton_eliminar = gr.Button("Eliminar producto")

        estado_eliminar = gr.Textbox(
            label="Resultado",
            interactive=False
        )

        tabla_eliminar = gr.Dataframe(
            headers=["Código", "Nombre", "Precio", "Cantidad"],
            value=tabla_productos(),
            interactive=False
        )

        boton_eliminar.click(
            eliminar_producto,
            inputs=codigo_eliminar,
            outputs=[estado_eliminar, tabla_eliminar]
        )

    # --------------------------------------

    with gr.Tab("Entradas y salidas"):

        gr.Markdown("### Movimientos del inventario")

        tipo_movimiento = gr.Radio(
            choices=["Entrada", "Salida"],
            value="Entrada",
            label="Tipo de movimiento"
        )

        codigo_mov = gr.Textbox(label="Código del producto")

        cantidad_mov = gr.Number(
            label="Cantidad",
            minimum=1,
            precision=0
        )

        boton_movimiento = gr.Button("Registrar movimiento")

        estado_mov = gr.Textbox(
            label="Resultado",
            interactive=False
        )

        gr.Markdown("### Inventario actualizado")

        tabla_mov_productos = gr.Dataframe(
            headers=["Código", "Nombre", "Precio", "Cantidad"],
            value=tabla_productos(),
            interactive=False
        )

        gr.Markdown("### Historial de movimientos")

        tabla_historial = gr.Dataframe(
            headers=["Fecha", "Tipo", "Código", "Cantidad"],
            value=tabla_movimientos(),
            interactive=False
        )

        boton_movimiento.click(
            registrar_movimiento,
            inputs=[
                tipo_movimiento,
                codigo_mov,
                cantidad_mov
            ],
            outputs=[
                estado_mov,
                tabla_mov_productos,
                tabla_historial
            ]
        )

    # --------------------------------------

    with gr.Tab("Poco inventario"):

        gr.Markdown("### Consultar productos con pocas unidades")

        limite_stock = gr.Number(
            label="Mostrar productos con cantidad igual o menor a:",
            value=5,
            minimum=0,
            precision=0
        )

        boton_stock = gr.Button("Consultar inventario bajo")

        estado_stock = gr.Textbox(
            label="Resultado",
            interactive=False
        )

        tabla_stock = gr.Dataframe(
            headers=["Código", "Nombre", "Precio", "Cantidad"],
            interactive=False
        )

        boton_stock.click(
            consultar_bajo_stock,
            inputs=limite_stock,
            outputs=[tabla_stock, estado_stock]
        )


# ==========================================
# EJECUTAR EL SISTEMA
# ==========================================

aplicacion.launch(share=True)
