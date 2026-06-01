import pygame
import random
import sys

pygame.init()

# --- Настройки окна ---
WIDTH, HEIGHT = 700, 520
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Рандомный выбор чисел")

# --- Цвета ---
BG       = (18, 18, 24)
PANEL    = (28, 28, 38)
ACCENT   = (99, 102, 241)      # индиго
ACCENT_H = (129, 132, 255)
TEXT     = (230, 230, 240)
MUTED    = (140, 140, 160)
SUCCESS  = (52, 211, 153)
ERROR    = (248, 113, 113)
BORDER   = (55, 55, 75)
WHITE    = (255, 255, 255)
CARD_COLORS = [
    (99, 102, 241), (52, 211, 153), (251, 146, 60),
    (236, 72, 153), (56, 189, 248),
]

# --- Шрифты ---
try:
    font_big   = pygame.font.SysFont("segoeui", 42, bold=True)
    font_med   = pygame.font.SysFont("segoeui", 22)
    font_small = pygame.font.SysFont("segoeui", 17)
    font_tiny  = pygame.font.SysFont("segoeui", 13)
except:
    font_big   = pygame.font.SysFont(None, 48)
    font_med   = pygame.font.SysFont(None, 26)
    font_small = pygame.font.SysFont(None, 20)
    font_tiny  = pygame.font.SysFont(None, 15)

clock = pygame.time.Clock()

# --- Состояние ---
input_text   = ""
input_active = False
count_text   = "1"
count_active = False
allow_repeat = False
results      = []
history      = []
error_msg    = ""
anim_timer   = 0        # для анимации результата

def parse_numbers(text):
    nums = []
    for s in text.replace(",", " ").split():
        try:
            nums.append(float(s) if "." in s else int(s))
        except ValueError:
            pass
    return nums

def pick():
    global results, error_msg, anim_timer
    numbers = parse_numbers(input_text)
    try:
        count = max(1, int(count_text))
    except:
        count = 1
    if not numbers:
        error_msg = "Введи хотя бы одно число!"; results = []; return
    if not allow_repeat and count > len(numbers):
        error_msg = f"Нельзя выбрать {count} из {len(numbers)} без повторений"; results = []; return
    error_msg = ""
    if allow_repeat:
        results = random.choices(numbers, k=count)
    else:
        results = random.sample(numbers, k=count)
    history.insert(0, list(results))
    if len(history) > 6:
        history.pop()
    anim_timer = 20

def draw_rect_rounded(surface, color, rect, radius=10, border=0, border_color=None):
    pygame.draw.rect(surface, color, rect, border_radius=radius)
    if border and border_color:
        pygame.draw.rect(surface, border_color, rect, border, border_radius=radius)

def draw_text_centered(surface, text, font, color, cx, cy):
    surf = font.render(text, True, color)
    surface.blit(surf, (cx - surf.get_width() // 2, cy - surf.get_height() // 2))

def draw_checkbox(surface, x, y, checked):
    box = pygame.Rect(x, y, 20, 20)
    draw_rect_rounded(surface, PANEL, box, 5, 1, BORDER)
    if checked:
        pygame.draw.line(surface, SUCCESS, (x+4, y+10), (x+8, y+14), 2)
        pygame.draw.line(surface, SUCCESS, (x+8, y+14), (x+16, y+6), 2)

running = True
while running:
    dt = clock.tick(60)
    mx, my = pygame.mouse.get_pos()
    if anim_timer > 0:
        anim_timer -= 1

    # --- Зоны ---
    input_box  = pygame.Rect(30, 80, 460, 42)
    count_box  = pygame.Rect(30, 152, 100, 38)
    repeat_box = pygame.Rect(155, 157, 20, 20)
    btn_pick   = pygame.Rect(30, 210, 200, 44)
    btn_clear  = pygame.Rect(250, 210, 130, 44)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False; sys.exit()

        if event.type == pygame.MOUSEBUTTONDOWN:
            input_active  = input_box.collidepoint(mx, my)
            count_active  = count_box.collidepoint(mx, my)
            if repeat_box.collidepoint(mx, my):
                allow_repeat = not allow_repeat
            if btn_pick.collidepoint(mx, my):
                pick()
            if btn_clear.collidepoint(mx, my):
                history.clear(); results = []; error_msg = ""

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_TAB:
                input_active, count_active = count_active, input_active
            if event.key == pygame.K_RETURN:
                pick()

            if input_active:
                if event.key == pygame.K_BACKSPACE:
                    input_text = input_text[:-1]
                else:
                    input_text += event.unicode

            elif count_active:
                if event.key == pygame.K_BACKSPACE:
                    count_text = count_text[:-1]
                elif event.unicode.isdigit():
                    count_text += event.unicode

    # --- Рисуем ---
    screen.fill(BG)

    # Заголовок
    draw_text_centered(screen, "🎲 Рандомный выбор", font_med, TEXT, WIDTH // 2, 30)

    # Метка поля ввода
    lbl = font_small.render("Числа (через пробел или запятую):", True, MUTED)
    screen.blit(lbl, (30, 58))

    # Поле ввода чисел
    ib_color = ACCENT if input_active else BORDER
    draw_rect_rounded(screen, PANEL, input_box, 8, 2, ib_color)
    disp = input_text[-52:] if len(input_text) > 52 else input_text
    inp_surf = font_small.render(disp + ("|" if input_active and pygame.time.get_ticks() % 1000 < 500 else ""), True, TEXT)
    screen.blit(inp_surf, (input_box.x + 10, input_box.y + 11))

    # Числа-теги
    tag_x, tag_y = 500, 80
    nums_preview = parse_numbers(input_text)[:8]
    for n in nums_preview:
        tag_surf = font_tiny.render(str(n), True, ACCENT_H)
        tw = tag_surf.get_width() + 14
        if tag_x + tw > WIDTH - 10:
            tag_x = 500; tag_y += 22
        tag_rect = pygame.Rect(tag_x, tag_y + 2, tw, 18)
        draw_rect_rounded(screen, (30, 30, 55), tag_rect, 9)
        screen.blit(tag_surf, (tag_x + 7, tag_y + 3))
        tag_x += tw + 5
    if len(parse_numbers(input_text)) > 8:
        more = font_tiny.render(f"+{len(parse_numbers(input_text))-8}", True, MUTED)
        screen.blit(more, (tag_x, tag_y + 3))

    # Метка кол-ва
    lbl2 = font_small.render("Выбрать:", True, MUTED)
    screen.blit(lbl2, (30, 132))

    # Поле кол-ва
    cb_color = ACCENT if count_active else BORDER
    draw_rect_rounded(screen, PANEL, count_box, 8, 2, cb_color)
    ct_surf = font_small.render(count_text + ("|" if count_active and pygame.time.get_ticks() % 1000 < 500 else ""), True, TEXT)
    screen.blit(ct_surf, (count_box.x + 10, count_box.y + 10))

    # Повторения
    draw_checkbox(screen, 155, 157, allow_repeat)
    rep_lbl = font_small.render("Повторения", True, MUTED)
    screen.blit(rep_lbl, (180, 158))

    # Кнопка Выбрать
    btn_col = ACCENT_H if btn_pick.collidepoint(mx, my) else ACCENT
    draw_rect_rounded(screen, btn_col, btn_pick, 10)
    draw_text_centered(screen, "🎲  Выбрать!", font_small, WHITE, btn_pick.centerx, btn_pick.centery)

    # Кнопка Очистить
    draw_rect_rounded(screen, PANEL, btn_clear, 10, 1, BORDER)
    draw_text_centered(screen, "Очистить", font_small, MUTED, btn_clear.centerx, btn_clear.centery)

    # Ошибка
    if error_msg:
        err_surf = font_small.render(error_msg, True, ERROR)
        screen.blit(err_surf, (30, 262))

    # Результат
    if results:
        scale = 1.0 + 0.06 * (anim_timer / 20)
        res_y = 270
        card_w = min(90, (WIDTH - 60) // max(len(results), 1) - 8)
        total_w = len(results) * (card_w + 8)
        start_x = (WIDTH - total_w) // 2
        for i, n in enumerate(results):
            col = CARD_COLORS[i % len(CARD_COLORS)]
            cx = start_x + i * (card_w + 8)
            card = pygame.Rect(cx, res_y, card_w, 72)
            draw_rect_rounded(screen, (col[0]//4, col[1]//4, col[2]//4), card, 12)
            draw_rect_rounded(screen, col, card, 12, 2, col)
            num_surf = font_big.render(str(n), True, WHITE)
            if num_surf.get_width() > card_w - 10:
                num_surf = font_med.render(str(n), True, WHITE)
            screen.blit(num_surf, (cx + (card_w - num_surf.get_width()) // 2, res_y + (72 - num_surf.get_height()) // 2))

    # История
    hist_y = 360
    pygame.draw.line(screen, BORDER, (30, hist_y), (WIDTH - 30, hist_y), 1)
    hist_lbl = font_small.render("История:", True, MUTED)
    screen.blit(hist_lbl, (30, hist_y + 8))
    for i, h in enumerate(history):
        txt = f"#{i+1}:  {h}"
        if len(txt) > 60: txt = txt[:57] + "..."
        h_surf = font_small.render(txt, True, TEXT if i == 0 else MUTED)
        screen.blit(h_surf, (30, hist_y + 30 + i * 22))

    pygame.display.flip()

pygame.quit()
