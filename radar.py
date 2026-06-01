import pygame
import math
import random
from datetime import datetime

# 1. ИНИЦИАЛИЗАЦИЯ
pygame.init() 

# 2. НАСТРОЙКА ЭКРАНА (Автоматический полный экран)
info = pygame.display.Info()
WIDTH, HEIGHT = info.current_w, info.current_h
# Используем флаги FULLSCREEN для полного экрана и DOUBLEBUF для плавности
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN | pygame.DOUBLEBUF)
pygame.display.set_caption("Radar System")
clock = pygame.time.Clock()

# Скрываем курсор мыши для иммерсивности (опционально)
# pygame.mouse.set_visible(False)

# 3. ШРИФТЫ
font_sm = pygame.font.SysFont('Consolas', 14) 
font_md = pygame.font.SysFont('Consolas', 18, bold=True)

# Глобальные параметры
center = (WIDTH // 2, HEIGHT // 2)
RADAR_RADIUS = min(WIDTH, HEIGHT) // 2 - 60
angle = 0
selected_target_id = None

# Цвета
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
UI_GREEN = (0, 120, 0) # Статичный цвет интерфейса

# Цели
targets = []
for i in range(12):
    t_type = 1 if random.random() > 0.7 else 0
    targets.append([
        random.randint(-RADAR_RADIUS+50, RADAR_RADIUS-50),
        random.randint(-RADAR_RADIUS+50, RADAR_RADIUS-50),
        random.uniform(-0.5, 0.5),
        random.uniform(-0.5, 0.5),
        0, t_type, True, []
    ])

def draw_static_ui():
    """Отрисовка интерфейса БЕЗ системы тревоги"""
    now = datetime.now().strftime("%H:%M:%S")
    
    # Постоянная зеленая рамка
    pygame.draw.rect(screen, UI_GREEN, (0, 0, WIDTH, HEIGHT), 5)
    
    # Время
    time_txt = font_md.render(f"TIME: {now}", True, UI_GREEN)
    screen.blit(time_txt, (20, 20))

    # Сетка радара
    pygame.draw.circle(screen, (0, 60, 0), center, RADAR_RADIUS, 1)
    pygame.draw.circle(screen, (0, 60, 0), center, RADAR_RADIUS // 2, 1)
    
    for a in range(0, 360, 30):
        rad = math.radians(a - 90)
        x_end = center[0] + RADAR_RADIUS * math.cos(rad)
        y_end = center[1] + RADAR_RADIUS * math.sin(rad)
        pygame.draw.line(screen, (0, 40, 0), center, (x_end, y_end), 1)
        
        lbl_text = "N" if a == 0 else f"{a}"
        lbl = font_sm.render(lbl_text, True, (0, 150, 0))
        screen.blit(lbl, (x_end + 5 * math.cos(rad) - 5, y_end + 5 * math.sin(rad) - 5))

def draw_radar():
    global angle, selected_target_id
    
    # Эффект шлейфа
    fade = pygame.Surface((WIDTH, HEIGHT))
    fade.set_alpha(30)
    fade.fill(BLACK)
    screen.blit(fade, (0, 0))

    for i, t in enumerate(targets):
        # Движение
        t[0] += t[2]
        t[1] += t[3]
        
        dist_from_center = math.sqrt(t[0]**2 + t[1]**2)
        if dist_from_center > RADAR_RADIUS:
            t[2] *= -1
            t[3] *= -1

        t_angle = (math.degrees(math.atan2(t[1], t[0])) + 360) % 360
        
        diff = abs(t_angle - angle)
        if diff < 5 or diff > 355:
            t[4] = 255
        else:
            t[4] *= 0.98 

        if t[4] > 10:
            base_color = GREEN if t[5] == 0 else RED
            current_color = [max(0, int(c * (t[4]/255))) for c in base_color]
            
            px, py = center[0] + int(t[0]), center[1] + int(t[1])
            pygame.draw.rect(screen, current_color, (px-3, py-3, 6, 6))
            
            if selected_target_id == i:
                pygame.draw.circle(screen, WHITE, (px, py), 10, 1)
                info_str = f"ID:{i} DST:{int(dist_from_center)}m"
                txt = font_sm.render(info_str, True, WHITE)
                screen.blit(txt, (px + 12, py - 12))

    # Луч
    rad_angle = math.radians(angle)
    target_x = center[0] + RADAR_RADIUS * math.cos(rad_angle)
    target_y = center[1] + RADAR_RADIUS * math.sin(rad_angle)
    pygame.draw.line(screen, (0, 255, 0), center, (target_x, target_y), 2)

    # Статичный интерфейс
    draw_static_ui()

# ЦИКЛ
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = pygame.mouse.get_pos()
            found = False
            # Цикл for должен быть на том же уровне, что и found = False
            for i, t in enumerate(targets):
                px, py = center[0] + t[0], center[1] + t[1]
                if math.sqrt((mx - px)**2 + (my - py)**2) < 20:
                    selected_target_id = i
                    found = True
                    break
            if not found:
                selected_target_id = None

    # Эти функции должны стоять СЛЕВА (на уровне цикла for event...)
    # Чтобы они работали постоянно, а не только при событиях
    draw_radar()
    pygame.display.flip()
    angle = (angle + 2) % 360
    clock.tick(60)

pygame.quit()