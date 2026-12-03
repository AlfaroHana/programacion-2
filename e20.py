import os
import platform
import subprocess
import tkinter as tk
from tkinter import messagebox

# Alfabeto en español (mayúsculas y minúsculas)
ABCD_MAYUS = "ABCDEFGHIJKLMNÑOPQRSTUVWXYZ"
ABCD_MINUS = "abcdefghijklmnñopqrstuvwxyz"

# ==========================================
# RUTAS DE RECURSOS (Cámbialas por tus archivos)
# ==========================================
RUTA_IMAGEN_1 = "banner.png"  # Banner o logo superior (PNG/GIF)
RUTA_IMAGEN_2 = "banner2.png"  # Imagen inferior decorativa (PNG/GIF)
RUTA_SONIDO = "boton.wav"      # Audio WAV al presionar Cifrar / Descifrar

# ==========================================
# PALETA DE COLORES (Basada en tu imagen)
# ==========================================
BG_COLOR = "#E3E4FA"          # Lavanda suave (fondo de ventana)
CARD_BG = "#FFFACD"           # Amarillo claro (tarjeta central)
INPUT_BG = "#F8F9FA"          # Fondo claro para campos de texto
BORDER_COLOR = "#DCD0FF"      # Lila pastel (bordes y detalles)
PLACEHOLDER_BG = "#FFDAB9"    # Durazno claro (espacios de imagen sin archivo)
RESULT_BG = "#B0E0E6"         # Celeste suave (campo de resultado)
BTN_CIFRAR_BG = "#FFD1DC"     # Rosa pastel (botón Cifrar)
BTN_DESCIFRAR_BG = "#AAF0D1"  # Verde menta (botón Descifrar)
BTN_COPIAR_BG = "#A2CFFE"     # Azul pastel (botón Copiar)
TEXT_MAIN = "#3D405B"         # Texto oscuro legible sobre tonos pastel
FONT_FAMILY = "Segoe UI"


# ==========================================
# LÓGICA DEL CIFRADO CÉSAR
# ==========================================
def cifrar_cesar(mensaje: str, desplazamiento: int, descifrar: bool = False) -> str:
    if descifrar:
        desplazamiento = -desplazamiento

    resultado = []
    n = len(ABCD_MAYUS)

    for char in mensaje:
        if char in ABCD_MAYUS:
            ind = (ABCD_MAYUS.index(char) + desplazamiento) % n
            resultado.append(ABCD_MAYUS[ind])
        elif char in ABCD_MINUS:
            ind = (ABCD_MINUS.index(char) + desplazamiento) % n
            resultado.append(ABCD_MINUS[ind])
        else:
            resultado.append(char)

    return "".join(resultado)


# ==========================================
# SONIDO MULTIPLATAFORMA
# ==========================================
def reproducir_sonido() -> None:
    sistema = platform.system()

    if os.path.exists(RUTA_SONIDO):
        try:
            if sistema == "Windows":
                import winsound
                winsound.PlaySound(
                    RUTA_SONIDO, winsound.SND_FILENAME | winsound.SND_ASYNC
                )
                return
            elif sistema == "Darwin":  # macOS
                subprocess.Popen(["afplay", RUTA_SONIDO])
                return
            else:  # Linux
                subprocess.Popen(["aplay", RUTA_SONIDO])
                return
        except Exception:
            pass

    if sistema == "Windows":
        try:
            import winsound
            winsound.Beep(850, 120)
            return
        except Exception:
            pass
    root.bell()


# ==========================================
# UTILIDAD PARA ESPACIOS DE IMAGEN
# ==========================================
def crear_espacio_imagen(
    parent: tk.Widget, ruta: str, texto_placeholder: str, ancho: int = 38, alto: int = 3
) -> tk.Label:
    if os.path.exists(ruta):
        try:
            img = tk.PhotoImage(file=ruta)
            lbl = tk.Label(parent, image=img, bg=CARD_BG)
            lbl.image = img  # Mantiene la referencia en memoria
            return lbl
        except tk.TclError:
            pass

    return tk.Label(
        parent,
        text=texto_placeholder,
        width=ancho,
        height=alto,
        bg=PLACEHOLDER_BG,
        fg=TEXT_MAIN,
        relief="solid",
        bd=1,
        font=(FONT_FAMILY, 8, "italic"),
        justify="center",
    )


# ==========================================
# ACCIONES DE LA INTERFAZ
# ==========================================
def procesar(descifrar: bool = False) -> None:
    reproducir_sonido()

    msg = entry_mensaje.get()
    desp_str = entry_desplazamiento.get().strip()

    if not msg or not desp_str:
        messagebox.showwarning(
            "Atención", "Por favor ingresa tanto el mensaje como el desplazamiento."
        )
        return

    try:
        desplazamiento = int(desp_str)
    except ValueError:
        messagebox.showerror(
            "Error", "El desplazamiento debe ser un número entero (ej. 3 o -3)."
        )
        return

    res = cifrar_cesar(msg, desplazamiento, descifrar=descifrar)

    entry_resultado.config(state="normal")
    entry_resultado.delete(0, tk.END)
    entry_resultado.insert(0, res)
    entry_resultado.config(state="readonly")


def copiar_resultado() -> None:
    texto = entry_resultado.get()
    if texto:
        root.clipboard_clear()
        root.clipboard_append(texto)
        messagebox.showinfo("¡Listo!", "Resultado copiado al portapapeles 📋")


# ==========================================
# CONFIGURACIÓN PRINCIPAL Y DISEÑO
# ==========================================
root = tk.Tk()
root.title("Cifrado César")
root.geometry("500x600")
root.configure(bg=BG_COLOR)
root.resizable(False, False)

# Contenedor central (tarjeta)
card = tk.Frame(
    root,
    bg=CARD_BG,
    bd=0,
    highlightthickness=2,
    highlightbackground=BORDER_COLOR,
)
card.place(relx=0.5, rely=0.5, anchor="center", width=430, height=540)

# --- ESPACIO PARA IMAGEN 1 (Superior) ---
lbl_img_1 = crear_espacio_imagen(
    card, RUTA_IMAGEN_1, f"[ Espacio Imagen 1: '{RUTA_IMAGEN_1}' ]", ancho=44, alto=3
)
lbl_img_1.pack(pady=(18, 6))

# Título
lbl_title = tk.Label(
    card,
    text="Cifrado César",
    font=(FONT_FAMILY, 16, "bold"),
    bg=CARD_BG,
    fg=TEXT_MAIN,
)
lbl_title.pack(pady=(4, 10))

# Campo: Mensaje
lbl_mensaje = tk.Label(
    card, text="MENSAJE", font=(FONT_FAMILY, 9, "bold"), bg=CARD_BG, fg=TEXT_MAIN
)
lbl_mensaje.pack(anchor="w", padx=30)

entry_mensaje = tk.Entry(
    card,
    font=(FONT_FAMILY, 10),
    bg=INPUT_BG,
    fg=TEXT_MAIN,
    bd=1,
    relief="solid",
    highlightthickness=1,
    highlightbackground=BORDER_COLOR,
)
entry_mensaje.pack(fill="x", padx=30, pady=(4, 12), ipady=6)

# Campo: Desplazamiento
lbl_desplazamiento = tk.Label(
    card,
    text="DESPLAZAMIENTO",
    font=(FONT_FAMILY, 9, "bold"),
    bg=CARD_BG,
    fg=TEXT_MAIN,
)
lbl_desplazamiento.pack(anchor="w", padx=30)

entry_desplazamiento = tk.Entry(
    card,
    font=(FONT_FAMILY, 10),
    bg=INPUT_BG,
    fg=TEXT_MAIN,
    bd=1,
    relief="solid",
    highlightthickness=1,
    highlightbackground=BORDER_COLOR,
)
entry_desplazamiento.insert(0, "3")
entry_desplazamiento.pack(fill="x", padx=30, pady=(4, 15), ipady=6)

# Botones de Acción
frame_botones = tk.Frame(card, bg=CARD_BG)
frame_botones.pack(fill="x", padx=30, pady=5)

btn_cifrar = tk.Button(
    frame_botones,
    text="🔒 Cifrar",
    font=(FONT_FAMILY, 10, "bold"),
    bg=BTN_CIFRAR_BG,
    fg=TEXT_MAIN,
    activebackground=PLACEHOLDER_BG,
    activeforeground=TEXT_MAIN,
    bd=0,
    cursor="hand2",
    command=lambda: procesar(descifrar=False),
)
btn_cifrar.pack(side="left", expand=True, fill="x", padx=(0, 5), ipady=6)

btn_descifrar = tk.Button(
    frame_botones,
    text="🔓 Descifrar",
    font=(FONT_FAMILY, 10, "bold"),
    bg=BTN_DESCIFRAR_BG,
    fg=TEXT_MAIN,
    activebackground=RESULT_BG,
    activeforeground=TEXT_MAIN,
    bd=0,
    cursor="hand2",
    command=lambda: procesar(descifrar=True),
)
btn_descifrar.pack(side="right", expand=True, fill="x", padx=(5, 0), ipady=6)

# Campo: Resultado
lbl_resultado = tk.Label(
    card, text="RESULTADO", font=(FONT_FAMILY, 9, "bold"), bg=CARD_BG, fg=TEXT_MAIN
)
lbl_resultado.pack(anchor="w", padx=30, pady=(14, 0))

frame_res = tk.Frame(card, bg=CARD_BG)
frame_res.pack(fill="x", padx=30, pady=(4, 12))

entry_resultado = tk.Entry(
    frame_res,
    font=(FONT_FAMILY, 10, "bold"),
    bg=RESULT_BG,
    fg=TEXT_MAIN,
    readonlybackground=RESULT_BG,
    bd=1,
    relief="solid",
    highlightthickness=1,
    highlightbackground=BORDER_COLOR,
    state="readonly",
)
entry_resultado.pack(side="left", expand=True, fill="x", ipady=6)

btn_copiar = tk.Button(
    frame_res,
    text="📋",
    font=(FONT_FAMILY, 10),
    bg=BTN_COPIAR_BG,
    fg=TEXT_MAIN,
    activebackground=BORDER_COLOR,
    bd=0,
    cursor="hand2",
    command=copiar_resultado,
)
btn_copiar.pack(side="right", padx=(5, 0), ipady=4, ipadx=8)

# --- ESPACIO PARA IMAGEN 2 (Inferior) ---
lbl_img_2 = crear_espacio_imagen(
    card, RUTA_IMAGEN_2, f"[ Espacio Imagen 2: '{RUTA_IMAGEN_2}' ]", ancho=44, alto=3
)
lbl_img_2.pack(pady=(6, 15))

root.mainloop()