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
    (play_img, 250),
    (ranking_img, 340),
    (exit_img, 430)
]

boton_escalas = [1.0] * len(botons)


def obtenir_rect_boto(imagen, y, escala=1.0):
    mida = (round(imagen.get_width() * escala), round(imagen.get_height() * escala))
    boto = pygame.Rect(0, 0, *mida)
    boto.center = (screen_width // 2, y)
    return boto


pantalla = "menu"
# Jugador
jugador_x = 100
jugador_y = 450

jugador_width = 50
jugador_height = 70

jugador_velocidad_y = 0

gravedad = 1500
forca_salt = -600

jugador_rect = pygame.Rect(
    jugador_x,
    jugador_y,
    jugador_width,
    jugador_height
)

terra_y = 520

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

            if event.key == pygame.K_SPACE:

                if pantalla == "nivel1" and jugador_y + jugador_height >= terra_y:
                    jugador_velocidad_y = forca_salt

        if event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:

                for index, (imagen, y) in enumerate(botons):

                    boto = obtenir_rect_boto(imagen, y, boton_escalas[index])

                    if boto.collidepoint(event.pos):

                        if imagen == play_img:
                            pantalla = "nivel1"
                            jugador_y = 450
                            jugador_velocidad_y = 0

                        elif imagen == ranking_img:
                            pantalla = "ranking"

                        elif imagen == exit_img:
                            running = False


    if pantalla == "nivel1":
        jugador_velocidad_y += gravedad * delta_time
        jugador_y += jugador_velocidad_y * delta_time

        if jugador_y + jugador_height >= terra_y:
            jugador_y = terra_y - jugador_height
            jugador_velocidad_y = 0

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
        # Fons del nivell
        screen.fill((80, 180, 100))

        # Terra
        pygame.draw.rect(
            screen,
            (100, 60, 30),
            (0, terra_y, screen_width, screen_height - terra_y)
        )

        # Jugador provisional
        pygame.draw.rect(
            screen,
            (200, 255, 100),
            jugador_rect
        )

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