import math
import tkinter as tk
from tkinter import ttk

# ==========================================
# PALETA DE COLORES PASTEL (Aesthetic Sage)
# ==========================================
COLOR_BG = "#F4F6F8"          # Fondo principal (Gris neutro suave)
COLOR_CARD = "#FFFFFF"        # Fondo de las tarjetas/contenedores (Blanco puro)
COLOR_HEADER = "#E5ECE9"      # Encabezado (Verde salvia muy claro)
COLOR_TEXT_MAIN = "#2D3748"   # Texto principal (Gris oscuro suave)
COLOR_TEXT_MUTED = "#718096"  # Texto secundario/etiquetas
COLOR_ACCENT = "#7BA493"      # Color de acento/botón (Verde salvia pastel)
COLOR_ACCENT_HOVER = "#6B9382"# Botón al pasar el mouse
COLOR_RESULT_BG = "#F0F7F4"   # Fondo de la caja de resultado
COLOR_BORDER = "#E2E8F0"      # Borde sutil
COLOR_ERROR = "#D9534F"       # Rojo pastel para errores

# Tasas de referencia iniciales (pesos por 1 unidad de moneda destino; editables en la UI)
TASAS_MONEDA_DEFECTO = {
    "Pesos a Dólares (USD)": 1000.0,
    "Pesos a Reales (BRL)": 200.0,
    "Pesos a Euros (EUR)": 1100.0,
}

# Copia mutable para recordar los cambios realizados durante la sesión
tasas_sesion = TASAS_MONEDA_DEFECTO.copy()

# Diccionario con las categorías y sus funciones de conversión
CONVERSIONES = {
    "Longitud": {
        "m a km": lambda x: x / 1000,
        "m a millas": lambda x: x * 0.000621371,
        "cm a pulg": lambda x: x / 2.54,
        "m a pies": lambda x: x * 3.28084,
    },
    "Temperatura": {
        "Celsius a Fahrenheit": lambda x: (x * 9 / 5) + 32,
        "Celsius a Kelvin": lambda x: x + 273.15,
    },
    "Masa": {
        "kg a lb": lambda x: x * 2.20462,
        "gr a onzas": lambda x: x / 28.3495,
        "Tn a kg": lambda x: x * 1000,
    },
    "Velocidad": {
        "km/h a mph": lambda x: x * 0.621371,
        "km/h a m/s": lambda x: x / 3.6,
        "km/h a nudos": lambda x: x / 1.852,
    },
    "Volumen": {
        "Litros a galones": lambda x: x * 0.264172,
        "Litros a pies cúbicos": lambda x: x * 0.0353147,
    },
    "Monedas": {
        "Pesos a Dólares (USD)": lambda x, tasa: x / tasa,
        "Pesos a Reales (BRL)": lambda x, tasa: x / tasa,
        "Pesos a Euros (EUR)": lambda x, tasa: x / tasa,
    },
    "Informática": {
        "B a KB": lambda x: x / 1024,
        "B a MB": lambda x: x / (1024**2),
        "B a GB": lambda x: x / (1024**3),
        "KB a MB": lambda x: x / 1024,
        "MB a GB": lambda x: x / 1024,
    },
}

ultimo_resultado_valido = None


def parsear_numero(texto: str) -> float:
    """Convierte texto con punto o coma decimal a float finito."""
    limpio = texto.replace(",", ".").strip()
    if not limpio:
        raise ValueError("Entrada vacía")
    numero = float(limpio)
    if not math.isfinite(numero):
        raise ValueError("Número no finito (NaN o Inf)")
    return numero


def formatear_resultado(valor: float) -> str:
    """Evita mostrar 0.0000 en valores pequeños distintos de cero."""
    if valor == 0:
        return "0.0000"
    magnitud = abs(valor)
    if magnitud < 0.0001:
        return f"{valor:.6g}"
    if magnitud < 1:
        return f"{valor:.6f}".rstrip("0").rstrip(".")
    return f"{valor:,.4f}"


# ==========================================
# LÓGICA DE CONVERSIÓN Y ACCIONES
# ==========================================
def guardar_tasa_actual(event=None):
    """Guarda en memoria la tasa actual si es válida y la categoría es Monedas."""
    if combo_categoria.get() != "Monedas":
        return
    conversion = combo_conversion.get()
    if conversion not in tasas_sesion:
        return
    try:
        tasa = parsear_numero(entry_tasa.get())
        if tasa > 0:
            tasas_sesion[conversion] = tasa
    except ValueError:
        pass


def actualizar_campo_tasa(event=None):
    """Muestra u oculta el campo editable de tasa según categoría y conversión."""
    categoria = combo_categoria.get()
    conversion = combo_conversion.get()

    if categoria == "Monedas" and conversion in tasas_sesion:
        entry_tasa.delete(0, tk.END)
        entry_tasa.insert(0, str(tasas_sesion[conversion]))
        tasa_frame.pack(fill="x", pady=(0, 15), before=lbl_val)
    else:
        tasa_frame.pack_forget()


def restaurar_tasas_defecto():
    """Restaura todas las tasas de moneda a sus valores iniciales."""
    global tasas_sesion
    tasas_sesion = TASAS_MONEDA_DEFECTO.copy()
    actualizar_campo_tasa()
    lbl_estado.config(text="↺ Tasas de moneda restauradas", fg=COLOR_ACCENT)


def copiar_resultado():
    """Copia el último resultado válido al portapapeles."""
    if not ultimo_resultado_valido:
        lbl_estado.config(
            text="⚠ No hay un resultado válido para copiar",
            fg=COLOR_ERROR,
        )
        return
    root.clipboard_clear()
    root.clipboard_append(ultimo_resultado_valido)
    root.update()
    lbl_estado.config(text="✓ Resultado copiado al portapapeles", fg=COLOR_ACCENT)


def al_cambiar_conversion(event=None):
    """Persiste la tasa anterior antes de cargar la del nuevo par de monedas."""
    guardar_tasa_actual()
    actualizar_campo_tasa()


def actualizar_opciones(event=None):
    """Actualiza las opciones del combo de conversión según la categoría seleccionada."""
    guardar_tasa_actual()
    categoria = combo_categoria.get()
    opciones = list(CONVERSIONES[categoria].keys())
    combo_conversion["values"] = opciones
    if opciones:
        combo_conversion.current(0)
    actualizar_campo_tasa()


def calcular(event=None):
    """Realiza el cálculo de la conversión seleccionada."""
    global ultimo_resultado_valido
    try:
        valor = parsear_numero(entry_valor.get())
        categoria = combo_categoria.get()
        conversion = combo_conversion.get()
        funcion_calc = CONVERSIONES[categoria][conversion]

        if categoria == "Monedas":
            tasa = parsear_numero(entry_tasa.get())
            if tasa <= 0:
                raise ValueError("La tasa debe ser mayor que cero")
            tasas_sesion[conversion] = tasa
            resultado = funcion_calc(valor, tasa)
        else:
            resultado = funcion_calc(valor)

        if not math.isfinite(resultado):
            raise ValueError("Resultado fuera de rango")

        partes_texto = conversion.split(" a ")
        unidad_destino = partes_texto[1] if len(partes_texto) > 1 else ""
        texto_resultado = f"{formatear_resultado(resultado)} {unidad_destino}".strip()

        ultimo_resultado_valido = texto_resultado
        lbl_resultado_val.config(text=texto_resultado, fg=COLOR_TEXT_MAIN)
        lbl_estado.config(text="✓ Conversión realizada con éxito", fg=COLOR_ACCENT)
    except ValueError:
        ultimo_resultado_valido = None
        lbl_resultado_val.config(text="---", fg=COLOR_TEXT_MUTED)
        lbl_estado.config(
            text="⚠ Ingrese números finitos válidos (use '.' o ',')",
            fg=COLOR_ERROR,
        )


# ==========================================
# CONFIGURACIÓN DE LA VENTANA
# ==========================================
root = tk.Tk()
root.title("Conversor de Unidades")
root.geometry("420x655")
root.configure(bg=COLOR_BG)
root.resizable(False, False)

# Configuración de estilos TTK para Combobox
style = ttk.Style()
style.theme_use("clam")

style.configure(
    "TCombobox",
    fieldbackground=COLOR_CARD,
    background=COLOR_BG,
    bordercolor=COLOR_BORDER,
    arrowcolor=COLOR_TEXT_MAIN,
    padding=6,
)

style.map(
    "TCombobox",
    fieldbackground=[("readonly", COLOR_CARD)],
    selectbackground=[("readonly", COLOR_CARD)],
    selectforeground=[("readonly", COLOR_TEXT_MAIN)],
)

# ==========================================
# ENCABEZADO (HEADER AESTHETIC)
# ==========================================
header_frame = tk.Frame(root, bg=COLOR_HEADER, height=70)
header_frame.pack(fill="x", side="top")
header_frame.pack_propagate(False)

title_lbl = tk.Label(
    header_frame,
    text="✦ Conversor de Unidades ✦",
    font=("Segoe UI", 14, "bold"),
    bg=COLOR_HEADER,
    fg=COLOR_TEXT_MAIN,
)
title_lbl.pack(expand=True)

# ==========================================
# TARJETA / CONTENEDOR PRINCIPAL
# ==========================================
card_frame = tk.Frame(
    root,
    bg=COLOR_CARD,
    highlightbackground=COLOR_BORDER,
    highlightthickness=1,
)
card_frame.pack(fill="both", expand=True, padx=25, pady=20)
card_frame.config(padx=20, pady=20)

# 1. Categoría
lbl_cat = tk.Label(
    card_frame,
    text="Categoría",
    font=("Segoe UI", 9, "bold"),
    bg=COLOR_CARD,
    fg=COLOR_TEXT_MUTED,
    anchor="w",
)
lbl_cat.pack(fill="x", pady=(0, 4))

combo_categoria = ttk.Combobox(
    card_frame,
    values=list(CONVERSIONES.keys()),
    state="readonly",
    font=("Segoe UI", 10),
)
combo_categoria.current(0)
combo_categoria.pack(fill="x", pady=(0, 15))
combo_categoria.bind("<<ComboboxSelected>>", actualizar_opciones)

# 2. Tipo de Conversión
lbl_conv = tk.Label(
    card_frame,
    text="Tipo de Conversión",
    font=("Segoe UI", 9, "bold"),
    bg=COLOR_CARD,
    fg=COLOR_TEXT_MUTED,
    anchor="w",
)
lbl_conv.pack(fill="x", pady=(0, 4))

combo_conversion = ttk.Combobox(card_frame, state="readonly", font=("Segoe UI", 10))
combo_conversion.pack(fill="x", pady=(0, 15))
combo_conversion.bind("<<ComboboxSelected>>", al_cambiar_conversion)

# Campo opcional editable de tasa de cambio (solo para Monedas)
tasa_frame = tk.Frame(card_frame, bg=COLOR_CARD)
lbl_tasa = tk.Label(
    tasa_frame,
    text="Tasa de cambio editable (Pesos por 1 unidad destino)",
    font=("Segoe UI", 9, "bold"),
    bg=COLOR_CARD,
    fg=COLOR_TEXT_MUTED,
    anchor="w",
)
lbl_tasa.pack(fill="x", pady=(0, 4))

entry_tasa = tk.Entry(
    tasa_frame,
    font=("Segoe UI", 10),
    bg="#FAFAFA",
    fg=COLOR_TEXT_MAIN,
    bd=1,
    relief="solid",
    highlightbackground=COLOR_BORDER,
    highlightcolor=COLOR_ACCENT,
)
entry_tasa.pack(fill="x", ipady=5)
entry_tasa.bind("<Return>", calcular)
entry_tasa.bind("<FocusOut>", guardar_tasa_actual)

btn_restaurar = tk.Button(
    tasa_frame,
    text="Restaurar tasas por defecto",
    command=restaurar_tasas_defecto,
    font=("Segoe UI", 8, "bold"),
    bg=COLOR_HEADER,
    fg=COLOR_TEXT_MAIN,
    activebackground=COLOR_BORDER,
    activeforeground=COLOR_TEXT_MAIN,
    bd=1,
    relief="solid",
    cursor="hand2",
    pady=4,
)
btn_restaurar.pack(fill="x", pady=(6, 0))

# 3. Valor a Convertir
lbl_val = tk.Label(
    card_frame,
    text="Valor a Convertir",
    font=("Segoe UI", 9, "bold"),
    bg=COLOR_CARD,
    fg=COLOR_TEXT_MUTED,
    anchor="w",
)
lbl_val.pack(fill="x", pady=(0, 4))

entry_valor = tk.Entry(
    card_frame,
    font=("Segoe UI", 11),
    bg="#FAFAFA",
    fg=COLOR_TEXT_MAIN,
    bd=1,
    relief="solid",
    highlightbackground=COLOR_BORDER,
    highlightcolor=COLOR_ACCENT,
)
entry_valor.pack(fill="x", ipady=6, pady=(0, 20))
entry_valor.bind("<Return>", calcular)


# 4. Botón Convertir
def on_enter(e):
    btn_calcular.config(bg=COLOR_ACCENT_HOVER)


def on_leave(e):
    btn_calcular.config(bg=COLOR_ACCENT)


btn_calcular = tk.Button(
    card_frame,
    text="Convertir Ahora",
    command=calcular,
    font=("Segoe UI", 10, "bold"),
    bg=COLOR_ACCENT,
    fg="white",
    activebackground=COLOR_ACCENT_HOVER,
    activeforeground="white",
    bd=0,
    cursor="hand2",
    pady=8,
)
btn_calcular.pack(fill="x", pady=(0, 15))
btn_calcular.bind("<Enter>", on_enter)
btn_calcular.bind("<Leave>", on_leave)

# 5. Tarjeta de Resultado
result_box = tk.Frame(
    card_frame,
    bg=COLOR_RESULT_BG,
    highlightbackground=COLOR_BORDER,
    highlightthickness=1,
)
result_box.pack(fill="x", pady=(5, 5), ipady=8)

lbl_res_title = tk.Label(
    result_box,
    text="RESULTADO",
    font=("Segoe UI", 8, "bold"),
    bg=COLOR_RESULT_BG,
    fg=COLOR_TEXT_MUTED,
)
lbl_res_title.pack(pady=(6, 0))

lbl_resultado_val = tk.Label(
    result_box,
    text="---",
    font=("Segoe UI", 16, "bold"),
    bg=COLOR_RESULT_BG,
    fg=COLOR_TEXT_MAIN,
)
lbl_resultado_val.pack(pady=(2, 6))

btn_copiar = tk.Button(
    card_frame,
    text="Copiar Resultado",
    command=copiar_resultado,
    font=("Segoe UI", 9, "bold"),
    bg=COLOR_BG,
    fg=COLOR_TEXT_MAIN,
    activebackground=COLOR_BORDER,
    activeforeground=COLOR_TEXT_MAIN,
    bd=1,
    relief="solid",
    cursor="hand2",
    pady=5,
)
btn_copiar.pack(fill="x", pady=(8, 4))

lbl_estado = tk.Label(
    card_frame, text="", font=("Segoe UI", 8), bg=COLOR_CARD, fg=COLOR_TEXT_MUTED
)
lbl_estado.pack(pady=(4, 0))

# Cargar las opciones iniciales
actualizar_opciones()

root.mainloop()