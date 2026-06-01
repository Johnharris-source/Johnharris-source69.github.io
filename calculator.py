import pygame
import sys
import random
import os
import cv2
import numpy

pygame.init()
MIXER_OK = False
try:
    pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
    MIXER_OK = True
except Exception:
    pass

W, H = 400, 680
clock = pygame.time.Clock()

info = pygame.display.Info()
SW, SH = info.current_w, info.current_h
if SW <= 0 or SH <= 0:
    SW, SH = 1920, 1080

screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Калькулятор")

BG        = (15, 15, 20)
SCREEN_BG = (10, 10, 14)
BTN_BG    = (30, 30, 40)
BTN_OP    = (35, 60, 100)
BTN_EQ    = (20, 100, 60)
BTN_CLR   = (100, 30, 30)
WHITE     = (240, 240, 245)
GRAY      = (140, 140, 160)
BLUE_OP   = (100, 160, 255)
GREEN_EQ  = (80, 220, 130)
RED_CLR   = (255, 90, 90)

try:
    font_big   = pygame.font.SysFont("dejavusansmono", 32, bold=True)
    font_med   = pygame.font.SysFont("dejavusansmono", 18)
    font_small = pygame.font.SysFont("dejavusansmono", 13)
    font_expr  = pygame.font.SysFont("dejavusansmono", 14)
except:
    font_big   = pygame.font.Font(None, 36)
    font_med   = pygame.font.Font(None, 22)
    font_small = pygame.font.Font(None, 16)
    font_expr  = pygame.font.Font(None, 18)

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

# --- BSOD ---
BSOD_IMG = None
for candidate in ["bluescreen.png", "bluescreen.jpg"]:
    p = os.path.join(SCRIPT_DIR, candidate)
    if os.path.exists(p):
        try:
            raw = pygame.image.load(p)
            BSOD_IMG = pygame.transform.scale(raw, (SW, SH))
            break
        except: pass

# --- Тюлень ---
SEAL_IMG = None
seal_path = os.path.join(SCRIPT_DIR, "seal.png")
if os.path.exists(seal_path):
    try:
        raw = pygame.image.load(seal_path).convert_alpha()
        SEAL_IMG = pygame.transform.smoothscale(raw, (90, 60))
    except: pass

# Звук тюленя
SEAL_SOUND = None
if MIXER_OK:
    for snd in ["seal.mp3", "seal.wav"]:
        sp = os.path.join(SCRIPT_DIR, snd)
        if os.path.exists(sp):
            try:
                SEAL_SOUND = pygame.mixer.Sound(sp)
                SEAL_SOUND.set_volume(0.7)
                break
            except: pass

seal_bounce = 0      # анимация прыжка
seal_bounce_dir = 1
seal_honk_timer = 0  # таймер показа "ARF!"

def play_seal():
    global seal_bounce, seal_honk_timer
    seal_bounce = 8
    seal_honk_timer = 60
    if SEAL_SOUND:
        SEAL_SOUND.play()

# --- Видео ---
VIDEO_PATH = os.path.join(SCRIPT_DIR, "scare.mp4")
AUDIO_PATH = os.path.join(SCRIPT_DIR, "scare_audio.wav")
video_cap = None
video_fps = 25.0
video_frame_surf = None
video_last_frame_time = 0

def start_rickroll():
    global screen, video_cap, video_fps, video_last_frame_time
    if not os.path.exists(VIDEO_PATH): return
    video_cap = cv2.VideoCapture(VIDEO_PATH)
    video_fps = video_cap.get(cv2.CAP_PROP_FPS) or 25.0
    video_last_frame_time = pygame.time.get_ticks()
    state["mode"] = "rickroll"
    screen = pygame.display.set_mode((SW, SH), pygame.FULLSCREEN)
    if MIXER_OK and os.path.exists(AUDIO_PATH):
        pygame.mixer.music.load(AUDIO_PATH)
        pygame.mixer.music.play()

def stop_rickroll():
    global screen, video_cap
    if video_cap: video_cap.release(); video_cap = None
    if MIXER_OK: pygame.mixer.music.stop()
    state["mode"] = "calc"
    state["cur"] = "0"; state["expr"] = ""; state["just_evaled"] = False
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Калькулятор")

def draw_rickroll():
    global video_cap, video_last_frame_time, video_frame_surf
    if not video_cap: return
    now = pygame.time.get_ticks()
    if now - video_last_frame_time >= 1000.0 / video_fps:
        ret, frame = video_cap.read()
        if not ret:
            video_cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            if MIXER_OK: pygame.mixer.music.rewind()
            ret, frame = video_cap.read()
        if ret:
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frame = cv2.resize(frame, (SW, SH))
            video_frame_surf = pygame.surfarray.make_surface(frame.swapaxes(0, 1))
        video_last_frame_time = now
    if video_frame_surf: screen.blit(video_frame_surf, (0, 0))
    else: screen.fill((0, 0, 0))

# --- Ответы ---
CHAOS_ANSWERS = [
    "хз", "не знаю", "может 42?", "спроси гугл", "ты серьёзно?",
    "ERROR 404", "null", "undefined", "NaN", "вроде да?",
    "сам считай", "¯\\_(ツ)_/¯", "это зависит", "Infinity",
    "попробуй снова", "компьютер устал",
    ">>> print('Hello, World!')", "Hello, World!",
    "print(42)", ">>> ???", "SyntaxError: invalid",
    "OverflowError", "404: Math Not Found",
]

# --- Кнопки ---
BUTTONS = [
    ("C",   0, 0, 1, "clr"),  ("±",  1, 0, 1, "op"),   ("%",  2, 0, 1, "op"),  ("÷", 3, 0, 1, "op"),
    ("7",   0, 1, 1, "num"),  ("8",  1, 1, 1, "num"),   ("9",  2, 1, 1, "num"), ("×", 3, 1, 1, "op"),
    ("4",   0, 2, 1, "num"),  ("5",  1, 2, 1, "num"),   ("6",  2, 2, 1, "num"), ("−", 3, 2, 1, "op"),
    ("1",   0, 3, 1, "num"),  ("2",  1, 3, 1, "num"),   ("3",  2, 3, 1, "num"), ("+", 3, 3, 1, "op"),
    ("0",   0, 4, 2, "num"),  (".",  2, 4, 1, "num"),   ("=",  3, 4, 1, "eq"),
    ("Hello World", 0, 5, 2, "chaos"), ("💥 BSOD", 2, 5, 2, "chaos"),
]

PAD = 10
SEAL_AREA_H = 80
BTN_AREA_Y = 240 + SEAL_AREA_H
BTN_AREA_H = H - BTN_AREA_Y - PAD
ROWS = 6; COLS = 4
BTN_W = (W - PAD * 2 - PAD * (COLS - 1)) // COLS
BTN_H = (BTN_AREA_H - PAD * (ROWS - 1)) // ROWS

def btn_rect(col, row, colspan=1):
    x = PAD + col * (BTN_W + PAD)
    y = BTN_AREA_Y + row * (BTN_H + PAD)
    return pygame.Rect(x, y, BTN_W * colspan + PAD * (colspan - 1), BTN_H)

def draw_rounded_rect(surf, color, rect, r=12):
    pygame.draw.rect(surf, color, rect, border_radius=r)

def render_text_center(surf, text, font, color, rect):
    try: s = font.render(text, True, color)
    except: s = font.render("?", True, color)
    surf.blit(s, (rect.centerx - s.get_width()//2, rect.centery - s.get_height()//2))

def fmt_number(v):
    if v == int(v): return str(int(v))
    return f"{v:.10g}"

state = {
    "cur": "0", "expr": "", "just_evaled": False,
    "mode": "calc",
}

def calculate(a, op, b):
    if op == '+': return a + b
    if op == '-': return a - b
    if op == '×': return a * b
    if op == '÷':
        if b == 0: return None
        return a / b

def trigger_bsod():
    global screen
    state["mode"] = "bsod"
    screen = pygame.display.set_mode((SW, SH), pygame.FULLSCREEN)

def press(label):
    s = state
    if s["mode"] != "calc": return
    play_seal()
    if label == "C":
        s["cur"] = "0"; s["expr"] = ""; s["just_evaled"] = False; return
    if label == "±":
        try: s["cur"] = fmt_number(float(s["cur"]) * -1)
        except: pass; return
    if label == "%":
        try: s["cur"] = fmt_number(float(s["cur"]) / 100)
        except: pass; return
    if label in ("+", "−", "×", "÷"):
        s["expr"] = s["cur"] + " " + label + " "
        s["cur"] = "0"; s["just_evaled"] = False; return
    if label == ".":
        if "." not in s["cur"]: s["cur"] += "."; return
    if label == "=":
        if not s["expr"]: return
        parts = s["expr"].strip().split(" ")
        if len(parts) < 2: return
        try:
            a = float(parts[0]); op = parts[1]; b = float(s["cur"])
        except: return
        full = s["expr"] + s["cur"]
        s["expr"] = full + " ="
        if op == '÷' and b == 0:
            s["cur"] = "∞"
            s["just_evaled"] = True
            pygame.time.set_timer(pygame.USEREVENT + 2, 600)
            return
        s["cur"] = random.choice(CHAOS_ANSWERS)
        s["just_evaled"] = True
        pygame.time.set_timer(pygame.USEREVENT + 1, 1000)
        return
    if label == "Hello World":
        s["cur"] = "Hello, World!"; s["expr"] = ">>> print(...)"; return
    if label == "💥 BSOD":
        trigger_bsod(); return
    if s["just_evaled"]:
        s["cur"] = label; s["expr"] = ""; s["just_evaled"] = False
    else:
        s["cur"] = label if s["cur"] == "0" else s["cur"] + label

def draw_seal():
    global seal_bounce, seal_honk_timer
    # Зона тюленя
    seal_zone = pygame.Rect(PAD, 240, W - PAD*2, SEAL_AREA_H)
    draw_rounded_rect(screen, (20, 20, 30), seal_zone, 10)

    # Анимация прыжка
    bounce_y = 0
    if seal_bounce > 0:
        bounce_y = -seal_bounce
        seal_bounce = max(0, seal_bounce - 1)

    sx = seal_zone.centerx - 45
    sy = seal_zone.centery - 30 + bounce_y

    if SEAL_IMG:
        screen.blit(SEAL_IMG, (sx, sy))
    else:
        # Фолбэк — просто текст
        try:
            ef = pygame.font.SysFont("segoeuiemoji", 40)
            es = ef.render("🦭", True, WHITE)
            screen.blit(es, (sx, sy))
        except:
            pass

    # ARF! при нажатии
    if seal_honk_timer > 0:
        seal_honk_timer -= 1
        alpha = min(255, seal_honk_timer * 8)
        try:
            hf = pygame.font.SysFont("dejavusansmono", 20, bold=True)
            hs = hf.render("ARF!", True, (255, 220, 50))
            screen.blit(hs, (sx + 95, sy + 10))
        except: pass

def draw_calc():
    global seal_bounce
    s = state
    screen.fill(BG)

    sr = pygame.Rect(PAD, PAD, W - PAD*2, 220)
    draw_rounded_rect(screen, SCREEN_BG, sr, 14)
    pygame.draw.rect(screen, (40, 40, 55), sr, 1, border_radius=14)

    if s["expr"]:
        es = font_expr.render(s["expr"][-38:], True, GRAY)
        screen.blit(es, (sr.right - es.get_width() - 14, sr.top + 16))

    disp = s["cur"]
    f = font_big if len(disp) <= 14 else (font_med if len(disp) <= 22 else font_small)
    ds = f.render(disp, True, WHITE)
    screen.blit(ds, (sr.right - ds.get_width() - 14, sr.centery + 20))

    draw_seal()

    mx, my = pygame.mouse.get_pos()
    for (label, col, row, colspan, btype) in BUTTONS:
        r = btn_rect(col, row, colspan)
        hovered = r.collidepoint(mx, my)
        if btype == "clr":     base = BTN_CLR
        elif btype == "op":    base = BTN_OP
        elif btype == "eq":    base = BTN_EQ
        elif btype == "chaos": base = (40, 35, 55)
        else:                  base = BTN_BG
        color = tuple(min(255, c + 22) for c in base) if hovered else base
        draw_rounded_rect(screen, color, r, 10)
        if btype == "clr":     tc = RED_CLR
        elif btype == "op":    tc = BLUE_OP
        elif btype == "eq":    tc = GREEN_EQ
        elif btype == "chaos": tc = (180, 140, 220)
        else:                  tc = WHITE
        lf = font_small if len(label) > 6 else font_med
        render_text_center(screen, label, lf, tc, r)

def draw_bsod():
    if BSOD_IMG: screen.blit(BSOD_IMG, (0, 0))
    else:
        screen.fill((0, 0, 170))
        t = font_med.render(":( bluescreen.png not found", True, WHITE)
        screen.blit(t, (20, SH//2 - 10))

BSOD_TRIGGER    = pygame.USEREVENT + 1
RICKROLL_TRIGGER = pygame.USEREVENT + 2

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == BSOD_TRIGGER:
            pygame.time.set_timer(BSOD_TRIGGER, 0)
            trigger_bsod()

        elif event.type == RICKROLL_TRIGGER:
            pygame.time.set_timer(RICKROLL_TRIGGER, 0)
            start_rickroll()

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if state["mode"] == "bsod":
                state["mode"] = "calc"
                state["cur"] = "0"; state["expr"] = ""; state["just_evaled"] = False
                screen = pygame.display.set_mode((W, H))
                pygame.display.set_caption("Калькулятор")
            elif state["mode"] == "rickroll":
                stop_rickroll()
            else:
                mx, my = event.pos
                for (label, col, row, colspan, btype) in BUTTONS:
                    r = btn_rect(col, row, colspan)
                    if r.collidepoint(mx, my):
                        press(label); break

        elif event.type == pygame.KEYDOWN:
            if state["mode"] == "bsod":
                state["mode"] = "calc"
                state["cur"] = "0"; state["expr"] = ""; state["just_evaled"] = False
                screen = pygame.display.set_mode((W, H))
                pygame.display.set_caption("Калькулятор")
            elif state["mode"] == "rickroll":
                stop_rickroll()
            else:
                k = event.key
                mapping = {
                    pygame.K_0: "0", pygame.K_KP0: "0",
                    pygame.K_1: "1", pygame.K_KP1: "1",
                    pygame.K_2: "2", pygame.K_KP2: "2",
                    pygame.K_3: "3", pygame.K_KP3: "3",
                    pygame.K_4: "4", pygame.K_KP4: "4",
                    pygame.K_5: "5", pygame.K_KP5: "5",
                    pygame.K_6: "6", pygame.K_KP6: "6",
                    pygame.K_7: "7", pygame.K_KP7: "7",
                    pygame.K_8: "8", pygame.K_KP8: "8",
                    pygame.K_9: "9", pygame.K_KP9: "9",
                    pygame.K_PLUS: "+", pygame.K_KP_PLUS: "+",
                    pygame.K_MINUS: "−", pygame.K_KP_MINUS: "−",
                    pygame.K_ASTERISK: "×", pygame.K_KP_MULTIPLY: "×",
                    pygame.K_SLASH: "÷", pygame.K_KP_DIVIDE: "÷",
                    pygame.K_PERIOD: ".", pygame.K_KP_PERIOD: ".",
                    pygame.K_RETURN: "=", pygame.K_KP_ENTER: "=", pygame.K_EQUALS: "=",
                    pygame.K_ESCAPE: "C", pygame.K_F12: "💥 BSOD",
                }
                if k in mapping: press(mapping[k])
                elif k == pygame.K_BACKSPACE:
                    state["cur"] = state["cur"][:-1] or "0"

    if state["mode"] == "calc":
        draw_calc()
    elif state["mode"] == "bsod":
        draw_bsod()
    elif state["mode"] == "rickroll":
        draw_rickroll()

    pygame.display.flip()
    clock.tick(60)

if video_cap: video_cap.release()
pygame.quit()
sys.exit()
