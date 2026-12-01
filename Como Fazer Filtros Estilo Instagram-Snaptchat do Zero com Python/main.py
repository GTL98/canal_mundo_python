# --- Importar as bibliotecas --- #
import cv2
import math
from mpvc import DetectorMalhaRosto
from mpvc.utils import sobrepor_png
from rotacionar_imagem import rotacionar_imagem

# --- Dicionário com os filtros disponíveis --- #
filtros = {
    '1': {
        'nome': 'Oculos',
        'imagem': cv2.imread('./oculos.png', cv2.IMREAD_UNCHANGED),
        'ancora': 168,
        'escala': 1.15,
        'deslocamento_y': -0.15,
        'ativo': True
    },
    '2': {
            'nome': 'Bigode',
            'imagem': cv2.imread('./bigode.png', cv2.IMREAD_UNCHANGED),
            'ancora': 164,
            'escala': 0.9,
            'deslocamento_y': -0.05,
            'ativo': False
        },
    '3': {
            'nome': 'Chapeu',
            'imagem': cv2.imread('./chapeu.png', cv2.IMREAD_UNCHANGED),
            'ancora': 10,
            'escala': 1.8,
            'deslocamento_y': -0.1,
            'ativo': False
        }
}

# --- Filtro inicial --- #
filtro_atual = '1'

# --- Captura da webcam --- #
cap = cv2.VideoCapture(0)

# --- Configurações da tela de captura --- #
cap.set(3, 1280)
cap.set(4, 720)

# --- Instanciar o detector --- #
detector = DetectorMalhaRosto(max_rosto=2)

# --- Loop de captura --- #
while True:
    # --- Ler a captura --- #
    _, imagem = cap.read()

    # --- Inverter a imagem --- #
    imagem = cv2.flip(imagem, 1)

    # --- Detectar a malha do rosto --- #
    imagem = detector.encontrar_malha_rosto(imagem, False)
    rostos = detector.encontrar_pontos(imagem)

    # --- Obter os dados do filtro selecionado --- #
    config = filtros[filtro_atual]
    png_filtro = config['imagem']

    # --- Percorrer cada rosto detectado --- #
    for rosto in rostos:
        # --- Obter os pontos de referência
        _, x_esq, y_esq = rosto[234]
        _, x_dir, y_dir = rosto[454]

        # --- Calcular a largura do rosto --- #
        largura_rosto = math.hypot(x_dir - x_esq, y_dir - y_esq)

        # --- Calcular o ângulo de inclinação da cabeça --- #
        radianos = math.atan2(y_dir - y_esq, x_dir - x_esq)
        angulo = -math.degrees(radianos)

        # --- Aplicar os filtros que estiverem ativos --- #
        for config in filtros.values():
            png_filtro = config['imagem']

            if config['ativo'] and png_filtro is not None:
                alt_orig, larg_orig = png_filtro.shape[:2]
                _, x_ancora, y_ancora = rosto[config['ancora']]

                # --- Definir a largura e altura proporcional do filtro --- #
                nova_largura = int(largura_rosto * config['escala'])
                nova_altura = int(alt_orig * (nova_largura / larg_orig))

                # --- Redimensionar e rotacionar apenas se as dimensões forem válidas --- #
                if nova_largura > 0 and nova_altura > 0:
                    filtro_redim = cv2.resize(png_filtro, (nova_largura , nova_altura))
                    filtro_rot = rotacionar_imagem(filtro_redim, angulo)

                    # --- Calcular o deslocamento vertical para acompanhar a inclinação da cabeça --- #
                    desloc_y = nova_altura * config['deslocamento_y']
                    x_centro = int(x_ancora - desloc_y * math.sin(radianos))
                    y_centro = int(y_ancora - desloc_y * math.cos(radianos))

                    # --- Obter as novas dimensões após a rotação e colocar na captura --- #
                    alt_rot, larg_rot = filtro_rot.shape[:2]
                    pos_x = x_centro - (larg_rot // 2)
                    pos_y = y_centro - (alt_rot // 2)
                    imagem = sobrepor_png(imagem, filtro_rot, [pos_x, pos_y])

    # --- Mostrar o status visual --- #
    status_filtro = ' | '.join(
        [f'[{tecla} {dados["nome"]}]: {"ON" if dados["ativo"] else "OFF"}'
        for tecla, dados in filtros.items()]
    )

    # --- Exibir as instruções na tela --- #
    cv2.putText(
        imagem,
        f'FILTRO: {status_filtro} | [0] Limpar | [Q] Sair',
        (20, 40),
        cv2.FONT_HERSHEY_PLAIN,
        1.4,
        (0, 255, 0),
        2
    )

    # --- Mostrar a captura --- #
    cv2.imshow('Filtro', imagem)

    # --- Capturar a tecla pressionada --- #
    tecla = cv2.waitKey(1) & 0xFF
    if tecla == ord('q'):
        break
    elif tecla == ord('0'):
        for dados in filtros.values():
            dados['ativo'] = False
    elif chr(tecla) in filtros:
        filtros[chr(tecla)]['ativo'] = not filtros[chr(tecla)]['ativo']
