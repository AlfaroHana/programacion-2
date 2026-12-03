# Importa Image desde Pillow para leer el archivo de imagen desde el disco
from PIL import Image
# Importa NumPy para manipular los pixeles como una matriz multidimensional
import numpy as np
# Importa pyplot de Matplotlib para graficar las matrices como imagenes
import matplotlib.pyplot as plt


# Define la funcion que recibe la matriz de la imagen y el codigo de rotacion elegido
def aplicar_rotacion(matriz, seleccion):
    # Crea un diccionario que asocia cada opcion numerica con una funcion de rotacion de NumPy
    acciones = {
        # Opcion 1: rota 90 grados en sentido antihorario (hacia la izquierda)
        1: lambda arr: np.rot90(arr, k=1),
        # Opcion 2: rota 90 grados en sentido horario (hacia la derecha)
        2: lambda arr: np.rot90(arr, k=-1),
        # Opcion 3: rota 180 grados sobre el plano de la imagen
        3: lambda arr: np.rot90(arr, k=2),
    }
    # Obtiene la funcion correspondiente a la seleccion o None si no existe esa clave
    operacion = acciones.get(seleccion)
    # Si la seleccion no esta en el diccionario, lanza un error explicativo
    if operacion is None:
        raise ValueError("Seleccion fuera de rango. Elija 1, 2 o 3.")
    # Ejecuta la funcion elegida sobre la matriz y devuelve el resultado
    return operacion(matriz)


# Define una funcion auxiliar para pedir y validar la opcion del usuario
def pedir_opcion():
    # Inicia un bucle infinito hasta que el usuario ingrese un numero valido
    while True:
        # Muestra el menu de opciones en consola
        print("Seleccione el tipo de rotacion:")
        # Imprime la opcion para girar 90 grados a la izquierda
        print("1. 90 grados hacia la izquierda")
        # Imprime la opcion para girar 90 grados a la derecha
        print("2. 90 grados hacia la derecha")
        # Imprime la opcion para girar 180 grados
        print("3. 180 grados")
        # Intenta convertir lo ingresado por teclado a un numero entero
        try:
            # Lee la entrada del usuario y la transforma a int
            eleccion = int(input("Ingrese el numero de opcion: "))
            # Comprueba que el entero este entre 1 y 3
            if eleccion in (1, 2, 3):
                # Devuelve la opcion valida y sale del bucle
                return eleccion
            # Informa si el numero ingresado no corresponde a ninguna opcion
            print("Debe ingresar 1, 2 o 3. Intente nuevamente.\n")
        # Captura el error si el usuario escribe letras o simbolos en vez de un entero
        except ValueError:
            # Avisa del error de formato y repite el bucle
            print("Entrada invalida. Escriba solo un numero entero.\n")


# Define la funcion principal del programa
def ejecutar():
    # Guarda el nombre del archivo de imagen a cargar
    archivo = "Kei.jpg"
    # Carga la imagen usando Pillow
    foto = Image.open(archivo)
    # Convierte la imagen en una matriz de NumPy
    cuadricula = np.array(foto)

    # Solicita al usuario la rotacion deseada mediante la funcion de validacion
    opcion_elegida = pedir_opcion()
    # Calcula la matriz rotada llamando a aplicar_rotacion
    cuadricula_rotada = aplicar_rotacion(cuadricula, opcion_elegida)

    # Prepara una ventana de 1 fila por 2 columnas para comparar ambas imagenes
    plt.figure(figsize=(10, 4))

    # Selecciona el primer panel (izquierda) de la grilla de 1x2
    plt.subplot(1, 2, 1)
    # Dibuja la matriz original
    plt.imshow(cuadricula)
    # Coloca el titulo del primer panel
    plt.title("Original")
    # Quita las marcas de los ejes x e y
    plt.axis("off")

    # Selecciona el segundo panel (derecha) de la grilla de 1x2
    plt.subplot(1, 2, 2)
    # Dibuja la matriz ya rotada
    plt.imshow(cuadricula_rotada)
    # Coloca el titulo del segundo panel
    plt.title("Rotada")
    # Quita las marcas de los ejes x e y
    plt.axis("off")

    # Ajusta los espacios entre paneles para que no se encimen los titulos
    plt.tight_layout()
    # Muestra en pantalla la ventana completa con ambas imagenes
    plt.show()


# Verifica que el script se ejecute directamente y no sea importado como modulo
if __name__ == "__main__":
    # Llama a la funcion principal
    ejecutar()