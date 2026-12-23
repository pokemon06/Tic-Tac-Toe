import math, os, random
import pygame
from pygame.locals import *

pygame.init()
try:
    pygame.mixer.init()
    mixer_ok = True
except pygame.error:
    mixer_ok = False

grid_size = 600
cell = grid_size // 3  # 200
screen_width = grid_size
screen_height = grid_size + 42  # 642
grid_bottom = grid_size
screen = pygame.display.set_mode((screen_width, screen_height))
clock = pygame.time.Clock()

# define variables
line_width = 4
markers = []
clicked = False
pos = []
player = 1
winner = 0
game_over = False
vs_computer = True
ai_timer = 0
ai_move_at = 0
title_screen = True
sub_font = pygame.font.SysFont(None, 32)
x_wins = 0
o_wins = 0
cpu_wins = 0
p2_wins = 0
draws = 0

# define colours
red = (255, 0, 0)
green = (0, 255, 0)
bg_col = (224, 248, 236)
tile_col = (255, 236, 179)
grid_col = (44, 58, 76)
panel_col = (24, 26, 44)
gold = (255, 212, 58)
white = (255, 255, 255)
confetti_cols = [(255, 70, 85), (50, 215, 130), (70, 145, 255), (255, 210, 50), (210, 95, 255)]

# define retro font
def retro_font(size):
    for name in ('Press Start 2P', 'Courier New', 'Consolas', 'Lucida Console'):
        path = pygame.font.match_font(name)
        if path:
            return pygame.font.Font(path, size)
    return pygame.font.SysFont(None, size)

font = retro_font(26)
btn_font = retro_font(20)
tag_font = retro_font(22)
title_font = pygame.font.SysFont("agencyfb", 62, bold= True)

# sound effects (wav files in the same folder as this file)
folder = os.path.dirname(os.path.abspath(__file__))

def load_sound(name):
    if not mixer_ok:
        return None
    return pygame.mixer.Sound(os.path.join(folder, name))

click_snd = load_sound("click.wav")
yayyy_snd = load_sound("win.wav")
draw_snd = load_sound("draw.wav")
confetti = []

def play(snd):
    if mixer_ok and snd:
        snd.play()

def start_confetti():
    confetti[:] = [{
        'x': random.uniform(12, screen_width - 12),
        'y': random.uniform(-40, 180),
        'vx': random.uniform(-0.9, 0.9),
        'vy': random.uniform(1.2, 2.5),
        's': random.randint(9, 14),
        'c': random.choice(confetti_cols),
    } for _ in range(55)]

def draw_confetti():
    for p in confetti:
        p['x'] += p['vx']; p['y'] += p['vy']
        if p['y'] > screen_height + 10:
            p['y'] = random.uniform(-30, -5); p['x'] = random.uniform(12, screen_width - 12)
        pygame.draw.rect(screen, p['c'], (int(p['x']), int(p['y']), p['s'], int(p['s'] * 0.75)))

# rectangles
again_rect = Rect(screen_width // 2 - 100, screen_height // 2 + 16, 200, 50)
mode_rect = Rect(screen_width - 110, 8, 102, 24)

def reset_game():
    global markers, pos, player, winner, game_over, ai_timer, ai_move_at
    markers = [[0] * 3 for _ in range(3)]
    pos = []; player = 1; winner = 0; game_over = False; ai_timer = 0; ai_move_at = 0
    confetti.clear()

reset_game()


def draw_grid():
    screen.fill(bg_col)
    for gx in range(3):
        for gy in range(3):
            if (gx + gy) % 2:
                pygame.draw.rect(
                    screen,
                    tile_col,
                    (gx * cell + 4, gy * cell + 4, cell - 8, cell - 8),
                    border_radius=12,
                )

    for x in range(1, 3):
        pygame.draw.line(screen, grid_col, (10, x * cell), (screen_width - 10, x * cell), line_width)
        pygame.draw.line(screen, grid_col, (x * cell, 10), (x * cell, grid_bottom - 10), line_width)


def draw_markers():
    pad = int(cell * 0.18)  # 36px padding inside each 200px cell
    x_pos = 0
    for x in markers:
        y_pos = 0
        for y in x:
            x0 = x_pos * cell
            y0 = y_pos * cell
            if y == 1:
                pygame.draw.line(
                    screen,
                    (30, 95, 225),
                    (x0 + pad, y0 + pad),
                    (x0 + cell - pad, y0 + cell - pad),
                    line_width + 3,
                )
                pygame.draw.line(
                    screen,
                    (30, 95, 225),
                    (x0 + pad, y0 + cell - pad),
                    (x0 + cell - pad, y0 + pad),
                    line_width + 3,
                )
            if y == -1:
                c = (x0 + cell // 2, y0 + cell // 2)
                pygame.draw.circle(screen, (225, 58, 72), c, int(cell * 0.35), line_width + 3)
                pygame.draw.circle(screen, (225, 58, 72), c, int(cell * 0.24), 3)
            y_pos += 1
        x_pos += 1

def check_winner():
    global winner, game_over, x_wins, cpu_wins, p2_wins, draws
    y_pos = 0
    for x in markers:
        if sum(x) == 3:
            winner = 1; game_over = True; x_wins += 1; start_confetti(); play(yayyy_snd)
            return
        if sum(x) == -3:
            winner = 2; game_over = True
            if vs_computer:
                cpu_wins += 1
            else:
                p2_wins += 1
            start_confetti(); play(yayyy_snd)
            return
        if markers[0][y_pos] + markers[1][y_pos] + markers[2][y_pos] == 3:
            winner = 1; game_over = True; x_wins += 1; start_confetti(); play(yayyy_snd)
            return
        if markers[0][y_pos] + markers[1][y_pos] + markers[2][y_pos] == -3:
            winner = 2; game_over = True
            if vs_computer:
                cpu_wins += 1
            else:
                p2_wins += 1
            start_confetti(); play(yayyy_snd)
            return
        y_pos += 1
    if markers[0][0] + markers[1][1] + markers[2][2] == 3 or markers[2][0] + markers[1][1] + markers[0][2] == 3:
        winner = 1; game_over = True; x_wins += 1; start_confetti(); play(yayyy_snd)
        return
    if markers[0][0] + markers[1][1] + markers[2][2] == -3 or markers[2][0] + markers[1][1] + markers[0][2] == -3:
        winner = 2; game_over = True
        if vs_computer:
            cpu_wins += 1
        else:
            p2_wins += 1
        start_confetti(); play(yayyy_snd)
        return
    if all(cell != 0 for row in markers for cell in row):
        winner = -1; game_over = True; draws += 1; play(draw_snd)


def ai_move():
    empty = [(i, j) for i in range(3) for j in range(3) if markers[i][j] == 0]
    for mark in (-1, 1):  # win first, then block
        for i, j in empty:
            markers[i][j] = mark
            won = any(sum(markers[k]) == mark * 3 or markers[0][k] + markers[1][k] + markers[2][k] == mark * 3 for k in range(3)) \
                  or markers[0][0] + markers[1][1] + markers[2][2] == mark * 3 \
                  or markers[2][0] + markers[1][1] + markers[0][2] == mark * 3
            markers[i][j] = 0
            if won:
                return (i, j)
    if (1, 1) in empty:
        return (1, 1)
    corners = [c for c in [(0, 0), (0, 2), (2, 0), (2, 2)] if c in empty]
    return random.choice(corners or empty) if empty else None


def draw_title():
    # Dim the background grid slightly so the title pops
    overlay = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
    overlay.fill((20, 26, 40, 110))
    screen.blit(overlay, (0, 0))

    # Main title card (scaled up for 600px board)
    card = Rect(screen_width // 2 - 220, screen_height // 2 - 110, 440, 220)
    pygame.draw.rect(screen, panel_col, card, border_radius=12)
    pygame.draw.rect(screen, gold, card, width=3, border_radius=12)

    # Pop-out shadow + bright title text
    t_shadow = title_font.render("TIC TAC TOE", True, white)
    t_main = title_font.render("TIC TAC TOE", True, gold)
    screen.blit(t_shadow, t_shadow.get_rect(center=(card.centerx + 4, card.centery - 29)))
    screen.blit(t_main, t_main.get_rect(center=(card.centerx, card.centery - 33)))

    # Subtle animated bobbing "CLICK TO START"
    bob = int(math.sin(pygame.time.get_ticks() * 0.006) * 3)
    start_txt = sub_font.render("CLICK TO START", True, white)
    screen.blit(start_txt, start_txt.get_rect(center=(card.centerx, card.centery + 32 + bob)))


def draw_winner(winner):
    banner = Rect(screen_width // 2 - 120, screen_height // 2 - 55, 240, 50)
    pygame.draw.rect(screen, panel_col, banner, border_radius=6)
    pygame.draw.rect(screen, gold, banner, width=2, border_radius=6)
    if winner == -1:
        msg = "DRAW GAME!"
    elif winner == 1:
        msg = "YOU WIN!" if vs_computer else "P1 (X) WINS!"
    else:
        msg = "CPU WINS!" if vs_computer else "P2 (O) WINS!"
    col = gold if winner == -1 else (green if winner == 1 else red)
    txt = font.render(msg, True, col)
    screen.blit(txt, txt.get_rect(center=banner.center))

    pygame.draw.rect(screen, panel_col, again_rect, border_radius=6)
    pygame.draw.rect(screen, green, again_rect, width=2, border_radius=6)
    atxt = btn_font.render("PLAY AGAIN", True, white)
    screen.blit(atxt, atxt.get_rect(center=again_rect.center))
    if winner in (1, 2):
        draw_confetti()

def draw_scoreboard():
    panel_w = screen_width - 24
    panel_h = 38  # taller card (was 30)
    panel_x = (screen_width - panel_w) // 2
    panel_y = grid_bottom + 4

    score_rect = Rect(panel_x, panel_y, panel_w, panel_h)
    pygame.draw.rect(screen, panel_col, score_rect, border_radius=8)
    pygame.draw.rect(screen, gold, score_rect, width=2, border_radius=8)

    p1_tag = "YOU (X)" if vs_computer else "P1 (X)"
    p2_tag = "CPU (O)" if vs_computer else "P2 (O)"
    o_score = cpu_wins if vs_computer else p2_wins

    if not title_screen and not game_over:
        turn_tag = p1_tag if player == 1 else p2_tag
        label = f"{turn_tag} TURN | {x_wins}-{draws}-{o_score}"
    else:
        label = f"{p1_tag}: {x_wins}  Draws: {draws}  {p2_tag}: {o_score}"

    txt = tag_font.render(label, True, white)
    screen.blit(txt, txt.get_rect(center=score_rect.center))

run = True
while run:
    draw_grid()
    draw_markers()
    if not game_over:
        pygame.draw.rect(screen, panel_col, mode_rect, border_radius=4)
        pygame.draw.rect(screen, gold, mode_rect, width=2, border_radius=4)
        mtxt = tag_font.render("1P AI" if vs_computer else "2P MODE", True, gold)
        screen.blit(mtxt, mtxt.get_rect(center=mode_rect.center))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and not clicked:
            clicked = True
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1 and clicked:
            clicked = False
            pos = pygame.mouse.get_pos()
            if title_screen:
                play(click_snd)
                title_screen = False
            elif not game_over:
                if mode_rect.collidepoint(pos):
                    play(click_snd)
                    vs_computer = not vs_computer
                    reset_game()
                elif not (vs_computer and player == -1):
                    cell_x = pos[0] // cell
                    cell_y = pos[1] // cell
                    if cell_x < 3 and cell_y < 3 and markers[cell_x][cell_y] == 0:
                        play(click_snd)
                        markers[cell_x][cell_y] = player
                        player *= -1
                        check_winner()
                        if vs_computer and player == -1 and not game_over:
                            ai_move_at = pygame.time.get_ticks() + 700
            elif again_rect.collidepoint(pos):
                play(click_snd)
                reset_game()


    if not title_screen and not game_over and vs_computer and player == -1:
        if ai_move_at and pygame.time.get_ticks() >= ai_move_at:
            ai_move_at = 0
            mv = ai_move()
            if mv:
                play(click_snd); markers[mv[0]][mv[1]] = -1; player *= -1; check_winner()

    if title_screen:
        draw_title()
    elif game_over:
        draw_winner(winner)

    draw_scoreboard()
    pygame.display.update()
    clock.tick(60)  # max 60 frames per second

pygame.quit()