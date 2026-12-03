from PIL import Image
import numpy as np
import matplotlib.pyplot as plt


# Define la funcion que aplica el filtro Gaussiano de 3x3 una o varias veces (pasadas)
def desenfoque_gaussiano(matriz, pasadas=5):
    # Crea el kernel Gaussiano de 3x3 con tipo flotante
    kernel = np.array([
        [1.0, 2.0, 1.0],
        [2.0, 4.0, 2.0],
        [1.0, 2.0, 1.0]
    ])
    # Calcula la suma de los pesos del kernel para normalizar el resultado
    peso_total = np.sum(kernel)
    # Obtiene el numero de filas (alto) y columnas (ancho) de la matriz
    filas, columnas = matriz.shape
    # Copia la matriz original como punto de partida para las pasadas de desenfoque
    actual = matriz.copy()

    # Repite el filtro la cantidad de veces indicada en pasadas para aumentar su fuerza
    for _ in range(pasadas):
        # Crea una matriz de ceros del mismo tamano para guardar el resultado de esta pasada
        salida = np.zeros((filas, columnas), dtype=float)

        # Recorre las filas comenzando en 1 y terminando antes de filas - 1
        for fila in range(1, filas - 1):
            # Recorre las columnas comenzando en 1 y terminando antes de columnas - 1
            for col in range(1, columnas - 1):
                # Inicializa el acumulador de la suma ponderada para el pixel actual
                acumulado = 0.0
                # Recorre las 3 filas de la vecindad alrededor del pixel (fila, col)
                for df in range(-1, 2):
                    # Recorre las 3 columnas de la vecindad alrededor del pixel (fila, col)
                    for dc in range(-1, 2):
                        # Suma el producto del pixel vecino por el peso correspondiente del kernel
                        acumulado += actual[fila + df, col + dc] * kernel[df + 1, dc + 1]
                # Divide entre el peso total (16) y asigna el nuevo valor al pixel
                salida[fila, col] = acumulado / peso_total

        # Actualiza la matriz de trabajo con el resultado de esta pasada para la siguiente
        actual = salida

    # Devuelve la matriz resultante tras completar todas las pasadas
    return actual


# Define la funcion principal del programa
def main():
    # Define la ruta del archivo de imagen a procesar
    ruta = "Kei.jpg"
    # Abre la imagen y la convierte a escala de grises ("L")
    imagen_gris = Image.open(ruta).convert("L")
    # Convierte la imagen a una matriz de NumPy de tipo float
    matriz_original = np.array(imagen_gris, dtype=float)

    # Define cuantas veces se aplicara el filtro (mayor numero = desenfoque mas fuerte)
    fuerza_filtro = 6
    # Aplica el filtro Gaussiano con la fuerza indicada
    matriz_filtrada = desenfoque_gaussiano(matriz_original, pasadas=fuerza_filtro)

    # Prepara una figura con dos subgraficos en una fila
    fig, (ax_orig, ax_filt) = plt.subplots(1, 2, figsize=(10, 4))

    # Muestra la imagen original en escala de grises en el primer panel
    ax_orig.imshow(matriz_original, cmap="gray")
    # Establece el titulo del primer panel
    ax_orig.set_title("Original")
    # Oculta los ejes numericos para limpiar la vista
    ax_orig.axis("off")

    # Muestra la imagen filtrada en escala de grises en el segundo panel
    ax_filt.imshow(matriz_filtrada, cmap="gray")
    # Establece el titulo del segundo panel indicando las pasadas aplicadas
    ax_filt.set_title(f"Filtrada (Gaussiano)")
    # Oculta los ejes numericos del segundo panel
    ax_filt.axis("off")

    # Ajusta los espacios entre los subgraficos
    plt.tight_layout()
    # Muestra la ventana con ambas imagenes
    plt.show()


# Ejecuta main solo cuando el archivo se corre directamente
if __name__ == "__main__":
    main()