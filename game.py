import pygame
import json

# --- Música ---
sound_jump = pygame.mixer.Sound('music/jump.mp3')
sound_lava = pygame.mixer.Sound('music/lava.mp3')
sound_door = pygame.mixer.Sound('music/door.mp3')
sound_key = pygame.mixer.Sound('music/key.mp3')
sound_diamond = pygame.mixer.Sound('music/diamond.wav')

class Game:
    def __init__(self, screen):
        self.screen = screen

        self.width = 1050
        self.height = 675
        self.tile_size = 40

        self.clock = pygame.time.Clock()
        self.fps = 60

        self.level = 1
        self.max_level = 3
        self.game_over = 0

        self.win_img = pygame.image.load("images/win.png")
        self.win_rect = self.win_img.get_rect(
            center=(self.width // 2, self.height // 2)
        )

        self.door_group = pygame.sprite.Group()
        self.lava_group = pygame.sprite.Group()
        self.ghost_group = pygame.sprite.Group()
        self.diamond_group = pygame.sprite.Group()
        self.key_group = pygame.sprite.Group()

        self.player = None

    def load_level(self, level):
        with open(f"levels/level{level}.json") as f:
            data = json.load(f)

        self.world = World(self, data)

    def next_level(self):
        self.level += 1

        if self.level > self.max_level:
            self.game_over = 2  # WIN
            return

        self.door_group.empty()
        self.lava_group.empty()
        self.diamond_group.empty()
        self.key_group.empty()

        self.player.rect.x = 100
        self.player.rect.y = self.height - 110
        self.player.has_key = False
        self.player.diamonds = 0

        self.load_level(self.level)

    def restart_level(self):
        self.door_group.empty()
        self.lava_group.empty()
        self.diamond_group.empty()
        self.key_group.empty()
        self.ghost_group.empty()

        self.player.rect.x = 100
        self.player.rect.y = self.height - 110
        self.player.gravity = 0
        self.player.jumped = False
        self.player.has_key = False
        self.player.diamonds = 0
        self.player.paused_after_damage = False
        self.player.show_continue_text = False

        self.load_level(self.level)
        self.game_over = 0

class Player(pygame.sprite.Sprite):
    def __init__(self, game):
        super().__init__()
        self.game = game

        self.images_right = []
        self.images_left = []
        self.index = 0
        self.counter = 0

        for num in range(1, 5):
            img_right = pygame.image.load(f'images/vera{num}.png')
            img_right = pygame.transform.scale(img_right, (40, 80))
            img_left = pygame.transform.flip(img_right, True, False)
            self.images_right.append(img_right)
            self.images_left.append(img_left)

        self.image = self.images_right[self.index]
        self.rect = self.image.get_rect()
        self.rect.x = 100
        self.rect.y = self.game.height - 110

        self.gravity = 0
        self.jumped = False
        self.direction = 1
        self.width = self.image.get_width()
        self.height = self.image.get_height()

        self.invulnerable = False
        self.inv_timer = 0

        self.has_key = False
        self.diamonds = 0

        self.show_continue_text = False
        self.paused_after_damage = False

    def draw_continue_text(self):
        font = pygame.font.Font(None, 40)
        text = font.render("Press R to restart", True, (255, 255, 255))
        self.game.screen.blit(
            text,
            (self.game.width // 2 - text.get_width() // 2,
             self.game.height - 60)
        )

    def take_damage(self):
        if not self.invulnerable:
            ghost = Ghost(self.game, self.rect.centerx, self.rect.centery)
            self.game.ghost_group.add(ghost)

            self.show_continue_text = True
            self.paused_after_damage = True

            self.rect.x = 100
            self.rect.y = self.game.height - 110
            self.gravity = 0

            self.invulnerable = True
            self.inv_timer = 60

    def update(self):
        x = 0
        y = 0

        if self.paused_after_damage:
            self.draw_continue_text()
            return

        key = pygame.key.get_pressed()

        if key[pygame.K_SPACE] and not self.jumped:
            self.gravity = -15
            self.jumped = True
            sound_jump.play()

        if key[pygame.K_LEFT]:
            x -= 5
            self.direction = -1
            self.counter += 1

        if key[pygame.K_RIGHT]:
            x += 5
            self.direction = 1
            self.counter += 1

        if not key[pygame.K_LEFT] and not key[pygame.K_RIGHT]:
            self.counter = 0
            self.index = 0

        if self.counter > 5:
            self.counter = 0
            self.index += 1
            if self.index >= len(self.images_right):
                self.index = 0
            self.image = self.images_right[self.index] if self.direction == 1 else self.images_left[self.index]

        self.gravity += 1
        if self.gravity > 10:
            self.gravity = 10
        y += self.gravity

        for tile in self.game.world.tile_list:
            if tile[1].colliderect(self.rect.x + x, self.rect.y, self.width, self.height):
                x = 0
            if tile[1].colliderect(self.rect.x, self.rect.y + y, self.width, self.height):
                if self.gravity < 0:
                    y = tile[1].bottom - self.rect.top
                    self.gravity = 0
                else:
                    y = tile[1].top - self.rect.bottom
                    self.gravity = 0
                    self.jumped = False

        self.rect.x += x
        self.rect.y += y

        if self.rect.bottom > self.game.height:
            self.rect.bottom = self.game.height
            self.jumped = False

        if pygame.sprite.spritecollide(self, self.game.lava_group, False):
            self.take_damage()
            sound_lava.play()

        if pygame.sprite.spritecollide(self, self.game.diamond_group, True):
            self.diamonds += 1
            sound_diamond.play()

        if pygame.sprite.spritecollide(self, self.game.key_group, True):
            self.has_key = True
            sound_key.play()

        if pygame.sprite.spritecollide(self, self.game.door_group, False):
            if self.has_key and self.diamonds >= 1:
                self.game.next_level()
            sound_door.play()

        if self.invulnerable:
            self.inv_timer -= 1
            if self.inv_timer <= 0:
                self.invulnerable = False

        self.game.screen.blit(self.image, self.rect)

class Lava(pygame.sprite.Sprite):
    def __init__(self, game, x, y):
        super().__init__()
        self.game = game
        img = pygame.image.load('images/lava.png')
        self.image = pygame.transform.scale(
            img,
            (self.game.tile_size, self.game.tile_size // 2)
        )
        self.rect = self.image.get_rect(topleft=(x, y))

class Diamond(pygame.sprite.Sprite):
    def __init__(self, game, x, y):
        super().__init__()
        self.game = game
        img = pygame.image.load("images/diamond3.png")
        self.image = pygame.transform.scale(
            img, (self.game.tile_size, self.game.tile_size)
        )
        self.rect = self.image.get_rect(topleft=(x, y))

class Key(pygame.sprite.Sprite):
    def __init__(self, game, x, y):
        super().__init__()
        self.game = game
        img = pygame.image.load("images/key1.png")
        self.image = pygame.transform.scale(
            img, (self.game.tile_size, self.game.tile_size)
        )
        self.rect = self.image.get_rect(topleft=(x, y))

class Door(pygame.sprite.Sprite):
    def __init__(self, game, x, y):
        super().__init__()
        self.game = game
        img = pygame.image.load('images/door3.png')
        self.image = pygame.transform.scale(
            img,
            (self.game.tile_size, int(self.game.tile_size * 1.5))
        )
        self.rect = self.image.get_rect(topleft=(x, y))

class Ghost(pygame.sprite.Sprite):
    def __init__(self, game, x, y):
        super().__init__()
        self.game = game
        img = pygame.image.load("images/ghost.png").convert_alpha()
        self.image = pygame.transform.scale(
            img,
            (self.game.tile_size, self.game.tile_size)
        )
        self.rect = self.image.get_rect(center=(x, y))
        self.speed = 2
        self.alpha = 255
        self.finished = False

    def update(self):
        if self.alpha > 0:
            self.rect.y -= self.speed
            self.alpha -= 4
            self.image.set_alpha(self.alpha)
        else:
            self.finished = True

class World:
    def __init__(self, game, data):
        self.game = game
        self.tile_list = []

        dirt_img = pygame.image.load('images/tile10.png')
        grass_img = pygame.image.load('images/tile7.png')

        textures = {
            1: dirt_img,
            2: grass_img,
        }

        row_count = 0
        for row in data:
            col_count = 0
            for tile in row:
                x = col_count * self.game.tile_size
                y = row_count * self.game.tile_size

                if tile in textures:
                    img = pygame.transform.scale(
                        textures[tile],
                        (self.game.tile_size, self.game.tile_size)
                    )
                    rect = img.get_rect(topleft=(x, y))
                    self.tile_list.append((img, rect))

                elif tile == 3:
                    lava = Lava(
                        self.game,
                        x,
                        y + self.game.tile_size // 2
                    )
                    self.game.lava_group.add(lava)

                elif tile == 4:
                    diamond = Diamond(self.game, x, y)
                    self.game.diamond_group.add(diamond)

                elif tile == 5:
                    door = Door(
                        self.game,
                        x,
                        y - self.game.tile_size // 2
                    )
                    self.game.door_group.add(door)

                elif tile == 7:
                    key = Key(self.game, x, y)
                    self.game.key_group.add(key)

                col_count += 1
            row_count += 1

    def draw(self):
        for img, rect in self.tile_list:
            self.game.screen.blit(img, rect)