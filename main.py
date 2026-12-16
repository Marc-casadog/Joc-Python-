import pygame
import json
import math
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets" / "images"

# Inicialitzar Pygame
pygame.init()

# Configurar la pantalla (mida de la pantalla)
screen_width = 800
screen_height = 600
screen = pygame.display.set_mode((screen_width, screen_height))

# Títol que apareix a la finestra del joc a la part superior
pygame.display.set_caption("Lava Escape")

# Fons del nivell
fondo_juego = pygame.image.load(
    str(BASE_DIR / "fondojuego.png")
).convert()

# Adaptar el fons a l'altura de la pantalla
escala_fondo = screen_height / fondo_juego.get_height()

mida_fondo = (
    round(fondo_juego.get_width() * escala_fondo),
    screen_height
)

fondo_juego = pygame.transform.smoothscale(
    fondo_juego,
    mida_fondo
)

# Títol del joc imatge
titulo = pygame.image.load(str(BASE_DIR / "image.png"))

escala = min((screen_width * 0.55) / titulo.get_width(), (screen_height * 0.3) / titulo.get_height(), 1)

titulo = pygame.transform.smoothscale(titulo, (int(titulo.get_width() * escala), int(titulo.get_height() * escala)))

titulo_rect = titulo.get_rect(center=(screen_width // 2, screen_height // 6))


# Carregar les imatges dels botons
play_img = pygame.image.load(str(ASSETS_DIR / "Botón PLAY de lava y jungla.png"))
ranking_img = pygame.image.load(str(ASSETS_DIR / "Botón Ranking de Lava y Jungla.png"))
exit_img = pygame.image.load(str(ASSETS_DIR / "Botón EXIT de lava y jungla.png"))

# Canviar la mida de les imatges
play_img = pygame.transform.scale(play_img, (250, 65))
ranking_img = pygame.transform.scale(ranking_img, (250, 65))
exit_img = pygame.transform.scale(exit_img, (250, 65))


# Crear els botons
botons = [
    (play_img, 265),
    (ranking_img, 340),
    (exit_img, 415)
]

boton_escalas = [1.0] * len(botons)


def obtenir_rect_boto(imagen, y, escala=1.0):
    mida = (round(imagen.get_width() * escala), round(imagen.get_height() * escala))
    boto = pygame.Rect(0, 0, *mida)
    boto.center = (screen_width // 2, y)
    return boto


# # Boton pequeno en la esquina inferior derecha para reiniciar el progreso.
boton_reiniciar_niveles = pygame.Rect(670, 545, 118, 43)


def dibuixar_barra_progreso():
    inicio = 100
    meta = longitud_nivel - jugador_width
    progreso = (jugador_x - inicio) / (meta - inicio)
    progreso = max(0.0, min(1.0, progreso))

    barra_rect = pygame.Rect(245, 22, 310, 14)
    pygame.draw.rect(screen, (43, 25, 32), barra_rect, border_radius=7)
    pygame.draw.rect(screen, (255, 224, 205), barra_rect, 2, border_radius=7)

    progreso_width = round(barra_rect.width * progreso)
    if progreso_width > 0:
        progreso_rect = pygame.Rect(
            barra_rect.left,
            barra_rect.top,
            progreso_width,
            barra_rect.height
        )
        pygame.draw.rect(screen, (226, 111, 58), progreso_rect, border_radius=7)

    circulo_x = round(barra_rect.left + barra_rect.width * progreso)
    circulo_y = barra_rect.centery
    pygame.draw.circle(screen, (43, 25, 32), (circulo_x, circulo_y), 10)
    pygame.draw.circle(screen, (255, 166, 77), (circulo_x, circulo_y), 7)

    font_barra = pygame.font.Font(None, 26)
    texto_meta = font_barra.render("META", True, (255, 255, 255))
    screen.blit(texto_meta, (barra_rect.right + 10, barra_rect.top - 5))


pantalla = "menu"
reinicio_pendiente = False

# # Boton de reinicio y botones para confirmar o cancelar el reinicio dentro del nivel.
boton_reiniciar_nivel = pygame.Rect(155, 20, 34, 34)
boton_confirmar_reinicio = pygame.Rect(245, 325, 145, 52)
boton_cancelar_reinicio = pygame.Rect(410, 325, 145, 52)

# Mida del nivell
longitud_nivel = 9000
nivel_actual = 1

# # Ruta del guardado automatico y progreso desbloqueado.
SAVE_FILE = BASE_DIR / "savegame.json"


# # Cargar el progreso guardado al iniciar el juego.
def cargar_progreso():
    global nivel_actual
    try:
        with open(SAVE_FILE, "r", encoding="utf-8") as archivo:
            datos = json.load(archivo)
        nivel_actual = max(1, int(datos.get("nivel_actual", 1)))
    except (FileNotFoundError, json.JSONDecodeError, OSError, ValueError, TypeError):
        nivel_actual = 1


# # Guardar automaticamente el nivel desbloqueado.
def guardar_progreso(nivel_guardado=None):
    global nivel_actual
    if nivel_guardado is None:
        nivel_guardado = nivel_actual
    datos = {
        "nivel_actual": max(nivel_actual, nivel_guardado),
        "siguiente_nivel": max(nivel_actual, nivel_guardado) + 1,
    }
    try:
        with open(SAVE_FILE, "w", encoding="utf-8") as archivo:
            json.dump(datos, archivo, ensure_ascii=False, indent=2)
    except OSError:
        pass


# # Restablecer el progreso guardado para que la partida empiece de nuevo en el Nivel 1.
def reiniciar_progreso():
    global nivel_actual
    nivel_actual = 1
    guardar_progreso()


# Posicio de la camera
camera_x = 0

# Jugador
jugador_x = 100

jugador_width = 60
jugador_height = 84
terra_y = 520
jugador_y = terra_y - jugador_height

personaje_img = pygame.image.load(str(BASE_DIR / "personaje.png")).convert_alpha()
personaje_img = pygame.transform.smoothscale(
    personaje_img, 
    (jugador_width, jugador_height)
)
personaje_img_esquerra = pygame.transform.flip(personaje_img, True, False)
jugador_mira_esquerra = False

jugador_velocidad_y = 0
jugador_en_superficie = True
coyote_maximo = 0.12
coyote_actual = 0.0
buffer_salto = 0.0
buffer_salto_maximo = 0.12

gravedad = 1650
forca_salt = -680
velocidad_salto_corto = -420
velocidad_jugador = 300
velocidad_bajada = 850

jugador_rect = pygame.Rect(
    jugador_x,
    jugador_y,
    jugador_width,
    jugador_height
)

# Grupos de plataformas bajas: x, altura sobre el suelo, anchura y grosor.
plataformas = [
    pygame.Rect(x, terra_y - altura, ancho, grosor)
    for x, altura, ancho, grosor in [
        # Inicio: grupo compacto.
        (250, 110, 220, 18), (540, 125, 145, 14), (770, 105, 205, 16),
        # Pareja larga con una separacion mayor.
        (1710, 100, 260, 14), (2030, 105, 180, 14),
        # Tramo con cuatro apoyos de longitudes variadas.
        (3000, 105, 145, 14), (3180, 100, 210, 14),
        (3440, 110, 150, 12), (3640, 125, 140, 16),
        # Dos plataformas largas y separadas.
        (4300, 100, 270, 14), (4760, 105, 220, 14),
        # Grupo con una plataforma central ancha.
        (5620, 110, 150, 12), (5840, 100, 260, 14),
        (6170, 105, 160, 14),
        # Salto largo y aterrizaje final.
        (6920, 100, 260, 14), (7440, 105, 160, 14),
        (8400, 110, 170, 14), (8640, 125, 130, 12),
        (8820, 105, 160, 14),
    ]
]

# Obstaculos bajos apoyados en el suelo: x, ancho y altura.
obstaculos_suelo = [
    pygame.Rect(x, terra_y - altura, ancho, altura)
    for x, ancho, altura in [
        (1040, 80, 44), (1380, 80, 54),
        (2450, 90, 50), (2860, 85, 48),
        (3830, 90, 44), (4140, 85, 58),
        (5050, 95, 50), (5410, 95, 62),
        (6360, 95, 48), (6760, 95, 60),
        (7700, 85, 45), (8070, 85, 55),
    ]
]

# Dos pinchos triangulares por trampa, apoyados en el suelo.
ancho_trampa = 18
alto_trampa = 24
trampas = [
    pygame.Rect(x + desplazamiento, terra_y - alto_trampa, ancho_trampa, alto_trampa)
    for x in [
        700, 980, 1180, 1325, 1490, 1640, 1790, 1980, 2220, 2370,
        2630, 2780, 3150, 3600, 3770, 3940, 4090, 4250, 4640, 5000,
        5190, 5340, 5550, 5780, 6110, 6460, 6610, 6860, 7010, 7200,
        7350, 7630, 7810, 7960, 8170, 8320, 8470, 8620, 8780,
    ]
    for desplazamiento in (0, 26)
]

# Techos flotantes con pinchos invertidos debajo.
techos = [
    pygame.Rect(x, y, ancho, grosor)
    for x, y, ancho, grosor in [
        (1710, 255, 260, 16),
        (3195, 245, 180, 16),
        (4300, 235, 270, 16),
        (5840, 260, 260, 16),
        (6920, 245, 260, 16),
    ]
]
ancho_pincho_invertido = 18
alto_pincho_invertido = 20
trampas_superiores = [
    pygame.Rect(
        techo.left + desplazamiento,
        techo.bottom,
        ancho_pincho_invertido,
        alto_pincho_invertido
    )
    for techo in techos
    for desplazamiento in (18, techo.width - ancho_pincho_invertido)
]

rectangulos_nivel = obstaculos_suelo + plataformas + techos

# # Copia original de todas las piezas del Nivel 1 para poder volver a cargarlo.
plataformas_nivel1 = plataformas.copy()
obstaculos_nivel1 = obstaculos_suelo.copy()
trampas_nivel1 = trampas.copy()
techos_nivel1 = techos.copy()
trampas_superiores_nivel1 = trampas_superiores.copy()

# # Configuracion alternativa del Nivel 2 con piezas nuevas y distribucion diferente.
plataformas_nivel2 = [
    pygame.Rect(x, terra_y - altura, ancho, grosor)
    for x, altura, ancho, grosor in [
        # # Alturas similares a las del Nivel 1: todas alcanzables con un salto normal.
        (320, 95, 150, 14), (520, 110, 180, 14), (760, 125, 125, 12),
        (1050, 105, 210, 16), (1480, 100, 120, 12), (1710, 125, 190, 14),
        (2100, 110, 145, 14), (2420, 120, 260, 16),
        (2920, 100, 160, 14), (3180, 115, 220, 14), (3550, 125, 150, 12),
        (3890, 105, 170, 14), (4260, 100, 260, 16), (4660, 125, 140, 14),
        (4960, 110, 210, 14), (5300, 120, 170, 12),
        (5660, 95, 250, 16), (6080, 115, 180, 14), (6420, 125, 260, 16),
        (6810, 105, 150, 12), (7160, 120, 220, 14), (7560, 100, 180, 16),
        (7920, 125, 150, 14), (8240, 110, 240, 14), (8660, 120, 160, 14),
    ]
]

obstaculos_nivel2 = [
    pygame.Rect(x, terra_y - altura, ancho, altura)
    for x, ancho, altura in [
        # # Obstaculos bajos con la misma altura segura aproximada del Nivel 1.
        (920, 100, 50), (1320, 70, 42), (1980, 110, 58),
        (2710, 95, 52), (3460, 110, 60), (4110, 85, 48),
        (4550, 120, 62), (5180, 90, 52), (5940, 105, 58),
        (6700, 95, 58), (7440, 115, 60), (8140, 80, 46),
        (8540, 100, 62),
    ]
]

trampas_nivel2 = [
    pygame.Rect(x + desplazamiento, terra_y - alto_trampa, ancho_trampa, alto_trampa)
    for x in [
        650, 1020, 1580, 1840, 2240, 2520, 2830, 3080, 3680, 4020,
        4380, 4740, 5080, 5480, 5780, 6200, 6540, 6920, 7280, 7800,
        8050, 8380, 8520, 8780,
    ]
    for desplazamiento in (0, 26)
]

techos_nivel2 = [
    pygame.Rect(x, y, ancho, grosor)
    for x, y, ancho, grosor in [
        # # Techos altos, igual que el Nivel 1, para no bloquear el salto.
        (520, 255, 180, 16), (1050, 245, 210, 16),
        (2420, 255, 260, 16), (3180, 245, 220, 16),
        (4260, 255, 260, 16), (5300, 245, 170, 16),
        (6420, 255, 260, 16), (7160, 245, 220, 16),
        (8240, 255, 240, 16),
    ]
]

trampas_superiores_nivel2 = [
    pygame.Rect(
        techo.left + desplazamiento,
        techo.bottom,
        ancho_pincho_invertido,
        alto_pincho_invertido
    )
    for techo in techos_nivel2
    for desplazamiento in (18, techo.width - ancho_pincho_invertido)
]


# # Cambiar todas las piezas, trampas y la corona segun el nivel seleccionado.
def configurar_nivel():
    global plataformas, obstaculos_suelo, trampas, techos
    global trampas_superiores, rectangulos_nivel, corona_rect

    if nivel_actual == 1:
        plataformas = plataformas_nivel1
        obstaculos_suelo = obstaculos_nivel1
        trampas = trampas_nivel1
        techos = techos_nivel1
        trampas_superiores = trampas_superiores_nivel1
        rectangulos_nivel = obstaculos_suelo + plataformas + techos
        ultima_plataforma = plataformas[-1]
        corona_rect = pygame.Rect(
            ultima_plataforma.centerx - 32,
            ultima_plataforma.top - 72,
            64,
            72
        )
    elif nivel_actual == 2:
        plataformas = plataformas_nivel2
        obstaculos_suelo = obstaculos_nivel2
        trampas = trampas_nivel2
        techos = techos_nivel2
        trampas_superiores = trampas_superiores_nivel2
        rectangulos_nivel = obstaculos_suelo + plataformas + techos

        ultima_plataforma = plataformas[-1]
        corona_rect = pygame.Rect(
            ultima_plataforma.centerx - 32,
            ultima_plataforma.top - 72,
            64,
            72
        )

# Bucle principal
running = True

clock = pygame.time.Clock()

botones_muerte = [
    ("REINICIAR NIVEL", pygame.Rect(230, 320, 340, 64), "reiniciar"),
    ("VOLVER AL MENÚ", pygame.Rect(230, 410, 340, 64), "menu"),
]

# # Botones de la pantalla de victoria.
botones_victoria = [
    ("SIGUIENTE NIVEL", pygame.Rect(230, 365, 340, 64), "siguiente"),
    ("VOLVER AL MENÚ", pygame.Rect(230, 445, 340, 64), "menu"),
]

# # Corona colocada encima del ultimo rectangulo de plataforma del nivel.
ultima_plataforma = plataformas[-1]
corona_rect = pygame.Rect(
    ultima_plataforma.centerx - 32,
    ultima_plataforma.top - 72,
    64,
    72
)

fondo_oscuro = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
fondo_oscuro.fill((15, 8, 20, 190))


def iniciar_nivel(numero=None):
    global pantalla, jugador_x, jugador_y, jugador_velocidad_y
    global jugador_en_superficie, coyote_actual, buffer_salto
    global camera_x, jugador_mira_esquerra, nivel_actual

    if numero is not None:
        nivel_actual = numero
    configurar_nivel()
    pantalla = "nivel"
    jugador_x = 100
    jugador_y = terra_y - jugador_height
    jugador_velocidad_y = 0
    jugador_en_superficie = True
    coyote_actual = coyote_maximo
    buffer_salto = 0.0
    camera_x = 0
    jugador_mira_esquerra = False
    guardar_progreso()


cargar_progreso()


while running:

    delta_time = clock.tick(60) / 1000

    # Manejar esdeveniments
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                if reinicio_pendiente:
                    reinicio_pendiente = False
                else:
                    pantalla = "menu"

            if event.key in (pygame.K_SPACE, pygame.K_w):

                if pantalla == "nivel" and not reinicio_pendiente and jugador_en_superficie:
                    jugador_velocidad_y = forca_salt
                    jugador_en_superficie = False
                    coyote_actual = 0.0
                    buffer_salto = 0.0
                elif pantalla == "nivel" and not reinicio_pendiente:
                    buffer_salto = buffer_salto_maximo

        if event.type == pygame.KEYUP:
            if event.key in (pygame.K_SPACE, pygame.K_w):
                if jugador_velocidad_y < velocidad_salto_corto:
                    jugador_velocidad_y = velocidad_salto_corto

        if event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:

                if pantalla == "menu":
                    for index, (imagen, y) in enumerate(botons):

                        boto = obtenir_rect_boto(imagen, y, boton_escalas[index])

                        if boto.collidepoint(event.pos):

                            if imagen == play_img:
                                iniciar_nivel()

                            elif imagen == ranking_img:
                                pantalla = "ranking"

                            elif imagen == exit_img:
                                running = False

                    # # Reiniciar niveles desde el boton situado a la derecha del menu.
                    if boton_reiniciar_niveles.collidepoint(event.pos):
                        reiniciar_progreso()

                elif pantalla == "muerte":
                    for _, boton, accion in botones_muerte:
                        if boton.collidepoint(event.pos):
                            if accion == "reiniciar":
                                iniciar_nivel()
                            else:
                                pantalla = "menu"
                            break
                elif pantalla == "victoria":
                    for _, boton, accion in botones_victoria:
                        if boton.collidepoint(event.pos):
                            if accion == "siguiente":
                                iniciar_nivel(nivel_actual + 1)
                            else:
                                pantalla = "menu"
                            break
                elif pantalla == "nivel":
                    if reinicio_pendiente:
                        if boton_confirmar_reinicio.collidepoint(event.pos):
                            reinicio_pendiente = False
                            iniciar_nivel()
                        elif boton_cancelar_reinicio.collidepoint(event.pos):
                            reinicio_pendiente = False
                    elif boton_reiniciar_nivel.collidepoint(event.pos):
                        reinicio_pendiente = True


    if pantalla == "nivel" and not reinicio_pendiente:
        teclas = pygame.key.get_pressed()
        direccion_x = int(teclas[pygame.K_d] or teclas[pygame.K_RIGHT]) - int(
            teclas[pygame.K_a] or teclas[pygame.K_LEFT]
        )

        if direccion_x < 0:
            jugador_mira_esquerra = True
        elif direccion_x > 0:
            jugador_mira_esquerra = False

        # Las plataformas se atraviesan por los lados; los bloques del suelo no.
        jugador_x += direccion_x * velocidad_jugador * delta_time

        jugador_x = max(
            0,
            min(jugador_x, longitud_nivel - jugador_width)
        )

        jugador_rect_mundo = pygame.Rect(
            round(jugador_x),
            round(jugador_y),
            jugador_width,
            jugador_height
        )

        for obstaculo in obstaculos_suelo:
            if jugador_rect_mundo.colliderect(obstaculo):
                if direccion_x > 0:
                    jugador_x = obstaculo.left - jugador_width
                elif direccion_x < 0:
                    jugador_x = obstaculo.right
                jugador_rect_mundo.x = round(jugador_x)

        if teclas[pygame.K_s] and jugador_y + jugador_height < terra_y:
            jugador_velocidad_y = max(jugador_velocidad_y, velocidad_bajada)

        buffer_salto = max(0.0, buffer_salto - delta_time)

        if jugador_en_superficie:
            coyote_actual = coyote_maximo
        else:
            coyote_actual = max(0.0, coyote_actual - delta_time)

        if buffer_salto > 0.0 and coyote_actual > 0.0:
            jugador_velocidad_y = forca_salt
            jugador_en_superficie = False
            coyote_actual = 0.0
            buffer_salto = 0.0

        jugador_y_anterior = jugador_y
        jugador_en_superficie = False
        jugador_velocidad_y += gravedad * delta_time
        jugador_y += jugador_velocidad_y * delta_time

        jugador_rect_mundo.x = round(jugador_x)
        jugador_rect_mundo.y = round(jugador_y)

        for plataforma in plataformas:
            solapa_horizontal = (
                jugador_rect_mundo.right > plataforma.left
                and jugador_rect_mundo.left < plataforma.right
            )

            if not solapa_horizontal:
                continue

            if (
                jugador_velocidad_y > 0
                and jugador_y_anterior + jugador_height <= plataforma.top
                and jugador_y + jugador_height >= plataforma.top
            ):
                jugador_y = plataforma.top - jugador_height
                jugador_velocidad_y = 0
                jugador_en_superficie = True

        for obstaculo in obstaculos_suelo:
            solapa_horizontal = (
                jugador_rect_mundo.right > obstaculo.left
                and jugador_rect_mundo.left < obstaculo.right
            )

            if not solapa_horizontal:
                continue

            if (
                jugador_velocidad_y > 0
                and jugador_y_anterior + jugador_height <= obstaculo.top
                and jugador_y + jugador_height >= obstaculo.top
            ):
                jugador_y = obstaculo.top - jugador_height
                jugador_velocidad_y = 0
                jugador_en_superficie = True
            jugador_rect_mundo.y = round(jugador_y)

        jugador_rect_mundo.y = round(jugador_y)
        toca_trampa = any(
            jugador_rect_mundo.colliderect(trampa)
            for trampa in trampas + trampas_superiores
        )

        if not toca_trampa and jugador_y + jugador_height >= terra_y:
            jugador_y = terra_y - jugador_height
            jugador_velocidad_y = 0
            jugador_en_superficie = True

        if toca_trampa or jugador_y > screen_height + 120:
            pantalla = "muerte"
            jugador_velocidad_y = 0
            coyote_actual = 0.0
            buffer_salto = 0.0

        # # Al tocar la corona, abrir la pantalla de victoria y desbloquear el siguiente nivel.
        if jugador_rect_mundo.colliderect(corona_rect):
            pantalla = "victoria"
            jugador_velocidad_y = 0
            coyote_actual = 0.0
            buffer_salto = 0.0
            guardar_progreso(nivel_actual + 1)

        # Camera que segueix el jugador
        camera_x = jugador_x - screen_width * 0.45

        # No mostrar espai abans del nivell ni despres
        camera_x = max(
            0,
            min(camera_x, longitud_nivel - screen_width)
        )

        # Posicio del jugador a la pantalla
        jugador_rect.x = round(jugador_x - camera_x)
        jugador_rect.y = round(jugador_y)

    # Dibuixar a la pantalla
    if pantalla == "menu":
        screen.fill((20, 100, 50))

        screen.blit(titulo, titulo_rect)

        # Dibuixar els botons
        for index, (imagen, y) in enumerate(botons):

            rect_base = obtenir_rect_boto(imagen, y)

            objectiu = 1.08 if rect_base.collidepoint(pygame.mouse.get_pos()) else 1.0

            boton_escalas[index] += (objectiu - boton_escalas[index]) * min(1, delta_time * 12)

            boto = obtenir_rect_boto(imagen, y, boton_escalas[index])

            imagen_escala = pygame.transform.smoothscale(imagen, boto.size)

            screen.blit(imagen_escala, boto)

        # # Dibujar el boton derecho para reiniciar el progreso de niveles.
        boton_hover = boton_reiniciar_niveles.collidepoint(pygame.mouse.get_pos())
        color_boton_reinicio = (174, 58, 39) if boton_hover else (112, 43, 37)
        pygame.draw.rect(
            screen,
            (25, 15, 22),
            boton_reiniciar_niveles.move(0, 5),
            border_radius=10
        )
        pygame.draw.rect(
            screen,
            color_boton_reinicio,
            boton_reiniciar_niveles,
            border_radius=10
        )
        pygame.draw.rect(
            screen,
            (255, 166, 77),
            boton_reiniciar_niveles,
            3,
            border_radius=10
        )
        font_reinicio = pygame.font.Font(None, 18)
        texto_reinicio = font_reinicio.render("REINICIAR", True, (255, 239, 220))
        texto_niveles = font_reinicio.render("NIVELES", True, (255, 239, 220))
        screen.blit(
            texto_reinicio,
            texto_reinicio.get_rect(center=(boton_reiniciar_niveles.centerx, 557))
        )
        screen.blit(
            texto_niveles,
            texto_niveles.get_rect(center=(boton_reiniciar_niveles.centerx, 576))
        )

    elif pantalla == "nivel":
        # Dibuixar el fons en moviment
        desplacament_fons = camera_x % fondo_juego.get_width()

        posicio_fons = -desplacament_fons

        while posicio_fons < screen_width:

            screen.blit(
                fondo_juego,
                (round(posicio_fons), 0)
            )

            posicio_fons += fondo_juego.get_width()

        for trampa in trampas:
            rect_trampa = trampa.move(-round(camera_x), 0)
            if screen.get_rect().colliderect(rect_trampa):
                puntos_pincho = [
                    (rect_trampa.left, rect_trampa.bottom),
                    (rect_trampa.centerx, rect_trampa.top),
                    (rect_trampa.right, rect_trampa.bottom),
                ]
                pygame.draw.polygon(screen, (95, 38, 34), puntos_pincho)
                puntos_interior = [
                    (rect_trampa.left + 2, rect_trampa.bottom - 1),
                    (rect_trampa.centerx, rect_trampa.top + 5),
                    (rect_trampa.right - 2, rect_trampa.bottom - 1),
                ]
                pygame.draw.polygon(screen, (226, 111, 58), puntos_interior)

        for rectangulo in rectangulos_nivel:
            rect_nivel = rectangulo.move(-round(camera_x), 0)
            if screen.get_rect().colliderect(rect_nivel):
                pygame.draw.rect(screen, (76, 34, 34), rect_nivel)
                interior = rect_nivel.inflate(-4, -4)
                pygame.draw.rect(screen, (150, 65, 40), interior)
                pygame.draw.rect(
                    screen,
                    (255, 166, 77),
                    (interior.left, interior.top, interior.width, 4)
                )

        for trampa_superior in trampas_superiores:
            rect_pincho = trampa_superior.move(-round(camera_x), 0)
            if screen.get_rect().colliderect(rect_pincho):
                puntos_pincho = [
                    (rect_pincho.left, rect_pincho.top),
                    (rect_pincho.right, rect_pincho.top),
                    (rect_pincho.centerx, rect_pincho.bottom),
                ]
                pygame.draw.polygon(screen, (95, 38, 34), puntos_pincho)
                puntos_interior = [
                    (rect_pincho.left + 2, rect_pincho.top + 1),
                    (rect_pincho.right - 2, rect_pincho.top + 1),
                    (rect_pincho.centerx, rect_pincho.bottom - 4),
                ]
                pygame.draw.polygon(screen, (226, 111, 58), puntos_interior)

        imagen_personaje = personaje_img_esquerra if jugador_mira_esquerra else personaje_img
        screen.blit(imagen_personaje, jugador_rect)

        # # Corona de meta dibujada al final del nivel.
        corona_pantalla = corona_rect.move(-round(camera_x), 0)
        if screen.get_rect().colliderect(corona_pantalla):
            pygame.draw.circle(screen, (255, 215, 70), (corona_pantalla.left + 12, corona_pantalla.top + 46), 8)
            pygame.draw.circle(screen, (255, 215, 70), (corona_pantalla.centerx, corona_pantalla.top + 46), 8)
            pygame.draw.circle(screen, (255, 215, 70), (corona_pantalla.right - 12, corona_pantalla.top + 46), 8)
            puntos_corona = [
                (corona_pantalla.left + 5, corona_pantalla.top + 52),
                (corona_pantalla.left + 9, corona_pantalla.top + 12),
                (corona_pantalla.left + 22, corona_pantalla.top + 30),
                (corona_pantalla.centerx, corona_pantalla.top + 8),
                (corona_pantalla.right - 22, corona_pantalla.top + 30),
                (corona_pantalla.right - 9, corona_pantalla.top + 12),
                (corona_pantalla.right - 5, corona_pantalla.top + 52),
            ]
            pygame.draw.polygon(screen, (255, 215, 70), puntos_corona)

        # Text del nivell
        font = pygame.font.Font(None, 40)

        texto = font.render(f"NIVEL {nivel_actual}", True, (255, 255, 255))

        screen.blit(texto, (20, 20))
        dibuixar_barra_progreso()

        # # Icono de reinicio situado junto al nombre del nivel.
        color_icono = (255, 215, 70) if boton_reiniciar_nivel.collidepoint(pygame.mouse.get_pos()) else (255, 255, 255)
        pygame.draw.rect(screen, (43, 25, 32), boton_reiniciar_nivel, border_radius=7)
        pygame.draw.rect(screen, color_icono, boton_reiniciar_nivel, 2, border_radius=7)
        pygame.draw.arc(
            screen,
            color_icono,
            (boton_reiniciar_nivel.left + 8, boton_reiniciar_nivel.top + 8, 18, 18),
            math.radians(35),
            math.radians(325),
            3
        )
        pygame.draw.polygon(
            screen,
            color_icono,
            [
                (boton_reiniciar_nivel.right - 8, boton_reiniciar_nivel.top + 8),
                (boton_reiniciar_nivel.right - 7, boton_reiniciar_nivel.top + 17),
                (boton_reiniciar_nivel.right - 16, boton_reiniciar_nivel.top + 13),
            ]
        )

        # # Confirmacion modal para evitar reiniciar el nivel por accidente.
        if reinicio_pendiente:
            screen.blit(fondo_oscuro, (0, 0))
            panel_confirmacion = pygame.Rect(190, 185, 420, 230)
            pygame.draw.rect(screen, (43, 25, 32), panel_confirmacion)
            pygame.draw.rect(screen, (255, 166, 77), panel_confirmacion, 4)

            font_confirmacion = pygame.font.Font(None, 38)
            texto_confirmacion = font_confirmacion.render(
                "¿Seguro que quieres reiniciar?",
                True,
                (255, 239, 220)
            )
            screen.blit(
                texto_confirmacion,
                texto_confirmacion.get_rect(center=(400, 255))
            )

            font_accion = pygame.font.Font(None, 34)
            for etiqueta, boton, color in [
                ("SI", boton_confirmar_reinicio, (174, 58, 39)),
                ("CANCELAR", boton_cancelar_reinicio, (85, 67, 55)),
            ]:
                esta_encima = boton.collidepoint(pygame.mouse.get_pos())
                color_boton = (218, 82, 49) if esta_encima and etiqueta == "SI" else color
                pygame.draw.rect(screen, color_boton, boton, border_radius=8)
                pygame.draw.rect(screen, (255, 166, 77), boton, 2, border_radius=8)
                texto_accion = font_accion.render(etiqueta, True, (255, 239, 220))
                screen.blit(texto_accion, texto_accion.get_rect(center=boton.center))

    elif pantalla == "muerte":
        posicio_fons = 0
        while posicio_fons < screen_width:
            screen.blit(fondo_juego, (posicio_fons, 0))
            posicio_fons += fondo_juego.get_width()

        screen.blit(fondo_oscuro, (0, 0))

        panel_muerte = pygame.Rect(120, 100, 560, 410)
        pygame.draw.rect(screen, (43, 25, 32), panel_muerte)
        pygame.draw.rect(screen, (219, 94, 53), panel_muerte, 4)

        font_titulo_muerte = pygame.font.Font(None, 76)
        texto_muerte = font_titulo_muerte.render(
            "HAS MUERTO",
            True,
            (255, 224, 205)
        )
        screen.blit(texto_muerte, texto_muerte.get_rect(center=(400, 205)))

        font_boton_muerte = pygame.font.Font(None, 34)
        posicion_mouse = pygame.mouse.get_pos()
        for texto, boton, _ in botones_muerte:
            esta_encima = boton.collidepoint(posicion_mouse)
            color_boton = (174, 58, 39) if esta_encima else (112, 43, 37)
            pygame.draw.rect(screen, (25, 15, 22), boton.move(0, 5))
            pygame.draw.rect(screen, color_boton, boton)
            pygame.draw.rect(screen, (255, 166, 77), boton, 3)
            etiqueta = font_boton_muerte.render(texto, True, (255, 239, 220))
            screen.blit(etiqueta, etiqueta.get_rect(center=boton.center))

    elif pantalla == "victoria":
        # # Fondo oscuro sobre el nivel completado.
        posicio_fons = 0
        while posicio_fons < screen_width:
            screen.blit(fondo_juego, (posicio_fons, 0))
            posicio_fons += fondo_juego.get_width()

        screen.blit(fondo_oscuro, (0, 0))

        # # Panel central de la victoria.
        panel_victoria = pygame.Rect(120, 70, 560, 460)
        pygame.draw.rect(screen, (43, 25, 32), panel_victoria)
        pygame.draw.rect(screen, (255, 215, 70), panel_victoria, 4)

        # # Simbolo de corona amarillo encima del texto.
        corona_x = 400
        corona_y = 120
        puntos_corona = [
            (corona_x - 58, corona_y + 40),
            (corona_x - 48, corona_y - 18),
            (corona_x - 18, corona_y + 18),
            (corona_x, corona_y - 34),
            (corona_x + 18, corona_y + 18),
            (corona_x + 48, corona_y - 18),
            (corona_x + 58, corona_y + 40),
        ]
        pygame.draw.polygon(screen, (255, 215, 70), puntos_corona)
        pygame.draw.rect(screen, (255, 215, 70), (corona_x - 58, corona_y + 38, 116, 16))
        pygame.draw.circle(screen, (255, 215, 70), (corona_x - 58, corona_y - 18), 8)
        pygame.draw.circle(screen, (255, 215, 70), (corona_x, corona_y - 34), 8)
        pygame.draw.circle(screen, (255, 215, 70), (corona_x + 58, corona_y - 18), 8)

        # # Texto amarillo de victoria.
        font_victoria = pygame.font.Font(None, 82)
        texto_victoria = font_victoria.render("VICTORIA", True, (255, 215, 70))
        screen.blit(texto_victoria, texto_victoria.get_rect(center=(400, 225)))

        # # Botones para continuar o volver al menu principal.
        font_boton_victoria = pygame.font.Font(None, 34)
        posicion_mouse = pygame.mouse.get_pos()
        for texto, boton, _ in botones_victoria:
            esta_encima = boton.collidepoint(posicion_mouse)
            color_boton = (174, 58, 39) if esta_encima else (112, 43, 37)
            pygame.draw.rect(screen, (25, 15, 22), boton.move(0, 5))
            pygame.draw.rect(screen, color_boton, boton)
            pygame.draw.rect(screen, (255, 215, 70), boton, 3)
            etiqueta = font_boton_victoria.render(texto, True, (255, 239, 220))
            screen.blit(etiqueta, etiqueta.get_rect(center=boton.center))

    elif pantalla == "ranking":
        screen.fill((20, 100, 50))

        font = pygame.font.Font(None, 50)

        texto = font.render("RANKING", True, (255, 255, 255))

        screen.blit(texto, texto.get_rect(center=(400, 250)))

        font_pequena = pygame.font.Font(None, 30)

        texto_volver = font_pequena.render(
            "Pulsa ESC para volver",
            True,
            (255, 255, 255)
        )

        screen.blit(texto_volver, texto_volver.get_rect(center=(400, 350)))

    # Actualitzar la pantalla
    pygame.display.flip()

# Sortir de Pygame
pygame.quit()