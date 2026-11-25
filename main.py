import pygame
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


pantalla = "menu"

# Mida del nivell
longitud_nivel = 9000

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

gravedad = 1500
forca_salt = -600
velocidad_jugador = 300
velocidad_bajada = 400

jugador_rect = pygame.Rect(
    jugador_x,
    jugador_y,
    jugador_width,
    jugador_height
)

altura_plataforma_superior = terra_y - 129

obstaculos = [
    # Tres plataformas ascendentes
    pygame.Rect(183, terra_y - 60, 203, 27),
    pygame.Rect(430, terra_y - 95, 203, 27),
    pygame.Rect(673, altura_plataforma_superior, 197, 27),
    # Tres blocs alineats amb la plataforma superior
    pygame.Rect(995, altura_plataforma_superior, 104, 61),
    pygame.Rect(1186, altura_plataforma_superior, 79, 56),
    pygame.Rect(1333, altura_plataforma_superior, 87, 56),
]

ancho_trampa = 48
alto_trampa = 48
huecos_trampa = [
    (obstaculos[2].right, obstaculos[3].left),
    (obstaculos[3].right, obstaculos[4].left),
    (obstaculos[4].right, obstaculos[5].left),
]
trampas = [
    pygame.Rect((inicio + fin - ancho_trampa) // 2, terra_y - alto_trampa, ancho_trampa, alto_trampa)
    for inicio, fin in huecos_trampa
]
superficies_solidas = obstaculos + trampas

# Bucle principal
running = True

clock = pygame.time.Clock()

while running:

    delta_time = clock.tick(60) / 1000

    # Manejar esdeveniments
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                pantalla = "menu"

            if event.key in (pygame.K_SPACE, pygame.K_w):

                if pantalla == "nivel1" and jugador_en_superficie:
                    jugador_velocidad_y = forca_salt
                    jugador_en_superficie = False

        if event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:

                for index, (imagen, y) in enumerate(botons):

                    boto = obtenir_rect_boto(imagen, y, boton_escalas[index])

                    if boto.collidepoint(event.pos):

                        if imagen == play_img:
                            pantalla = "nivel1"
                            jugador_y = terra_y - jugador_height
                            jugador_velocidad_y = 0
                            jugador_en_superficie = True

                        elif imagen == ranking_img:
                            pantalla = "ranking"

                        elif imagen == exit_img:
                            running = False


    if pantalla == "nivel1":
        teclas = pygame.key.get_pressed()
        direccion_x = int(teclas[pygame.K_d] or teclas[pygame.K_RIGHT]) - int(
            teclas[pygame.K_a] or teclas[pygame.K_LEFT]
        )

        if direccion_x < 0:
            jugador_mira_esquerra = True
        elif direccion_x > 0:
            jugador_mira_esquerra = False

        # Moviment horitzontal i col·lisió amb els obstacles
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

        for obstaculo in superficies_solidas:
            if jugador_rect_mundo.colliderect(obstaculo):
                if direccion_x > 0:
                    jugador_x = obstaculo.left - jugador_width
                elif direccion_x < 0:
                    jugador_x = obstaculo.right
                jugador_rect_mundo.x = round(jugador_x)

        if teclas[pygame.K_s] and jugador_y + jugador_height < terra_y:
            jugador_velocidad_y = max(jugador_velocidad_y, velocidad_bajada)

        jugador_y_anterior = jugador_y
        jugador_en_superficie = False
        jugador_velocidad_y += gravedad * delta_time
        jugador_y += jugador_velocidad_y * delta_time

        jugador_rect_mundo.x = round(jugador_x)
        jugador_rect_mundo.y = round(jugador_y)

        for obstaculo in superficies_solidas:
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
            elif (
                jugador_velocidad_y < 0
                and jugador_y_anterior >= obstaculo.bottom
                and jugador_y <= obstaculo.bottom
            ):
                jugador_y = obstaculo.bottom
                jugador_velocidad_y = 0

        if jugador_y + jugador_height >= terra_y:
            jugador_y = terra_y - jugador_height
            jugador_velocidad_y = 0
            jugador_en_superficie = True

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

    elif pantalla == "nivel1":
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
                pygame.draw.polygon(
                    screen,
                    (177, 112, 78),
                    [
                        (rect_trampa.x + 2, rect_trampa.y + 10),
                            (rect_trampa.x + 12, rect_trampa.y + 4),
                            (rect_trampa.centerx, rect_trampa.y + 23),
                            (rect_trampa.right - 12, rect_trampa.y + 3),
                            (rect_trampa.right - 2, rect_trampa.y + 8),
                        (rect_trampa.right - 2, rect_trampa.bottom),
                        (rect_trampa.x + 2, rect_trampa.bottom),
                    ]
                )

        for obstaculo in obstaculos:
            rect_obstaculo = obstaculo.move(-round(camera_x), 0)
            if screen.get_rect().colliderect(rect_obstaculo):
                pygame.draw.rect(screen, (150, 65, 40), rect_obstaculo)

        imagen_personaje = personaje_img_esquerra if jugador_mira_esquerra else personaje_img
        screen.blit(imagen_personaje, jugador_rect)

        # Text del nivell
        font = pygame.font.Font(None, 40)

        texto = font.render("NIVEL 1", True, (255, 255, 255))

        screen.blit(texto, (20, 20))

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