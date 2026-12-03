import os
import random
import tkinter as tk
from tkinter import messagebox

# Intentamos importar pygame para la música y efectos de sonido
try:
    import pygame
    PYGAME_DISPONIBLE = True
except ImportError:
    PYGAME_DISPONIBLE = False

# Intentamos importar Pillow para redimensionar imágenes (PNG, JPG, etc.)
try:
    from PIL import Image, ImageTk
    PIL_DISPONIBLE = True
except ImportError:
    PIL_DISPONIBLE = False


# ==============================================================================
# PALETA DE COLORES PASTEL (extraída de la imagen)
# ==============================================================================
COLORES = {
    "rosa_pastel": "#FFD1DC",     # Pastel Pink
    "azul_pastel": "#A2CFFE",     # Baby Blue
    "verde_menta": "#AAF0D1",     # Mint Green
    "lavanda_suave": "#E3E4FA",   # Light Lavender (fondo principal)
    "amarillo_claro": "#FFFACD",  # Lemon Chiffon
    "durazno_claro": "#FFDAB9",   # Peach Puff
    "lila_pastel": "#DCD0FF",     # Pale Lilac
    "celeste_suave": "#B0E0E6",   # Powder Blue
    "texto_oscuro": "#2D2A32",    # Texto principal legible sobre pastel
    "texto_suave": "#5A5564",     # Texto secundario
}

# ==============================================================================
# CONFIGURACIÓN DE MÚSICA E IMÁGENES (uso interno del desarrollador)
# Coloca aquí las rutas a tus archivos de audio (.mp3, .wav, .ogg) e imágenes.
# ==============================================================================
RUTAS_MUSICA = {
    "fondo": "cancionLarga.wav",   # Música de fondo (en bucle)
    "ganar": "win.wav",            # Música/sonido al ganar
    "perder": "lose.wav",          # Música/sonido al perder
}

RUTAS_IMAGENES = {
    "Piedra": "piedra.jpg",        # Imagen para el botón Piedra
    "Papel": "papel.jpg",          # Imagen para el botón Papel
    "Tijera": "tijera.jpg",        # Imagen para el botón Tijera
}

MAX_RONDAS = 10
OPCIONES = ("Piedra", "Papel", "Tijera")
TAMANO_IMAGEN_BOTON = (128, 128)


class JuegoPiedraPapelTijera:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Piedra, Papel o Tijera vs BOT")
        self.root.geometry("760x610")
        self.root.minsize(680, 560)
        self.root.configure(bg=COLORES["lavanda_suave"])

        # Estado del juego
        self.ronda_actual = 0
        self.puntos_jugador = 0
        self.puntos_bot = 0
        self.empates = 0
        self.juego_terminado = False

        # Recursos multimedia
        self.rutas_musica = dict(RUTAS_MUSICA)
        self.rutas_imagenes = dict(RUTAS_IMAGENES)
        self.imagenes_tk = {}
        self.sonido_ganar = None
        self.sonido_perder = None
        self.audio_activo = False
        self.musica_fondo_cargada = False
        self._after_reanudar_musica = None

        self._inicializar_audio()
        self._construir_interfaz()
        self._cargar_imagenes_botones()
        self._reproducir_musica_fondo()

    # --------------------------------------------------------------------------
    # AUDIO (Música de fondo, ganar y perder)
    # --------------------------------------------------------------------------
    def _inicializar_audio(self) -> None:
        if not PYGAME_DISPONIBLE:
            return
        try:
            pygame.mixer.init()
            self.audio_activo = True
            self._cargar_efectos_sonido()
        except pygame.error:
            self.audio_activo = False

    def _cargar_efectos_sonido(self) -> None:
        if not self.audio_activo:
            return
        ruta_ganar = self.rutas_musica.get("ganar", "")
        if ruta_ganar and os.path.isfile(ruta_ganar):
            try:
                self.sonido_ganar = pygame.mixer.Sound(ruta_ganar)
            except pygame.error:
                self.sonido_ganar = None

        ruta_perder = self.rutas_musica.get("perder", "")
        if ruta_perder and os.path.isfile(ruta_perder):
            try:
                self.sonido_perder = pygame.mixer.Sound(ruta_perder)
            except pygame.error:
                self.sonido_perder = None

    def _reproducir_musica_fondo(self) -> None:
        if not self.audio_activo:
            return
        ruta_fondo = self.rutas_musica.get("fondo", "")
        if ruta_fondo and os.path.isfile(ruta_fondo):
            try:
                pygame.mixer.music.load(ruta_fondo)
                pygame.mixer.music.set_volume(0.45)
                pygame.mixer.music.play(-1)  # -1 = reproducción en bucle infinito
                self.musica_fondo_cargada = True
            except pygame.error:
                self.musica_fondo_cargada = False

    def _reanudar_musica_fondo(self) -> None:
        self._after_reanudar_musica = None
        if not self.audio_activo or not self.musica_fondo_cargada:
            return
        try:
            pygame.mixer.music.unpause()
        except pygame.error:
            pass

    def _reproducir_sonido_resultado(self, tipo: str) -> None:
        if not self.audio_activo:
            return

        sonido = self.sonido_ganar if tipo == "ganar" else self.sonido_perder
        if sonido is None:
            return

        # Cancelar cualquier reanudación pendiente y detener efectos previos
        if self._after_reanudar_musica is not None:
            self.root.after_cancel(self._after_reanudar_musica)
            self._after_reanudar_musica = None

        if self.sonido_ganar is not None:
            self.sonido_ganar.stop()
        if self.sonido_perder is not None:
            self.sonido_perder.stop()

        # Pausar la música de fondo mientras suena el efecto de ganar/perder
        if self.musica_fondo_cargada:
            try:
                pygame.mixer.music.pause()
            except pygame.error:
                pass

        sonido.play()
        duracion_ms = max(200, int(sonido.get_length() * 1000))
        self._after_reanudar_musica = self.root.after(
            duracion_ms, self._reanudar_musica_fondo
        )

    # --------------------------------------------------------------------------
    # INTERFAZ GRÁFICA
    # --------------------------------------------------------------------------
    def _construir_interfaz(self) -> None:
        # Encabezado
        header = tk.Frame(self.root, bg=COLORES["lila_pastel"], pady=14, padx=20)
        header.pack(fill="x", padx=18, pady=(16, 10))

        tk.Label(
            header,
            text="Piedra, Papel o Tijera",
            font=("Helvetica", 22, "bold"),
            bg=COLORES["lila_pastel"],
            fg=COLORES["texto_oscuro"],
        ).pack()

        tk.Label(
            header,
            text="Desafío de 10 rondas contra el BOT",
            font=("Helvetica", 11),
            bg=COLORES["lila_pastel"],
            fg=COLORES["texto_suave"],
        ).pack(pady=(2, 0))

        # Panel de Ronda y Puntuación
        marcador_frame = tk.Frame(self.root, bg=COLORES["lavanda_suave"])
        marcador_frame.pack(fill="x", padx=18, pady=6)
        marcador_frame.columnconfigure((0, 1, 2, 3), weight=1)

        self.lbl_ronda = self._crear_tarjeta_stat(
            marcador_frame, 0, "RONDA", f"0 / {MAX_RONDAS}", COLORES["amarillo_claro"]
        )
        self.lbl_jugador = self._crear_tarjeta_stat(
            marcador_frame, 1, "JUGADOR", "0", COLORES["verde_menta"]
        )
        self.lbl_bot = self._crear_tarjeta_stat(
            marcador_frame, 2, "BOT", "0", COLORES["rosa_pastel"]
        )
        self.lbl_empates = self._crear_tarjeta_stat(
            marcador_frame, 3, "EMPATES", "0", COLORES["celeste_suave"]
        )

        # Zona de batalla / resultado de la ronda
        arena_frame = tk.Frame(
            self.root,
            bg=COLORES["amarillo_claro"],
            bd=0,
            highlightthickness=2,
            highlightbackground=COLORES["lila_pastel"],
            pady=14,
            padx=16,
        )
        arena_frame.pack(fill="x", padx=18, pady=10)

        self.lbl_enfrentamiento = tk.Label(
            arena_frame,
            text="Elige Piedra, Papel o Tijera para comenzar",
            font=("Helvetica", 13, "bold"),
            bg=COLORES["amarillo_claro"],
            fg=COLORES["texto_oscuro"],
        )
        self.lbl_enfrentamiento.pack()

        self.lbl_resultado = tk.Label(
            arena_frame,
            text="¡Buena suerte!",
            font=("Helvetica", 15, "bold"),
            bg=COLORES["amarillo_claro"],
            fg=COLORES["texto_suave"],
        )
        self.lbl_resultado.pack(pady=(6, 0))

        # Botones de elección (con imágenes cargadas internamente)
        botones_frame = tk.Frame(self.root, bg=COLORES["lavanda_suave"])
        botones_frame.pack(fill="both", expand=True, padx=18, pady=8)
        botones_frame.columnconfigure((0, 1, 2), weight=1)

        colores_botones = {
            "Piedra": COLORES["durazno_claro"],
            "Papel": COLORES["azul_pastel"],
            "Tijera": COLORES["rosa_pastel"],
        }

        self.botones_juego = {}
        for idx, opcion in enumerate(OPCIONES):
            contenedor = tk.Frame(botones_frame, bg=COLORES["lavanda_suave"])
            contenedor.grid(row=0, column=idx, padx=8, sticky="nsew")

            btn = tk.Button(
                contenedor,
                text=opcion,
                font=("Helvetica", 13, "bold"),
                bg=colores_botones[opcion],
                fg=COLORES["texto_oscuro"],
                activebackground=COLORES["lila_pastel"],
                activeforeground=COLORES["texto_oscuro"],
                relief="flat",
                bd=0,
                cursor="hand2",
                compound="top",
                padx=10,
                pady=14,
                command=lambda op=opcion: self.jugar_ronda(op),
            )
            btn.pack(fill="both", expand=True)
            self.botones_juego[opcion] = btn

        # Botón para reiniciar (SIN imagen, activo únicamente al terminar las 10 rondas)
        reinicio_frame = tk.Frame(self.root, bg=COLORES["lavanda_suave"])
        reinicio_frame.pack(fill="x", padx=18, pady=(8, 18))

        self.btn_reiniciar = tk.Button(
            reinicio_frame,
            text="Reiniciar Juego",
            font=("Helvetica", 13, "bold"),
            bg=COLORES["verde_menta"],
            fg=COLORES["texto_oscuro"],
            activebackground=COLORES["azul_pastel"],
            disabledforeground=COLORES["texto_suave"],
            relief="flat",
            bd=0,
            pady=10,
            state="disabled",
            command=self.reiniciar_juego,
        )
        self.btn_reiniciar.pack(fill="x")

    def _crear_tarjeta_stat(
        self, parent: tk.Frame, col: int, titulo: str, valor: str, color_bg: str
    ) -> tk.Label:
        tarjeta = tk.Frame(parent, bg=color_bg, padx=10, pady=10)
        tarjeta.grid(row=0, column=col, padx=5, sticky="ew")

        tk.Label(
            tarjeta,
            text=titulo,
            font=("Helvetica", 9, "bold"),
            bg=color_bg,
            fg=COLORES["texto_suave"],
        ).pack()

        lbl_valor = tk.Label(
            tarjeta,
            text=valor,
            font=("Helvetica", 18, "bold"),
            bg=color_bg,
            fg=COLORES["texto_oscuro"],
        )
        lbl_valor.pack()
        return lbl_valor

    def _cargar_imagenes_botones(self) -> None:
        for opcion in OPCIONES:
            ruta = self.rutas_imagenes.get(opcion, "")
            btn = self.botones_juego[opcion]

            if ruta and os.path.isfile(ruta):
                imagen_cargada = None
                try:
                    if PIL_DISPONIBLE:
                        img = Image.open(ruta).convert("RGBA")
                        img.thumbnail(TAMANO_IMAGEN_BOTON, Image.Resampling.LANCZOS)
                        imagen_cargada = ImageTk.PhotoImage(img)
                    elif ruta.lower().endswith((".png", ".gif")):
                        imagen_cargada = tk.PhotoImage(file=ruta)
                except Exception:
                    imagen_cargada = None

                if imagen_cargada is not None:
                    self.imagenes_tk[opcion] = imagen_cargada
                    btn.config(image=imagen_cargada, text=opcion)
                    continue

            # Si no hay imagen válida, se muestra solo el texto
            btn.config(image="", text=opcion)

    # --------------------------------------------------------------------------
    # LÓGICA DEL JUEGO
    # --------------------------------------------------------------------------
    def jugar_ronda(self, eleccion_jugador: str) -> None:
        if self.juego_terminado or self.ronda_actual >= MAX_RONDAS:
            return

        eleccion_bot = random.choice(OPCIONES)
        self.ronda_actual += 1

        resultado_sonido = None
        if eleccion_jugador == eleccion_bot:
            self.empates += 1
            resultado_texto = "¡Empate en esta ronda!"
            color_resultado = COLORES["texto_suave"]
        elif (
            (eleccion_jugador == "Piedra" and eleccion_bot == "Tijera")
            or (eleccion_jugador == "Papel" and eleccion_bot == "Piedra")
            or (eleccion_jugador == "Tijera" and eleccion_bot == "Papel")
        ):
            self.puntos_jugador += 1
            resultado_texto = "¡Ganaste la ronda!"
            color_resultado = "#1E6F50"
            resultado_sonido = "ganar"
        else:
            self.puntos_bot += 1
            resultado_texto = "El BOT ganó la ronda"
            color_resultado = "#A63A50"
            resultado_sonido = "perder"

        self.lbl_enfrentamiento.config(
            text=f"Tú: {eleccion_jugador}   vs   BOT: {eleccion_bot}"
        )
        self.lbl_resultado.config(text=resultado_texto, fg=color_resultado)
        self._actualizar_marcador()

        if self.ronda_actual >= MAX_RONDAS:
            self._finalizar_partida()
        elif resultado_sonido is not None:
            self._reproducir_sonido_resultado(resultado_sonido)

    def _actualizar_marcador(self) -> None:
        self.lbl_ronda.config(text=f"{self.ronda_actual} / {MAX_RONDAS}")
        self.lbl_jugador.config(text=str(self.puntos_jugador))
        self.lbl_bot.config(text=str(self.puntos_bot))
        self.lbl_empates.config(text=str(self.empates))

    def _finalizar_partida(self) -> None:
        self.juego_terminado = True

        # Deshabilitar los botones de Piedra, Papel y Tijera
        for btn in self.botones_juego.values():
            btn.config(state="disabled", cursor="arrow")

        # Habilitar el botón de reinicio (sin imagen)
        self.btn_reiniciar.config(state="normal", cursor="hand2")

        if self.puntos_jugador > self.puntos_bot:
            mensaje_final = "¡Fin de las 10 rondas! ¡Ganaste la partida!"
            color_final = "#1E6F50"
            self._reproducir_sonido_resultado("ganar")
        elif self.puntos_bot > self.puntos_jugador:
            mensaje_final = "¡Fin de las 10 rondas! El BOT ganó la partida."
            color_final = "#A63A50"
            self._reproducir_sonido_resultado("perder")
        else:
            mensaje_final = "¡Fin de las 10 rondas! La partida terminó en empate."
            color_final = COLORES["texto_oscuro"]

        self.lbl_resultado.config(text=mensaje_final, fg=color_final)
        messagebox.showinfo(
            "Partida terminada",
            f"{mensaje_final}\n\n"
            f"Jugador: {self.puntos_jugador}\n"
            f"BOT: {self.puntos_bot}\n"
            f"Empates: {self.empates}",
        )

    def reiniciar_juego(self) -> None:
        if not self.juego_terminado:
            return

        self.ronda_actual = 0
        self.puntos_jugador = 0
        self.puntos_bot = 0
        self.empates = 0
        self.juego_terminado = False

        self._actualizar_marcador()
        self.lbl_enfrentamiento.config(text="Elige Piedra, Papel o Tijera para comenzar")
        self.lbl_resultado.config(text="¡Nueva partida iniciada!", fg=COLORES["texto_suave"])

        for btn in self.botones_juego.values():
            btn.config(state="normal", cursor="hand2")

        self.btn_reiniciar.config(state="disabled", cursor="arrow")


if __name__ == "__main__":
    ventana = tk.Tk()
    app = JuegoPiedraPapelTijera(ventana)
    ventana.mainloop()