import pygame
import sys

pygame.init()

WIDTH, HEIGHT = 1050, 675
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Madisson Vera: Ruins of Time")
clock = pygame.time.Clock()
FPS = 60

WHITE = (255, 255, 255)

bg = pygame.image.load("images/bg2.jpg").convert()
bg = pygame.transform.scale(bg, (WIDTH, HEIGHT))

title_img = pygame.image.load("images/title.png").convert_alpha()
title_rect = title_img.get_rect(center=(WIDTH // 2, 160))

start_img = pygame.image.load("images/start_btn 7.png").convert_alpha()
exit_img  = pygame.image.load("images/exit_btn 7.png").convert_alpha()
yes_img   = pygame.image.load("images/yes_btn 7.png").convert_alpha()
no_img    = pygame.image.load("images/no_btn 7.png").convert_alpha()

BTN_SCALE = 0.85

def scale(img):
    return pygame.transform.scale(
        img,
        (int(img.get_width() * BTN_SCALE),
         int(img.get_height() * BTN_SCALE))
    )

start_img = scale(start_img)
exit_img  = scale(exit_img)
yes_img   = scale(yes_img)
no_img    = scale(no_img)

# --- Rectángulos (más separados) ---
start_rect = start_img.get_rect(center=(WIDTH // 2 - 160, 400))
exit_rect  = exit_img.get_rect(center=(WIDTH // 2 + 160, 400))

yes_rect = yes_img.get_rect(center=(WIDTH // 2 - 120, 470))
no_rect  = no_img.get_rect(center=(WIDTH // 2 + 120, 470))

# --- Fuente para créditos ---
font = pygame.font.SysFont("Pixel", 32, bold=True)

# --- Estados ---
menu_active = True
confirm_exit = False

# --- Funciones ---
def draw_menu():
    screen.blit(bg, (0, 0))
    screen.blit(title_img, title_rect)
    screen.blit(start_img, start_rect)
    screen.blit(exit_img, exit_rect)
    credit_text = font.render("Karma Sei", True, WHITE)
    screen.blit(credit_text, (30, HEIGHT - 50))

def draw_confirm_exit():
    screen.blit(bg, (0, 0))
    screen.blit(title_img, title_rect)
    screen.blit(yes_img, yes_rect)
    screen.blit(no_img, no_rect)

def button_hover(rect, pos):
    return rect.collidepoint(pos)

def hover_effect(img, rect):
    hover = img.copy()
    hover.fill((255, 255, 255, 60), special_flags=pygame.BLEND_RGBA_ADD)
    screen.blit(hover, rect)

def fade_out():
    fade = pygame.Surface((WIDTH, HEIGHT))
    fade.fill((0, 0, 0))
    for alpha in range(0, 255, 12):
        fade.set_alpha(alpha)
        screen.blit(fade, (0, 0))
        pygame.display.update()
        clock.tick(60)

# --- Bucle principal ---
while menu_active:
    clock.tick(FPS)
    mouse_pos = pygame.mouse.get_pos()
    click = False

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            click = True

    if not confirm_exit:
        draw_menu()

        # START
        if button_hover(start_rect, mouse_pos):
            hover_effect(start_img, start_rect)
            if click:
                fade_out()
                print("Iniciando el juego...")
                menu_active = False

        # EXIT
        if button_hover(exit_rect, mouse_pos):
            hover_effect(exit_img, exit_rect)
            if click:
                confirm_exit = True

    else:
        draw_confirm_exit()

        # YES
        if button_hover(yes_rect, mouse_pos):
            hover_effect(yes_img, yes_rect)
            if click:
                pygame.quit()
                sys.exit()

        # NO
        if button_hover(no_rect, mouse_pos):
            hover_effect(no_img, no_rect)
            if click:
                confirm_exit = False

    pygame.display.update()