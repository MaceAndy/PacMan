
import pygame
import random


pygame.init()


TILE = 36
W, H = 28, 21
SCREEN_W, SCREEN_H = W * TILE, H * TILE
FPS = 120


BLACK = (0,0,0)
WHITE = (255,255,255)
YELLOW = (255, 220, 0)
BLUE = (0, 0, 200)
RED = (200, 0, 0)
PILL = (255, 200, 200)

screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
pygame.display.set_caption("Mini Pac-Man (Python + pygame)")
clock = pygame.time.Clock()


def make_map():
    m = [[0]*W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            if x==0 or y==0 or x==W-1 or y==H-1:
                m[y][x] = 1

    for y in range(2, H - 2):
        for x in range(2, W - 2):
            if (x + y) % 6 == 0:
                m[y][x] = 1

    for y in range(1,H-1):
        for x in range(1,W-1):
            if m[y][x] == 0 and random.random() < 0.07:
                m[y][x] = 2
    return m

game_map = make_map()


def tile_center(x, y):
    return x*TILE + TILE//2, y*TILE + TILE//2

def is_free(mx, my):
    return 0 <= mx < W and 0 <= my < H and game_map[my][mx] != 1

# gracz
class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.px = x * TILE
        self.py = y * TILE
        self.speed = 2.4  # px per frame
        self.dir = (0,0)
        self.next_dir = (0,0)
        self.score = 0

    def update(self):

        if self.next_dir != self.dir:
            nx = self.x + self.next_dir[0]
            ny = self.y + self.next_dir[1]
            if is_free(nx, ny):
                self.dir = self.next_dir


        self.px += self.dir[0] * self.speed
        self.py += self.dir[1] * self.speed


        if abs((self.px - self.x*TILE)) >= TILE/2 or abs((self.py - self.y*TILE)) >= TILE/2:

            new_x = int((self.px + TILE/2)//TILE)
            new_y = int((self.py + TILE/2)//TILE)

            if not is_free(new_x, new_y):

                self.px = self.x * TILE
                self.py = self.y * TILE
                self.dir = (0,0)
            else:
                self.x = new_x
                self.y = new_y

                if game_map[self.y][self.x] == 0:
                    game_map[self.y][self.x] = 2
                    self.score += 10

    def draw(self, surf):
        cx, cy = self.px + TILE//2, self.py + TILE//2
        pygame.draw.circle(surf, YELLOW, (int(cx), int(cy)), TILE//2 - 2)

        eye_x = cx + (self.dir[0]*TILE//6) - TILE//8
        eye_y = cy - TILE//8
        pygame.draw.circle(surf, BLACK, (int(eye_x), int(eye_y)), 3)


class Ghost:
    COLORS = [RED, (255,100,200), (0,200,200), (255,150,0)]
    def __init__(self, x, y, color_idx=0):
        self.x = x
        self.y = y
        self.px = x*TILE
        self.py = y*TILE
        self.speed = 1.8
        self.dir = random.choice([(1,0),(-1,0),(0,1),(0,-1)])
        self.color = Ghost.COLORS[color_idx % len(Ghost.COLORS)]

    def update(self):

        nx = self.x + self.dir[0]
        ny = self.y + self.dir[1]
        if not is_free(nx, ny):
            self.choose_new_dir()
        self.px += self.dir[0] * self.speed
        self.py += self.dir[1] * self.speed

        new_x = int((self.px + TILE/2)//TILE)
        new_y = int((self.py + TILE/2)//TILE)
        if (new_x, new_y) != (self.x, self.y):
            self.x, self.y = new_x, new_y

            options = []
            for d in [(1,0),(-1,0),(0,1),(0,-1)]:
                if d[0] == -self.dir[0] and d[1] == -self.dir[1]:
                    continue
                if is_free(self.x + d[0], self.y + d[1]):
                    options.append(d)
            if options:

                if options and (len(options)>1 and random.random() < 0.3):
                    self.dir = random.choice(options)

    def choose_new_dir(self):
        possible = [d for d in [(1,0),(-1,0),(0,1),(0,-1)] if is_free(self.x+d[0], self.y+d[1])]
        if possible:
            self.dir = random.choice(possible)
        else:
            self.dir = (0,0)

    def draw(self, surf):
        cx, cy = self.px + TILE//2, self.py + TILE//2
        r = TILE//2 - 2
        pygame.draw.rect(surf, self.color, (int(self.px+2), int(self.py+2), TILE-4, TILE-4), border_radius=6)

        pygame.draw.circle(surf, WHITE, (int(cx - 6), int(cy - 6)), 4)
        pygame.draw.circle(surf, WHITE, (int(cx + 6), int(cy - 6)), 4)
        pygame.draw.circle(surf, BLACK, (int(cx - 6), int(cy - 6)), 2)
        pygame.draw.circle(surf, BLACK, (int(cx + 6), int(cy - 6)), 2)


player = Player(1,1)
ghosts = [Ghost(W-2, H-2, i) for i in range(6)]

font = pygame.font.SysFont(None, 24)

def draw_map(surf):
    for y in range(H):
        for x in range(W):
            rect = pygame.Rect(x*TILE, y*TILE, TILE, TILE)
            if game_map[y][x] == 1:
                pygame.draw.rect(surf, BLUE, rect)
            else:

                pygame.draw.rect(surf, BLACK, rect)

                if game_map[y][x] == 0:
                    cx, cy = tile_center(x, y)
                    pygame.draw.circle(surf, PILL, (cx, cy), 3)

def check_collisions():

    for g in ghosts:

        dx = (player.px - g.px)
        dy = (player.py - g.py)
        if abs(dx) < TILE*0.6 and abs(dy) < TILE*0.6:
            return True
    return False

def game_over():

    global game_map, player, ghosts
    game_map = make_map()
    player = Player(1,1)
    ghosts = [Ghost(W-2, H-2, i) for i in range(6)]


running = True
while running:
    dt = clock.tick(FPS)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                player.next_dir = (0,-1)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                player.next_dir = (0,1)
            elif event.key in (pygame.K_LEFT, pygame.K_a):
                player.next_dir = (-1,0)
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                player.next_dir = (1,0)
            elif event.key == pygame.K_ESCAPE:
                running = False

    player.update()
    for g in ghosts:
        g.update()

    if check_collisions():
        game_over()


    remaining = any(game_map[y][x] == 0 for y in range(H) for x in range(W))
    if not remaining:
        game_over()


    screen.fill(BLACK)
    draw_map(screen)
    player.draw(screen)
    for g in ghosts:
        g.draw(screen)


    score_surf = font.render(f"Score: {player.score}", True, WHITE)
    screen.blit(score_surf, (8,8))

    pygame.display.flip()

pygame.quit()


def make_map():
    return random.choice(layouts)

game_map = random.choice(layouts)
W = len(game_map[0])
H = len(game_map)

WINDOW_WIDTH  = W * TILE
WINDOW_HEIGHT = H * TILE

screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
clock = pygame.time.Clock()


def is_free(x, y):
    return 0 <= x < W and 0 <= y < H and game_map[y][x] == 0




class Player:
    def __init__(self):
        self.x, self.y = 1, 1
        self.dx, self.dy = 0, 0

    def update(self):
        nx = self.x + self.dx
        ny = self.y + self.dy
        if is_free(nx, ny):
            self.x, self.y = nx, ny

    def draw(self):
        pygame.draw.circle(screen, (255, 255, 0),
                           (self.x * TILE + 16, self.y * TILE + 16), 12)


class Ghost:
    def __init__(self, x, y):
        self.x, self.y = x, y

    def update(self):
        dirs = [(1,0),(-1,0),(0,1),(0,-1)]
        random.shuffle(dirs)
        for dx, dy in dirs:
            nx, ny = self.x + dx, self.y + dy
            if is_free(nx, ny):
                self.x, self.y = nx, ny
                break

    def draw(self):
        pygame.draw.rect(screen, (255, 0, 0),
                         (self.x * TILE, self.y * TILE, TILE, TILE))



ghosts = [
    Ghost(W-2, H-2),
    Ghost(1, H-2),
    Ghost(W-2, 1),
    Ghost(W//2, H//2),
]

player = Player()


running = True

while running:
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            running = False
        if e.type == pygame.KEYDOWN:
            if e.key == pygame.K_UP: player.dx, player.dy = 0, -1
            if e.key == pygame.K_DOWN: player.dx, player.dy = 0, 1
            if e.key == pygame.K_LEFT: player.dx, player.dy = -1, 0
            if e.key == pygame.K_RIGHT: player.dx, player.dy = 1, 0

    player.update()
    for g in ghosts:
        g.update()

    for g in ghosts:
        if g.x == player.x and g.y == player.y:
            print("GAME OVER!")
            running = False

    screen.fill((0,0,0))


    for y in range(H):
        for x in range(W):
            if game_map[y][x] == 1:
                pygame.draw.rect(screen, (0,0,255),
                                 (x*TILE, y*TILE, TILE, TILE))
            else:
                pygame.draw.circle(screen, (200,200,0),
                                   (x*TILE+16, y*TILE+16), 4)

    player.draw()
    for g in ghosts:
        g.draw()

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
