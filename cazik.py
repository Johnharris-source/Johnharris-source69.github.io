import pygame
import random
import sys
import json
import os
import numpy as np

pygame.init()
pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)

# ─── ЗВУКИ ────────────────────────────────────────────────────────────────────

def make_sound(base_freq, duration, tone_decay, noise_ratio, pitch_sweep=0):
    freq = 44100
    samples = int(freq * duration)
    t = np.linspace(0, duration, samples)
    f = base_freq + pitch_sweep * (1 - t / duration)
    tone = np.sin(2 * np.pi * f * t)
    tone_env = np.exp(-t * tone_decay)
    noise = np.random.uniform(-1, 1, samples)
    noise_env = np.exp(-t * 80)
    wave = (tone * tone_env * (1 - noise_ratio) + noise * noise_env * noise_ratio)
    wave = (wave * 20000).astype(np.int16)
    stereo = np.column_stack((wave, wave))
    return pygame.sndarray.make_sound(stereo)

drum_sound   = make_sound(80,  0.15, 30, 0.3)
delete_sound = make_sound(120, 0.10, 50, 0.5)
fakwin_sound = make_sound(600, 0.25, 8,  0.05, 200)
lose_sound   = make_sound(180, 0.30, 15, 0.6, -80)
win_sound    = make_sound(440, 0.50, 5,  0.02, 300)

# ─── ЭКРАН — настоящий fullscreen ─────────────────────────────────────────────

info = pygame.display.Info()
W, H = info.current_w, info.current_h
screen = pygame.display.set_mode((W, H), pygame.FULLSCREEN)
pygame.display.set_caption("Казино // C:\\Windows\\System32")
clock = pygame.time.Clock()

# ─── ШРИФТЫ — масштабируем под экран ─────────────────────────────────────────

def mkfont(size, bold=False):
    scale = H / 900
    size = max(10, int(size * scale))
    for name in ["couriernew", "courier new", "monospace", "courier"]:
        try:
            return pygame.font.SysFont(name, size, bold=bold)
        except:
            pass
    return pygame.font.Font(None, size)

font_title  = mkfont(36, bold=True)
font_big    = mkfont(30, bold=True)
font_med    = mkfont(22)
font_small  = mkfont(17)
font_tiny   = mkfont(14)
font_micro  = mkfont(12)

# ─── ЦВЕТА ────────────────────────────────────────────────────────────────────

BLACK  = (0,   0,   0)
GREEN  = (0,   200, 0)
RED    = (220, 0,   0)
YELLOW = (255, 210, 0)
WHITE  = (210, 210, 210)
GRAY   = (70,  70,  70)
DKGRAY = (18,  18,  18)
CYAN   = (0,   190, 200)
ORANGE = (255, 120, 0)
PURPLE = (180, 0,   220)
DKRED  = (60,  0,   0)
DKGRN  = (0,   30,  0)

# ─── LAYOUT — зоны экрана ─────────────────────────────────────────────────────
# Делим на 3 колонки и несколько строк
PAD = int(W * 0.02)

# Колонки
COL1_X = PAD
COL1_W = int(W * 0.38)
COL2_X = COL1_X + COL1_W + PAD
COL2_W = int(W * 0.32)
COL3_X = COL2_X + COL2_W + PAD
COL3_W = W - COL3_X - PAD

# Строки — жёстко делим H на зоны, остаток не накапливается
TITLE_H   = int(H * 0.07)
MAIN_H    = int(H * 0.26)
MID_H     = int(H * 0.22)
LOG_H     = int(H * 0.15)
BAR_H     = int(H * 0.09)  # фиксированная высота — хватит на комбо + бар
# Y-координаты считаем от реального остатка
_used     = TITLE_H + MAIN_H + MID_H + LOG_H + BAR_H + PAD * 6
_extra    = H - _used
TITLE_Y   = PAD
MAIN_Y    = TITLE_Y + TITLE_H + PAD
MID_Y     = MAIN_Y  + MAIN_H  + PAD
LOG_Y     = MID_Y   + MID_H   + PAD
BAR_Y     = LOG_Y   + LOG_H   + PAD

# ─── ДАННЫЕ ───────────────────────────────────────────────────────────────────

VIRTUAL_FS_FILES = [
    "ntoskrnl.exe", "hal.dll", "kernel32.dll",
    "user32.dll", "advapi32.dll", "cmd.exe",
    "svchost.exe", "lsass.exe", "winlogon.exe",
    "drivers\\", "config\\", "wbem\\"
]

FAKE_WIN_NUMS = set()
for d in range(1, 10):
    FAKE_WIN_NUMS.add(int(str(d) * 2))
    FAKE_WIN_NUMS.add(int(str(d) * 3))
    FAKE_WIN_NUMS.add(int(str(d) * 4))

NEMOSH_BY_COMBO = [
    [
        "статистика против тебя, нищеброд",
        "0.01% и ты всё равно мимо",
        "может просто не твоё?",
        "gg wp, иди поплачь",
        "такой шанс и мимо, клоун",
    ],
    [
        "ты серьёзно ещё раз? позор",
        "математика тебя ненавидит",
        "это уже смешно, стоп",
        "крутишь как дед на пенсии",
        "эволюция отдыхает глядя на тебя",
    ],
    [
        "БОЖЕ. ТЫ ЕЩЁ ЗДЕСЬ??",
        "клинический случай, честно",
        "может поешь, сходи подыши воздухом",
        "ты уже достиг дна и копаешь",
        "я за тебя стыжусь, и я программа",
    ],
    [
        "ЭТО УЖЕ МЕДИЦИНСКИЙ ФАКТ — ТЫ НЕМОЩЬ",
        "РЕКОРД ПОЗОРА УСТАНОВЛЕН",
        "СИСТЕМА УСТАЛА ОТ ТЕБЯ",
        "DARWIN AWARD INCOMING",
        "ахахаха ЕБАТЬ ТЫ НЕМОЩЬ ЛЕГЕНДАРНАЯ",
    ],
]

WARHAMMER_ASCII = [
    r"     ___  _  _  ___  ___  ___ ",
    r"    / __|| || |/ _ \/ __||__ /",
    r"   | (__ | __ | (_) \__ \ |_ \ ",
    r"    \___||_||_|\___/|___/|___/",
    r"",
    r"   ~~~~~ CHAOS SPACE MARINE ~~~~~",
    r"",
    r"         /\     /\     /\ ",
    r"        /XX\   /XX\   /XX\ ",
    r"       / XX \ / XX \ / XX \ ",
    r"      |  (*)  |  (*)  |  (*)  |",
    r"       \     /|\     /|\     /",
    r"    ____\___/ | \___/ | \___/____",
    r"   /  SYSTEM32 HAS BEEN PURGED  \ ",
    r"  |   FOR THE ETERNAL DARKNESS   |",
    r"   \________________________________/",
    r"    ||||  FOR THE DARK GODS  ||||",
]

STATS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "casino_stats.json")

def load_stats():
    if os.path.exists(STATS_FILE):
        try:
            with open(STATS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            pass
    return {"spins": 0, "losses": 0, "fake_wins": 0, "deaths": 0, "max_combo": 0}

def save_stats(s):
    try:
        with open(STATS_FILE, "w", encoding="utf-8") as f:
            json.dump(s, f, ensure_ascii=False, indent=2)
    except:
        pass

stats = load_stats()

# ─── СОСТОЯНИЯ ────────────────────────────────────────────────────────────────

STATE_IDLE     = "idle"
STATE_ROLLING  = "rolling"
STATE_WIN      = "win"
STATE_FAKE_WIN = "fake_win"
STATE_NEMOSH   = "nemosh"
STATE_DELETING = "deleting"

state         = STATE_IDLE
roll_value    = 0
roll_timer    = 0
roll_display  = 0
delete_index  = 0
delete_timer  = 0
shake_timer   = 0
glitch_timer  = 0
log_lines     = []
deleted_files = set()
nemosh_msg    = ""
drum_timer    = 0
combo         = 0
degradation   = 0

def combo_level():
    if combo < 3:  return 0
    if combo < 7:  return 1
    if combo < 15: return 2
    return 3

def log(msg, color=GREEN):
    log_lines.append((msg, color))
    if len(log_lines) > 14:
        log_lines.pop(0)

# ─── ОТРИСОВКА ────────────────────────────────────────────────────────────────

def draw_text(surf, text, font, color, x, y):
    s = font.render(text, True, color)
    surf.blit(s, (x, y))

def draw_panel(surf, x, y, w, h, border_col=GREEN, fill=DKGRAY, alpha=200):
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    s.fill((*fill, alpha))
    surf.blit(s, (x, y))
    pygame.draw.rect(surf, border_col, (x, y, w, h), 1)

def draw_title(surf, ox, oy):
    col = RED if state in (STATE_WIN, STATE_DELETING) else GREEN
    draw_panel(surf, PAD + ox, TITLE_Y + oy, W - PAD*2, TITLE_H, col, (0, 15, 0))
    draw_text(surf, "[ КАЗИНО // C:\\Windows\\System32 ]",
              font_title, col, PAD*2 + ox, TITLE_Y + int(TITLE_H*0.2) + oy)
    draw_text(surf, "[SPACE] крутить   [Q] выход   [R] рестарт",
              font_micro, GRAY, COL3_X + ox, TITLE_Y + int(TITLE_H*0.35) + oy)

def draw_main_panel(surf, ox, oy):
    """Левая верхняя зона — статус и результат"""
    draw_panel(surf, COL1_X+ox, MAIN_Y+oy, COL1_W, MAIN_H,
               RED if state in (STATE_WIN, STATE_DELETING) else GREEN)

    y = MAIN_Y + PAD + oy
    x = COL1_X + PAD + ox

    draw_text(surf, "СТАТУС:", font_small, CYAN, x, y)
    y += int(font_small.get_height() * 1.3)

    if state == STATE_IDLE:
        draw_text(surf, "Ожидание ставки...", font_big, WHITE, x, y)
        y += int(font_big.get_height() * 1.4)
        draw_text(surf, "Шанс смерти: 1 / 10 000", font_small, GRAY, x, y)

    elif state == STATE_ROLLING:
        draw_text(surf, ">>> " + str(roll_display) + " <<<", font_big, YELLOW, x, y)
        y += int(font_big.get_height() * 1.4)
        draw_text(surf, "крутим...", font_small, GRAY, x, y)

    elif state == STATE_FAKE_WIN:
        draw_text(surf, "ВЫПАЛО: " + str(roll_value), font_big, YELLOW, x, y)
        y += int(font_big.get_height() * 1.3)
        draw_text(surf, "молодец, выиграл!", font_med, YELLOW, x, y)
        y += int(font_med.get_height() * 1.5)
        draw_text(surf, "[SPACE] снова  [R] перезапуск", font_small, GRAY, x, y)

    elif state == STATE_NEMOSH:
        draw_text(surf, "ВЫПАЛО: " + str(roll_value), font_big, RED, x, y)
        y += int(font_big.get_height() * 1.3)
        draw_text(surf, nemosh_msg, font_med, RED, x, y)
        y += int(font_med.get_height() * 1.5)
        draw_text(surf, "[SPACE] снова  [R] перезапуск", font_small, GRAY, x, y)

    elif state in (STATE_WIN, STATE_DELETING):
        draw_text(surf, "ВЫПАЛО: 67", font_big, RED, x, y)
        y += int(font_big.get_height() * 1.3)
        if state == STATE_WIN:
            pct = int(100 * delete_index / len(VIRTUAL_FS_FILES))
            draw_text(surf, f"УДАЛЕНИЕ СИСТЕМЫ... {pct}%", font_med, RED, x, y)
            y += int(font_med.get_height() * 1.5)
            bw = COL1_W - PAD * 2
            pygame.draw.rect(surf, DKRED, (x, y, bw, 20))
            pygame.draw.rect(surf, RED, (x, y, int(bw * delete_index / len(VIRTUAL_FS_FILES)), 20))
            pygame.draw.rect(surf, RED, (x, y, bw, 20), 1)
        else:
            draw_text(surf, "СИСТЕМА УНИЧТОЖЕНА", font_med, RED, x, y)
            y += int(font_med.get_height() * 1.5)
            draw_text(surf, "[R] — ВОССТАНОВИТЬ", font_small, WHITE, x, y)

def draw_fs_panel(surf, ox, oy):
    """Средняя колонка — файловая структура"""
    draw_panel(surf, COL2_X+ox, MAIN_Y+oy, COL2_W, MAIN_H + MID_H + PAD, CYAN, (0, 10, 15))
    x = COL2_X + PAD + ox
    y = MAIN_Y + PAD + oy
    draw_text(surf, "[ C:\\Windows\\System32 ]", font_small, CYAN, x, y)
    y += int(font_small.get_height() * 1.4)
    pygame.draw.line(surf, CYAN, (x, y), (COL2_X + COL2_W - PAD + ox, y))
    y += 6

    tree = [
        ("C:\\", CYAN, 0),
        ("|- Windows\\", WHITE, 1),
        ("|   |- System32\\", WHITE, 2),
    ]
    for label, col, indent in tree:
        draw_text(surf, "  " * indent + label, font_tiny, col, x, y)
        y += int(font_tiny.get_height() * 1.3)

    for f in VIRTUAL_FS_FILES:
        col = RED if f in deleted_files else GRAY
        prefix = "  " * 3 + "|-- "
        draw_text(surf, prefix + f, font_tiny, col, x, y)
        y += int(font_tiny.get_height() * 1.25)

    draw_text(surf, "|- Users\\", font_tiny, GRAY, x, y);       y += int(font_tiny.get_height() * 1.25)
    draw_text(surf, "|- Program Files\\", font_tiny, GRAY, x, y)

def draw_warhammer_panel(surf, ox, oy):
    """Правая колонка — ASCII арт"""
    draw_panel(surf, COL3_X+ox, MAIN_Y+oy, COL3_W, MAIN_H + MID_H + PAD, PURPLE, (10, 0, 15))
    x = COL3_X + PAD + ox
    y = MAIN_Y + PAD + oy
    draw_text(surf, "[ TERMINAL ]", font_small, PURPLE, x, y)
    y += int(font_small.get_height() * 1.4)
    pygame.draw.line(surf, PURPLE, (x, y), (COL3_X + COL3_W - PAD + ox, y))
    y += 8
    for i, line in enumerate(WARHAMMER_ASCII):
        if not line:
            y += int(font_micro.get_height() * 0.8)
            continue
        col = RED if i % 2 == 0 else YELLOW
        if state not in (STATE_WIN, STATE_DELETING):
            col = GRAY if i > 6 else (40, 40, 40)
        draw_text(surf, line, font_micro, col, x, y)
        y += int(font_micro.get_height() * 1.2)

def draw_stats_panel(surf):
    """Средняя нижняя зона — статистика"""
    draw_panel(surf, COL1_X, MID_Y, COL1_W, MID_H, CYAN, (0, 10, 15))
    x = COL1_X + PAD
    y = MID_Y + PAD
    draw_text(surf, "[ СТАТИСТИКА СЕССИИ ]", font_small, CYAN, x, y)
    y += int(font_small.get_height() * 1.5)
    pygame.draw.line(surf, CYAN, (x, y), (COL1_X + COL1_W - PAD, y))
    y += 8

    lh = int(font_med.get_height() * 1.5)
    items = [
        ("Спинов:    ", str(stats['spins']),     WHITE,  WHITE),
        ("Потерь:    ", str(stats['losses']),     WHITE,  RED),
        ("Фейков:    ", str(stats['fake_wins']),  WHITE,  YELLOW),
        ("Смертей:   ", str(stats['deaths']),     WHITE,  PURPLE),
        ("Макс.комбо:", str(stats['max_combo']),  WHITE,  ORANGE),
    ]
    for label, val, lc, vc in items:
        draw_text(surf, label, font_med, lc, x, y)
        vx = x + font_med.size(label)[0]
        draw_text(surf, val, font_med, vc, vx, y)
        y += lh

def draw_log_panel(surf):
    """Лог — нижняя строка"""
    draw_panel(surf, COL1_X, LOG_Y, W - PAD*2, LOG_H, GREEN, (0, 12, 0))
    x = COL1_X + PAD
    y = LOG_Y + PAD
    draw_text(surf, "[ ЛОГ ]", font_small, GREEN, x, y)
    y += int(font_small.get_height() * 1.3)
    pygame.draw.line(surf, GREEN, (x, y), (W - PAD*2, y))
    y += 6

    lh = int(font_tiny.get_height() * 1.25)
    cols = 3
    col_w = (W - PAD * 4) // cols
    max_per_col = max(1, (LOG_H - 50) // lh)

    for i, (m, col) in enumerate(log_lines):
        ci = i // max_per_col
        ri = i % max_per_col
        if ci >= cols:
            break
        draw_text(surf, m, font_tiny, col, x + ci * col_w, y + ri * lh)

def draw_degradation_bar(surf):
    bx, by = PAD, BAR_Y
    bw, bh = W - PAD * 2, BAR_H
    draw_panel(surf, bx, by, bw, bh, GRAY, (10, 10, 10))

    combo_h = int(font_small.get_height() * 1.4) if combo > 0 else 0
    inner_x = bx + PAD
    inner_w = bw - PAD * 2
    bar_y   = by + PAD + combo_h
    bar_h   = max(16, bh - PAD * 2 - combo_h)

    # Комбо — отдельная строка над баром, всегда видна
    if combo > 0:
        lvl = combo_level()
        cols_c = [GRAY, YELLOW, ORANGE, RED]
        col = cols_c[lvl]
        txt = f"КОМБО ПРОИГРЫШЕЙ: x{combo}"
        if lvl == 3:
            txt += "   ★ ЛЕГЕНДАРНАЯ НЕМОЩЬ ★"
        elif lvl == 2:
            txt += "   ▲ КРИТИЧЕСКАЯ НЕМОЩЬ"
        elif lvl == 1:
            txt += "   ▲ ПОЗОР"
        draw_text(surf, txt, font_small, col, inner_x, by + PAD)

    pygame.draw.rect(surf, DKGRAY, (inner_x, bar_y, inner_w, bar_h))
    fill = int(inner_w * degradation / 100)
    if fill > 0:
        r = int(220 * degradation / 100)
        g = int(200 * (1 - degradation / 100))
        pygame.draw.rect(surf, (r, g, 0), (inner_x, bar_y, fill, bar_h))
    pygame.draw.rect(surf, GRAY, (inner_x, bar_y, inner_w, bar_h), 1)

    label = f"ДЕГРАДАЦИЯ ИГРОКА: {degradation}%"
    if degradation >= 80:
        label += "   ███ КРИТИЧНО ███"
    elif degradation >= 50:
        label += "   ▓▓▓ ТРЕВОГА ▓▓▓"
    # Тень для читаемости на красном фоне
    draw_text(surf, label, font_small, BLACK, inner_x + 7, bar_y + 3)
    draw_text(surf, label, font_small, WHITE, inner_x + 6, bar_y + 2)

def apply_glitch(surf):
    for _ in range(random.randint(4, 10)):
        gh = random.randint(2, 8)
        gy = random.randint(0, max(0, H - gh - 1))
        shift = random.randint(-30, 30)
        region = pygame.Rect(0, gy, W, gh)
        region = region.clip(surf.get_rect())
        if region.width <= 0 or region.height <= 0:
            continue
        strip = surf.subsurface(region).copy()
        surf.blit(strip, (shift, gy))
        ns = pygame.Surface((W, region.height), pygame.SRCALPHA)
        ns.fill((random.randint(0, 100), 0, 0, 100))
        surf.blit(ns, (0, gy))

# ─── НАЧАЛЬНЫЙ ЛОГ ────────────────────────────────────────────────────────────

log("> Добро пожаловать в Казино", CYAN)
log("> C:\\Windows\\System32 на кону", YELLOW)
log("> шанс смерти: 1/10000", YELLOW)
log("> [SPACE] крутить | [Q] выход", WHITE)

# ─── ГЛАВНЫЙ ЦИКЛ ─────────────────────────────────────────────────────────────

running = True
while running:
    dt = clock.tick(60)

    sx, sy = 0, 0
    if shake_timer > 0:
        shake_timer -= dt
        sx = random.randint(-5, 5)
        sy = random.randint(-4, 4)
    if glitch_timer > 0:
        glitch_timer -= dt

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            is_space = (event.key == pygame.K_SPACE or event.unicode == ' ')
            is_q = (event.key == pygame.K_q or event.unicode in ('q', 'й', 'Й'))
            is_r = (event.key == pygame.K_r or event.unicode in ('r', 'к', 'К'))
            is_esc = (event.key == pygame.K_ESCAPE)

            if is_q or is_esc:
                running = False

            if is_space and state in (STATE_IDLE, STATE_FAKE_WIN, STATE_NEMOSH):
                state = STATE_ROLLING
                roll_timer = 1200
                drum_timer = 0
                deleted_files.clear()
                log("> Крутим рулетку...", YELLOW)

            if is_r and state in (STATE_WIN, STATE_FAKE_WIN, STATE_NEMOSH, STATE_DELETING):
                state = STATE_IDLE
                deleted_files.clear()
                log_lines.clear()
                log("> Новая игра", CYAN)
                log("> System32 восстановлен", GREEN)
                log("> [SPACE] крутить | [Q] выход", WHITE)

    # ── Логика ────────────────────────────────────────────────────────────────
    if state == STATE_ROLLING:
        roll_timer -= dt
        roll_display = random.randint(1, 10000)
        drum_timer -= dt
        if drum_timer <= 0:
            drum_sound.play()
            drum_timer = 80 if roll_timer > 400 else 35

        if roll_timer <= 0:
            roll_value = random.randint(1, 10000)
            stats["spins"] += 1

            if roll_value == 67:
                state = STATE_WIN
                shake_timer = 800
                glitch_timer = 1000
                delete_index = 0
                delete_timer = 0
                win_sound.play()
                stats["deaths"] += 1
                combo = 0
                degradation = min(100, degradation + 40)
                log("> Выпало: 67", RED)
                log("> Инициализация удаления...", RED)

            elif roll_value in FAKE_WIN_NUMS:
                state = STATE_FAKE_WIN
                fakwin_sound.play()
                stats["fake_wins"] += 1
                combo = 0
                degradation = max(0, degradation - 5)
                log("> Выпало: " + str(roll_value), YELLOW)
                log("> молодец, выиграл!", YELLOW)

            else:
                state = STATE_NEMOSH
                lose_sound.play()
                stats["losses"] += 1
                combo += 1
                stats["max_combo"] = max(stats["max_combo"], combo)
                degradation = min(100, degradation + combo_level() * 3 + 2)
                glitch_timer = 300
                lvl = combo_level()
                nemosh_msg = random.choice(NEMOSH_BY_COMBO[lvl])
                log("> Выпало: " + str(roll_value), RED)
                log("> " + nemosh_msg, RED)

            save_stats(stats)

    if state == STATE_WIN:
        delete_timer -= dt
        if delete_timer <= 0 and delete_index < len(VIRTUAL_FS_FILES):
            f = VIRTUAL_FS_FILES[delete_index]
            deleted_files.add(f)
            log("> Удаляю: " + f, RED)
            delete_sound.play()
            delete_index += 1
            delete_timer = 230
            shake_timer = 180
            glitch_timer = 200
        elif delete_index >= len(VIRTUAL_FS_FILES):
            state = STATE_DELETING

    # ── Отрисовка ─────────────────────────────────────────────────────────────
    screen.fill(BLACK)

    # Фоновая сетка
    for gy in range(0, H, 25):
        pygame.draw.line(screen, (6, 12, 6), (0, gy), (W, gy))
    for gx in range(0, W, 50):
        pygame.draw.line(screen, (4, 8, 4), (gx, 0), (gx, H))

    ox, oy = sx, sy

    draw_title(screen, ox, oy)
    draw_main_panel(screen, ox, oy)
    draw_fs_panel(screen, ox, oy)
    draw_warhammer_panel(screen, ox, oy)
    draw_stats_panel(screen)
    draw_log_panel(screen)
    draw_degradation_bar(screen)

    if glitch_timer > 0:
        apply_glitch(screen)

    pygame.display.flip()

save_stats(stats)
pygame.quit()
sys.exit()