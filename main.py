import pygame
import menu
import over
from game import Game, Player

pygame.init()

# --- Configuración ---
WIDTH, HEIGHT = 1050, 675
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Madisson Vera: Ruins of Time")

# --- Juego ---
game = Game(screen)
game.load_level(game.level)

# --- Fondo ---
bg_image = pygame.image.load('images/bg.webp').convert()
bg_image = pygame.transform.scale(bg_image, (WIDTH, HEIGHT))
bg_rect = bg_image.get_rect()

# --- Jugador ---
player = Player(game)
game.player = player

# --- Loop principal ---
run = True
while run:
    game.clock.tick(game.fps)

    # --- Eventos ---
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False

        # --- Pantalla WIN ---
        if game.game_over == 2:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    run = False
                    over.main()  # Regresa al menú

    # --- Dibujar fondo ---
    screen.blit(bg_image, bg_rect)

    # --- Dibujar mundo ---
    game.world.draw()

    game.lava_group.draw(screen)
    game.diamond_group.draw(screen)
    game.key_group.draw(screen)
    game.door_group.draw(screen)

    game.ghost_group.update()
    game.ghost_group.draw(screen)

    # --- Reinicio tras daño (lava) ---
    if game.player.paused_after_damage:
        keys = pygame.key.get_pressed()
        if keys[pygame.K_r]:
            game.restart_level()

    # --- WIN ---
    if game.game_over == 2:
        screen.blit(game.win_img, game.win_rect)

        font = pygame.font.Font(None, 40)
        text = font.render("Press ENTER to return to menu", True, (24, 24, 24))
        screen.blit(
            text,
            (game.width // 2 - text.get_width() // 2,
             game.height - 80)
        )

        pygame.display.update()
        continue

    # --- Update jugador ---
    player.update()

    pygame.display.update()

pygame.quit()