
import pygame

# Inicialitzar Pygame
pygame.init()

# Configurar la pantalla (mida de la pantalla)
screen_width = 800
screen_height = 600
screen = pygame.display.set_mode((screen_width, screen_height))

#Títol que apareix a la finestra del joc a la part superior 
pygame.display.set_caption("Lava Escape")

# Títol del joc imatge
titulo = pygame.image.load("assets/images/Logo de videojuego Lava Run volcánico.png")
escala = min((screen_width * 0.55) / titulo.get_width(), (screen_height * 0.3) / titulo.get_height(), 1)
titulo = pygame.transform.smoothscale(titulo, (int(titulo.get_width() * escala), int(titulo.get_height() * escala)))
titulo_rect = titulo.get_rect(center=(screen_width // 2, screen_height // 6))

# Crear els botons
font = pygame.font.Font(None, 40)

botons = [
    ("PLAY", 250),
    ("RANKING", 340),
    ("EXIT", 430)
]


pantalla = "menu"

# Bucle principal
running = True

while running:

    # Manejar esdeveniments
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:

                for text, y in botons:
                    boto = pygame.Rect(0, 0, 250, 65)
                    boto.center = (screen_width // 2, y)

                    if boto.collidepoint(event.pos):

                        if text == "PLAY":
                            pantalla = "menu"

                        elif text == "RANKING":
                           pantalla = "ranking"

                        elif text == "EXIT":
                            running = False

    # Dibuixar a la pantalla
    screen.fill((20, 100, 50))
    screen.blit(titulo, titulo_rect)

    # Dibuixar els botons
    for text, y in botons:

        boto = pygame.Rect(0, 0, 250, 65)
        boto.center = (screen_width // 2, y)

        if boto.collidepoint(pygame.mouse.get_pos()):
            color = (100, 220, 120)
        else:
            color = (50, 160, 75)

        pygame.draw.rect(screen, color, boto, border_radius=15)

        text_surface = font.render(text, True, (255, 255, 255))
        text_rect = text_surface.get_rect(center=boto.center)

        screen.blit(text_surface, text_rect)

    # Actualitzar la pantalla
    pygame.display.flip()

    # Limitar la velocitat
    pygame.time.Clock().tick(60)

# Sortir de Pygame
pygame.quit()
