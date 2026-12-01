# --- Importar o OpenCV --- #
import cv2


def rotacionar_imagem(imagem, angulo):
    # --- Dimensões atuais da imagem --- #
    altura, largura = imagem.shape[:2]
    centro_x, centro_y = largura / 2, altura / 2

    # --- Matriz de rotação --- #
    matriz = cv2.getRotationMatrix2D((centro_x, centro_y), angulo, 1)

    # --- Calcular as novas dimensões --- #
    cos = abs(matriz[0, 0])
    sen = abs(matriz[0, 1])
    nova_largura = int((altura * sen) + (largura * cos))
    nova_altura = int((altura * cos) + (largura * sen))

    # --- Ajustar a translação da matriz para o novo centro --- #
    matriz[0, 2] += (nova_largura / 2) - centro_x
    matriz[1, 2] += (nova_altura / 2) - centro_y

    # --- Aplicar a rotação --- #
    return cv2.warpAffine(
        imagem,
        matriz,
        (nova_largura, nova_altura),
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=(0, 0, 0, 0)
    )