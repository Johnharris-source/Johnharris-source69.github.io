#!/usr/bin/env python3
import pygame
import httpx
import json
import math
import random
import sys
import time
import threading

pygame.init()


info = pygame.display.Info()
W, H = info.current_w, info.current_h
screen = pygame.display.set_mode((W, H), pygame.FULLSCREEN)
pygame.display.set_caption("WEATHER // VORONEZH")
clock = pygame.time.Clock()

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
font_big    = mkfont(48, bold=True)
font_med    = mkfont(22)
font_small  = mkfont(17)
font_tiny   = mkfont(13)
font_micro  = mkfont(11)

BLACK  = (0,   0,   0)
GREEN  = (0,   200, 0)
RED    = (220, 30,  30)
YELLOW = (255, 210, 0)
WHITE  = (210, 210, 210)
GRAY   = (70,  70,  70)
DKGRAY = (15,  15,  20)
CYAN   = (0,   190, 210)
ORANGE = (255, 140, 0)
BLUE   = (40,  120, 255)
LTBLUE = (100, 180, 255)
PURPLE = (160, 0,   220)

PAD = int(W * 0.02)

WEATHER_ICONS = {
    "Clear":        ["    \\   |   /    ",
                     "      .--.      ",
                     "  -- (    ) --  ",
                     "      `--'      ",
                     "    /   |   \\   "],
    "Sunny":        ["    \\   |   /    ",
                     "      .--.      ",
                     "  -- ( ☀️) --  ",
                     "      `--'      ",
                     "    /   |   \\   "],
    "Clouds":       ["             ",
                     "    .--.     ",
                     " .-(    ).   ",
                     "(___.__)__)  ",
                     "             "],
    "Rain":         ["    .--.     ",
                     " .-(    ).   ",
                     "(___.__)__)  ",
                     " ʻ ʻ ʻ ʻ ʻ  ",
                     " ʻ ʻ ʻ ʻ ʻ  "],
    "Drizzle":      ["    .--.     ",
                     " .-(    ).   ",
                     "(___.__)__)  ",
                     "  ' ' ' '    ",
                     "             "],
    "Thunderstorm": ["    .--.     ",
                     " .-(    ).   ",
                     "(___.__)__)  ",
                     "    ⚡        ",
                     "  ʻ ʻ ʻ ʻ   "],
    "Snow":         ["    .--.     ",
                     " .-(    ).   ",
                     "(___.__)__)  ",
                     "  *  *  *    ",
                     " *  *  *  *  "],
    "Mist":         ["             ",
                     " _ - _ - _   ",
                     "  _ - _ - _  ",
                     " _ - _ - _   ",
                     "             "],
    "Fog":          ["             ",
                     " _ - _ - _   ",
                     "  _ - _ - _  ",
                     " _ - _ - _   ",
                     "             "],
}

ICON_COLORS = {
    "Clear":        YELLOW,
    "Sunny":        YELLOW,
    "Clouds":       GRAY,
    "Rain":         LTBLUE,
    "Drizzle":      LTBLUE,
    "Thunderstorm": PURPLE,
    "Snow":         WHITE,
    "Mist":         GRAY,
    "Fog":          GRAY,
}

weather_data = None
forecast_data = []
last_update = 0
loading = True
error_msg = ""

PARTICLES = []
for _ in range(60):
    PARTICLES.append({
        "x": random.randint(0, W),
        "y": random.randint(0, H),
        "speed": random.uniform(0.5, 2.0),
        "size": random.randint(1, 3),
        "alpha": random.randint(30, 100),
    })

def fetch_weather():
    global weather_data, forecast_data, last_update, loading, error_msg
    try:
        with httpx.Client(timeout=10) as client:
            r = client.get(
                "https://wttr.in/Voronezh",
                params={"format": "j1"},
                headers={"Accept": "application/json"}
            )
            d = r.json()
            cur = d["current_condition"][0]
            weather_data = {
                "temp_c":    int(cur["temp_C"]),
                "feels":     int(cur["FeelsLikeC"]),
                "humidity":  int(cur["humidity"]),
                "wind_kmh":  int(cur["windspeedKmph"]),
                "wind_dir":  cur["winddir16Point"],
                "desc":      cur["weatherDesc"][0]["value"],
                "vis":       int(cur["visibility"]),
                "pressure":  int(cur["pressure"]),
            }
            forecast_data = []
            for day in d["weather"][:3]:
                forecast_data.append({
                    "date":    day["date"],
                    "max":     int(day["maxtempC"]),
                    "min":     int(day["mintempC"]),
                    "desc":    day["hourly"][4]["weatherDesc"][0]["value"],
                    "rain":    int(day["hourly"][4].get("chanceofrain", 0)),
                })
        last_update = time.time()
        error_msg = ""
    except Exception as e:
        error_msg = str(e)
    finally:
        loading = False

def get_icon_key(desc):
    desc_lower = desc.lower()
    for key in WEATHER_ICONS:
        if key.lower() in desc_lower:
            return key
    if "sun" in desc_lower or "clear" in desc_lower:
        return "Clear"
    if "cloud" in desc_lower or "overcast" in desc_lower:
        return "Clouds"
    if "rain" in desc_lower or "shower" in desc_lower:
        return "Rain"
    if "thunder" in desc_lower or "storm" in desc_lower:
        return "Thunderstorm"
    if "snow" in desc_lower or "blizzard" in desc_lower:
        return "Snow"
    if "fog" in desc_lower or "mist" in desc_lower:
        return "Mist"
    return "Clouds"

def get_temp_color(temp):
    if temp <= -10: return LTBLUE
    if temp <= 0:   return BLUE
    if temp <= 10:  return CYAN
    if temp <= 20:  return GREEN
    if temp <= 28:  return YELLOW
    return RED

def draw_text(surf, text, font, color, x, y, alpha=255):
    s = font.render(text, True, color)
    if alpha < 255:
        s.set_alpha(alpha)
    surf.blit(s, (x, y))

def draw_panel(surf, x, y, w, h, border_col=CYAN, fill=(0,10,20), alpha=180):
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    s.fill((*fill, alpha))
    surf.blit(s, (x, y))
    pygame.draw.rect(surf, border_col, (x, y, w, h), 1)

def draw_particles(surf, weather_desc):
    desc = weather_desc.lower() if weather_desc else ""
    is_rain = any(w in desc for w in ["rain", "shower", "drizzle"])
    is_snow = any(w in desc for w in ["snow", "blizzard"])

    for p in PARTICLES:
        if is_rain:
            p["y"] += p["speed"] * 4
            p["x"] += 1
            col = LTBLUE
            pygame.draw.line(surf, col, (int(p["x"]), int(p["y"])),
                             (int(p["x"])+2, int(p["y"])+6), 1)
        elif is_snow:
            p["y"] += p["speed"] * 0.8
            p["x"] += math.sin(p["y"] * 0.05) * 0.5
            col = WHITE
            pygame.draw.circle(surf, col, (int(p["x"]), int(p["y"])), p["size"])
        else:
            # просто пыль/звёзды
            p["y"] -= p["speed"] * 0.2
            col = (0, int(p["alpha"]), 0)
            pygame.draw.circle(surf, col, (int(p["x"]), int(p["y"])), 1)

        if p["y"] > H + 10:
            p["y"] = -10
            p["x"] = random.randint(0, W)
        if p["y"] < -10:
            p["y"] = H + 10
        if p["x"] > W + 10:
            p["x"] = 0

def draw_wind_compass(surf, cx, cy, r, direction, speed):
    dirs = ["N","NE","E","SE","S","SW","W","NW"]
    pygame.draw.circle(surf, GRAY, (cx, cy), r, 1)
    pygame.draw.circle(surf, DKGRAY, (cx, cy), r-1)

    for i, d in enumerate(dirs):
        angle = math.radians(i * 45 - 90)
        x1 = cx + int((r-4) * math.cos(angle))
        y1 = cy + int((r-4) * math.sin(angle))
        x2 = cx + int((r+8) * math.cos(angle))
        y2 = cy + int((r+8) * math.sin(angle))
        col = RED if d == "N" else GRAY
        draw_text(surf, d, font_micro, col,
                  cx + int((r+14) * math.cos(angle)) - 5,
                  cy + int((r+14) * math.sin(angle)) - 6)

    # Стрелка в направлении ветра
    dir_map = {"N":0,"NNE":22.5,"NE":45,"ENE":67.5,"E":90,"ESE":112.5,
               "SE":135,"SSE":157.5,"S":180,"SSW":202.5,"SW":225,"WSW":247.5,
               "W":270,"WNW":292.5,"NW":315,"NNW":337.5}
    deg = dir_map.get(direction, 0)
    angle = math.radians(deg - 90)
    ax = cx + int((r-8) * math.cos(angle))
    ay = cy + int((r-8) * math.sin(angle))
    pygame.draw.line(surf, CYAN, (cx, cy), (ax, ay), 2)
    pygame.draw.circle(surf, CYAN, (ax, ay), 4)

    draw_text(surf, f"{speed}", font_small, YELLOW,
              cx - font_small.size(f"{speed}")[0]//2, cy - font_small.get_height()//2)
    draw_text(surf, "km/h", font_micro, GRAY,
              cx - font_micro.size("km/h")[0]//2, cy + font_small.get_height()//2 - 4)

def draw_forecast_chart(surf, x, y, w, h, forecast):
    if not forecast:
        return
    draw_panel(surf, x, y, w, h, CYAN, (0, 8, 15))
    draw_text(surf, "[ ПРОГНОЗ ]", font_small, CYAN, x+PAD, y+PAD)
    pygame.draw.line(surf, CYAN, (x+PAD, y+30), (x+w-PAD, y+30))

    col_w = (w - PAD*2) // len(forecast)
    day_names = ["Сегодня", "Завтра", "Послезавтра"]

    all_temps = [t for d in forecast for t in (d["max"], d["min"])]
    t_min, t_max = min(all_temps), max(all_temps)
    t_range = max(t_max - t_min, 1)

    chart_top = y + 40
    chart_h = h - 80
    bar_area_h = int(chart_h * 0.5)

    for i, day in enumerate(forecast):
        cx = x + PAD + i * col_w + col_w // 2

        # Название дня
        label = day_names[i] if i < len(day_names) else day["date"]
        draw_text(surf, label, font_tiny, WHITE,
                  cx - font_tiny.size(label)[0]//2, chart_top)

        # Иконка погоды
        icon_key = get_icon_key(day["desc"])
        icon = WEATHER_ICONS.get(icon_key, WEATHER_ICONS["Clouds"])
        icon_col = ICON_COLORS.get(icon_key, GRAY)
        iy = chart_top + 18
        for line in icon[:3]:
            draw_text(surf, line, font_micro, icon_col,
                      cx - font_micro.size(line)[0]//2, iy)
            iy += font_micro.get_height()

        # Бары температур
        bar_y = chart_top + 75
        max_h = int((day["max"] - t_min) / t_range * bar_area_h) + 10
        min_h = int((day["min"] - t_min) / t_range * bar_area_h) + 5
        bw = int(col_w * 0.3)

        # Макс
        mc = get_temp_color(day["max"])
        pygame.draw.rect(surf, mc,
                         (cx - bw - 2, bar_y + bar_area_h - max_h, bw, max_h))
        draw_text(surf, f"{day['max']}°", font_tiny, mc,
                  cx - bw - 2, bar_y + bar_area_h - max_h - 16)

        # Мин
        nc = get_temp_color(day["min"])
        pygame.draw.rect(surf, nc,
                         (cx + 2, bar_y + bar_area_h - min_h, bw, min_h))
        draw_text(surf, f"{day['min']}°", font_tiny, nc,
                  cx + 2, bar_y + bar_area_h - min_h - 16)

        # Дождь
        rain_y = bar_y + bar_area_h + 6
        draw_text(surf, f"💧{day['rain']}%", font_micro, LTBLUE,
                  cx - font_micro.size(f"💧{day['rain']}%")[0]//2, rain_y)

# Запускаем загрузку в фоне
t = threading.Thread(target=fetch_weather, daemon=True)
t.start()

anim_t = 0
running = True
refresh_interval = 600  # раз в 10 минут

while running:
    dt = clock.tick(60)
    anim_t += dt * 0.001

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_q):
                running = False
            if event.key == pygame.K_r:
                loading = True
                t = threading.Thread(target=fetch_weather, daemon=True)
                t.start()

    # Авто-обновление
    if not loading and time.time() - last_update > refresh_interval:
        loading = True
        t = threading.Thread(target=fetch_weather, daemon=True)
        t.start()

    screen.fill((2, 4, 8))

    # Сетка на фоне
    for gy in range(0, H, 30):
        alpha = int(20 + 10 * math.sin(anim_t + gy * 0.01))
        pygame.draw.line(screen, (0, alpha, 0), (0, gy), (W, gy))

    desc = weather_data["desc"] if weather_data else ""
    draw_particles(screen, desc)

    # Заголовок
    col_pulse = int(150 + 50 * math.sin(anim_t * 2))
    title_col = (0, col_pulse, col_pulse)
    draw_panel(screen, PAD, PAD, W - PAD*2, int(H*0.07), title_col, (0, 10, 15))
    draw_text(screen, "[ WEATHER STATION // VORONEZH ]", font_title, title_col,
              PAD*2, PAD + int(H*0.07)*0.2)
    t_str = time.strftime("%H:%M:%S")
    draw_text(screen, t_str, font_med, GRAY,
              W - PAD - font_med.size(t_str)[0] - PAD,
              PAD + int(H*0.07)*0.2)
    draw_text(screen, "[R] обновить   [Q] выход", font_micro, GRAY,
              W//2, PAD + int(H*0.07)*0.55)

    if loading:
        dots = "." * (int(anim_t * 3) % 4)
        msg = f"Загрузка данных{dots}"
        draw_text(screen, msg, font_big, CYAN,
                  W//2 - font_big.size(msg)[0]//2, H//2 - 40)
    elif error_msg:
        draw_text(screen, "Ошибка соединения", font_med, RED,
                  W//2 - 120, H//2 - 20)
        draw_text(screen, error_msg[:60], font_tiny, GRAY,
                  W//2 - 200, H//2 + 10)
    else:
        d = weather_data
        icon_key = get_icon_key(d["desc"])
        icon = WEATHER_ICONS.get(icon_key, WEATHER_ICONS["Clouds"])
        icon_col = ICON_COLORS.get(icon_key, GRAY)
        temp_col = get_temp_color(d["temp_c"])

        # ── Левая панель: температура + иконка
        lx, ly = PAD, PAD + int(H*0.07) + PAD
        lw, lh = int(W*0.28), int(H*0.40)
        draw_panel(screen, lx, ly, lw, lh, temp_col, (0, 8, 5))

        iy = ly + PAD
        for line in icon:
            draw_text(screen, line, font_med, icon_col,
                      lx + lw//2 - font_med.size(line)[0]//2, iy)
            iy += font_med.get_height() + 2

        temp_str = f"{d['temp_c']}°C"
        draw_text(screen, temp_str, font_big, temp_col,
                  lx + lw//2 - font_big.size(temp_str)[0]//2, iy + 8)
        iy += font_big.get_height() + 6

        draw_text(screen, d["desc"], font_small, WHITE,
                  lx + lw//2 - font_small.size(d["desc"])[0]//2, iy)
        iy += font_small.get_height() + 4

        feels_str = f"Ощущается: {d['feels']}°C"
        draw_text(screen, feels_str, font_tiny, GRAY,
                  lx + lw//2 - font_tiny.size(feels_str)[0]//2, iy)

        # ── Средняя панель: детали
        mx, my = lx + lw + PAD, ly
        mw, mh = int(W*0.32), lh
        draw_panel(screen, mx, my, mw, mh, CYAN, (0, 8, 15))
        draw_text(screen, "[ ДЕТАЛИ ]", font_small, CYAN, mx+PAD, my+PAD)
        pygame.draw.line(screen, CYAN, (mx+PAD, my+32), (mx+mw-PAD, my+32))

        details = [
            ("💧 Влажность",   f"{d['humidity']}%",    LTBLUE),
            ("👁  Видимость",   f"{d['vis']} km",       WHITE),
            ("🌡  Давление",    f"{d['pressure']} hPa", YELLOW),
            ("💨 Ветер",        f"{d['wind_kmh']} km/h {d['wind_dir']}", CYAN),
        ]
        dy = my + 42
        for label, val, col in details:
            draw_text(screen, label, font_small, GRAY, mx+PAD, dy)
            draw_text(screen, val, font_small, col,
                      mx + mw - PAD - font_small.size(val)[0], dy)
            dy += int(font_small.get_height() * 1.8)

        # ── Правая панель: компас ветра
        rx, ry = mx + mw + PAD, ly
        rw = W - rx - PAD
        rh = lh
        draw_panel(screen, rx, ry, rw, rh, ORANGE, (10, 5, 0))
        draw_text(screen, "[ ВЕТЕР ]", font_small, ORANGE, rx+PAD, ry+PAD)
        pygame.draw.line(screen, ORANGE, (rx+PAD, ry+32), (rx+rw-PAD, ry+32))

        compass_r = min(rw, rh) // 3
        draw_wind_compass(screen,
                          rx + rw//2, ry + rh//2 + 10,
                          compass_r,
                          d["wind_dir"], d["wind_kmh"])

        # ── Нижняя панель: прогноз
        fy = ly + lh + PAD
        fh = H - fy - PAD
        draw_forecast_chart(screen, PAD, fy, W - PAD*2, fh, forecast_data)

        # Время обновления
        upd = time.strftime("%H:%M", time.localtime(last_update))
        draw_text(screen, f"Обновлено: {upd}", font_micro, GRAY,
                  W - PAD - 120, H - PAD - 16)

    pygame.display.flip()

pygame.quit()
sys.exit()
