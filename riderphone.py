import pygame
import random
import sys

# ==========================================
# ИНИЦИАЛИЗАЦИЯ
# ==========================================
pygame.init()
pygame.mixer.init()

WIDTH = 1000
HEIGHT = 600
FPS = 60

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("RIDER: PYATIGORSK HUB EDITION")
clock = pygame.time.Clock()

# --- ЦВЕТА ---
BG_COLOR = (40, 40, 45)
TEXT_COLOR = (200, 200, 200)
ACCENT_COLOR = (255, 100, 100)
HUB_COLOR = (150, 150, 150)

BTN_NORMAL = (60, 60, 70)
BTN_HOVER = (80, 80, 90)
BTN_TEXT = (255, 255, 255)
BTN_ACTION = (255, 100, 100)
BTN_PRESSED = (200, 50, 50)

# --- ШРИФТЫ ---
font_big = pygame.font.Font(None, 140) 
font_medium = pygame.font.Font(None, 60)
font_small = pygame.font.Font(None, 32)

# --- СОСТОЯНИЯ ИГРЫ ---
INTRO = -1      
MENU_MAIN = 0
MENU_CAR = 1
MENU_SETTINGS = 2
GAME = 3
GAME_OVER = 4
PAUSED = 5      

state = INTRO   

# --- НАСТРОЙКИ ИГРОКА ---
time_of_day = 'night'       
difficulty = 'medium'       
selected_car_index = 0     

# Данные о машинах
cars_data = [
    [(255, 50, 50), (0, 0, 0), (255, 210, 40), 1.0],   
    [(50, 50, 255), (50, 50, 50), (255, 210, 40), 1.1], 
    [(255, 255, 0), (30, 30, 30), (255, 210, 40), 0.9]  
]

# --- МИР И ИГРОК ---
GROUND = 470
player = pygame.Rect(150, GROUND - 70, 90, 50)
velocity_y = 0
gravity = 0.8
jump_power = -16
on_ground = True
rotation = 0

base_speed = 7
current_speed = base_speed
score = 0
coins = 0
best_score = 0
nitro = 100

nitro_recharge_rate = 5.6 / FPS 

obstacles_rects = []
obstacles_types = []
coin_objects = []
nitro_objects = []

obstacle_timer = 0
coin_timer = 0
nitro_timer = 0

stars = []
for _ in range(80):
    stars.append((random.randint(0, WIDTH), random.randint(20, 300), random.randint(1, 3)))

# ==========================================
# МОБИЛЬНЫЕ КНОПКИ (UI)
# ==========================================
# Создаем объекты кнопок (прямоугольники)
btn_jump = pygame.Rect(WIDTH - 220, HEIGHT - 220, 180, 180)
btn_nitro = pygame.Rect(WIDTH - 220, HEIGHT - 420, 180, 180)
btn_pause = pygame.Rect(WIDTH - 80, 40, 60, 60) # Кнопка паузы в правом верхнем углу

# Флаг: держит ли игрок кнопку нитро/прыжка прямо сейчас?
is_nitro_active = False
is_jump_active = False

def check_touch(rect, pos):
    """Проверяет, касается ли позиция (палец) прямоугольника"""
    return rect.collidepoint(pos)

# ==========================================
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# ==========================================

def reset_game():
    global velocity_y, on_ground, rotation, current_speed, score, coins, nitro
    global obstacles_rects, obstacles_types, coin_objects, nitro_objects
    global obstacle_timer, coin_timer, nitro_timer, is_nitro_active, is_jump_active
    
    player.x = 150
    player.y = GROUND - 70
    velocity_y = 0
    on_ground = True
    rotation = 0
    
    current_speed = base_speed
    score = 0
    coins = 0
    nitro = 100
    
    obstacles_rects = []
    obstacles_types = []
    coin_objects = []
    nitro_objects = []
    
    obstacle_timer = 0
    coin_timer = 0
    nitro_timer = 0
    
    is_nitro_active = False
    is_jump_active = False

def draw_background_game():
    if time_of_day == 'day':
        screen.fill((135, 206, 235)) 
        pygame.draw.circle(screen, (255, 255, 0), (800, 100), 60)
        pygame.draw.rect(screen, (34, 139, 34), (0, GROUND, WIDTH, HEIGHT - GROUND))
    else:
        screen.fill((12, 15, 35))
        for x, y, size in stars:
            pygame.draw.circle(screen, (255, 255, 255), (x, y), size)
        pygame.draw.circle(screen, (240, 240, 210), (820, 100), 50)
        pygame.draw.rect(screen, (40, 40, 50), (0, GROUND, WIDTH, HEIGHT - GROUND))

    mountain_color = (100, 149, 237) if time_of_day == 'day' else (30, 35, 60)
    pygame.draw.polygon(screen, mountain_color, [
        (0, GROUND), (150, 330), (280, GROUND),
        (430, 300), (600, GROUND), (780, 320), (1000, GROUND)
    ])
    
    offset = int(score * 0.5) % 100
    for x in range(-100, WIDTH + 100, 100):
        pygame.draw.rect(screen, (255, 255, 255), (x - offset, GROUND + 70, 50, 6))

def draw_player():
    global selected_car_index
    
    idx = max(0, min(selected_car_index, len(cars_data) - 1))
    car = cars_data[idx]
    
    try:
        body_color = car
        wheel_color = car
        light_color = car
        
        if not isinstance(body_color, tuple) or len(body_color) != 3: body_color = (255, 0, 0)
        if not isinstance(wheel_color, tuple) or len(wheel_color) != 3: wheel_color = (0, 0, 0)
        if not isinstance(light_color, tuple) or len(light_color) != 3: light_color = (255, 210, 40)
    except:
        body_color = (255, 0, 0)
        wheel_color = (0, 0, 0)
        light_color = (255, 210, 40)
    
    bike = pygame.Surface((140, 100), pygame.SRCALPHA)
    pygame.draw.rect(bike, body_color, (40, 20, 60, 40))
    pygame.draw.circle(bike, light_color, (70, 25), 10)
    pygame.draw.circle(bike, wheel_color, (50, 70), 18)
    pygame.draw.circle(bike, wheel_color, (90, 70), 18)
    pygame.draw.circle(bike, (200, 200, 200), (50, 70), 8)
    pygame.draw.circle(bike, (200, 200, 200), (90, 70), 8)
    pygame.draw.rect(bike, (50, 50, 50), (55, 35, 30, 15))
    pygame.draw.line(bike, (50, 50, 50), (68, 20), (68, 10), 4)

    rotated = pygame.transform.rotate(bike, rotation)
    rect = rotated.get_rect(center=(player.centerx, player.centery))
    screen.blit(rotated, rect)

def create_obstacle():
    kind = random.randint(0, 2)
    x = WIDTH + 50
    
    if difficulty == 'easy':
        if kind == 0: rect = pygame.Rect(x, GROUND - 30, 40, 30)
        elif kind == 1: rect = pygame.Rect(x, GROUND - 20, 40, 20)
        else: rect = pygame.Rect(x, GROUND - 50, 25, 50)
    elif difficulty == 'medium':
        if kind == 0: rect = pygame.Rect(x, GROUND - 55, 50, 55)
        elif kind == 1: rect = pygame.Rect(x, GROUND - 40, 50, 40)
        else: rect = pygame.Rect(x, GROUND - 80, 35, 80)
    else: 
        if kind == 0: rect = pygame.Rect(x, GROUND - 70, 60, 70)
        elif kind == 1: rect = pygame.Rect(x, GROUND - 50, 60, 50)
        else: rect = pygame.Rect(x, GROUND - 100, 40, 100)
    
    obstacles_rects.append(rect)
    obstacles_types.append(kind)

def draw_obstacles():
    for i in range(len(obstacles_rects)):
        rect = obstacles_rects[i]
        kind = obstacles_types[i]
        
        if difficulty == 'easy': color = (100, 200, 100)
        elif difficulty == 'medium': color = (255, 140, 30)
        else: color = (220, 40, 50)
            
        if kind == 0:
            pygame.draw.rect(screen, color, rect)
        elif kind == 1:
            pygame.draw.polygon(screen, color, [(rect.left, rect.bottom), (rect.centerx, rect.top), (rect.right, rect.bottom)])
        else:
            pygame.draw.rect(screen, color, rect)

def create_coin():
    x = WIDTH + random.randint(50, 200)
    y = random.randint(GROUND - 250, GROUND - 100)
    coin_objects.append(pygame.Rect(x, y, 24, 24))

def draw_coins():
    for coin in coin_objects:
        pygame.draw.circle(screen, (255, 210, 40), coin.center, 12)
        pygame.draw.circle(screen, (255, 140, 30), coin.center, 7, 2)

def create_nitro():
    x = WIDTH + random.randint(100, 500)
    nitro_objects.append(pygame.Rect(x, GROUND - 140, 30, 30))

def draw_nitro():
    for obj in nitro_objects:
        pygame.draw.circle(screen, (40, 120, 255), obj.center, 15)
        pygame.draw.line(screen, (255, 255, 255), (obj.centerx, obj.top + 6), (obj.centerx, obj.bottom - 6), 4)

def draw_hud():
    score_text = font_small.render("SCORE: " + str(score // 10), True, (255, 255, 255))
    screen.blit(score_text, (20, 20))
    coin_text = font_small.render("COINS: " + str(coins), True, (255, 210, 40))
    screen.blit(coin_text, (20, 55))
    
    # Рисуем рамку нитро
    pygame.draw.rect(screen, (0, 0, 0), (20, 95, 220, 25))
    bar_color = (255, 255, 255) if time_of_day == 'day' else (40, 120, 255)
    fill_width = int((nitro / 100.0) * 220)
    pygame.draw.rect(screen, bar_color, (20, 95, fill_width, 25))
    
    nitro_text = font_small.render("NITRO", True, (255, 255, 255))
    screen.blit(nitro_text, (250, 90))

# ==========================================
# ОТРИСОВКА МОБИЛЬНЫХ КНОПОК
# ==========================================

def draw_mobile_controls():
    """Рисует кнопки Прыжка, Нитро и Пауза"""
    
    # Кнопка Прыжка
    jump_color = BTN_PRESSED if is_jump_active else BTN_NORMAL
    pygame.draw.circle(screen, jump_color, btn_jump.center, 85)
    pygame.draw.circle(screen, (255, 255, 255), btn_jump.center, 85, 4)
    
    pygame.draw.polygon(screen, (255, 255, 255), [
        (btn_jump.centerx, btn_jump.centery - 30),
        (btn_jump.centerx - 20, btn_jump.centery + 10),
        (btn_jump.centerx + 20, btn_jump.centery + 10)
    ])

    # Кнопка Нитро
    nitro_color = BTN_PRESSED if is_nitro_active else BTN_NORMAL
    pygame.draw.circle(screen, nitro_color, btn_nitro.center, 85)
    pygame.draw.circle(screen, (255, 255, 255), btn_nitro.center, 85, 4)
    
    pygame.draw.polygon(screen, (255, 210, 40), [
        (btn_nitro.centerx - 20, btn_nitro.centery - 30),
        (btn_nitro.centerx + 20, btn_nitro.centery - 10),
        (btn_nitro.centerx - 20, btn_nitro.centery + 10),
        (btn_nitro.centerx + 20, btn_nitro.centery + 30)
    ])

    # Кнопка Пауза (квадрат с двумя полосками)
    pygame.draw.rect(screen, BTN_NORMAL, btn_pause, border_radius=10)
    pygame.draw.rect(screen, (255, 255, 255), btn_pause, 2, border_radius=10)
    
    # Рисуем "паузу" внутри
    bar_w = 12
    bar_h = 24
    left_gap = 10
    right_gap = 10
    
    # Левая полоска
    pygame.draw.rect(screen, (255, 255, 255), 
                     (btn_pause.left + left_gap, btn_pause.top + 18, bar_w, bar_h))
    # Правая полоска
    pygame.draw.rect(screen, (255, 255, 255), 
                     (btn_pause.right - right_gap - bar_w, btn_pause.top + 18, bar_w, bar_h))

# ==========================================
# ФУНКЦИИ ОТРИСОВКИ МЕНЮ
# ==========================================

def draw_menu_main():
    title = font_big.render("RIDER", True, ACCENT_COLOR)
    subtitle = font_medium.render("MOBILE EDITION", True, HUB_COLOR)
    
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 100))
    screen.blit(subtitle, (WIDTH // 2 - subtitle.get_width() // 2, 190))
    
    btn_w, btn_h = 300, 60
    start_y = 280
    gap = 20
    
    buttons = [
        ("ИГРАТЬ", MENU_MAIN), 
        ("ВЫБОР МАШИНЫ", MENU_CAR),
        ("НАСТРОЙКИ", MENU_SETTINGS)
    ]
    
    mouse_pos = pygame.mouse.get_pos()
    
    for i, (text, target_state) in enumerate(buttons):
        y = start_y + (btn_h + gap) * i
        rect = pygame.Rect(WIDTH // 2 - btn_w // 2, y, btn_w, btn_h)
        
        is_hover = rect.collidepoint(mouse_pos)
        color = BTN_HOVER if is_hover else BTN_NORMAL
        
        pygame.draw.rect(screen, color, rect, border_radius=10)
        pygame.draw.rect(screen, (100, 100, 100), rect, 2, border_radius=10)
        
        txt_surf = font_medium.render(text, True, BTN_TEXT)
        txt_rect = txt_surf.get_rect(center=rect.center)
        screen.blit(txt_surf, txt_rect)

def draw_menu_car():
    title = font_medium.render("ВЫБОР МАШИНЫ", True, TEXT_COLOR)
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 50))
    
    car_w, car_h = 200, 100
    start_x = (WIDTH - (3 * car_w) - (2 * 40)) // 2
    start_y = 150
    
    mouse_pos = pygame.mouse.get_pos()
    
    for i in range(3):
        x = start_x + (car_w + 40) * i
        y = start_y
        rect = pygame.Rect(x, y, car_w, car_h)
        
        color_frame = (255, 215, 0) if i == selected_car_index else (100, 100, 100)
        pygame.draw.rect(screen, color_frame, rect, 4, border_radius=10)
        
        try:
            car_data = cars_data[i]
            body_color = car_data
            wheel_color = car_data
            if not isinstance(body_color, tuple) or len(body_color) != 3: body_color = (255, 0, 0)
            if not isinstance(wheel_color, tuple) or len(wheel_color) != 3: wheel_color = (0, 0, 0)
        except:
            body_color = (255, 0, 0)
            wheel_color = (0, 0, 0)
        
        pygame.draw.rect(screen, body_color, (x + 20, y + 30, 160, 40))
        pygame.draw.circle(screen, wheel_color, (x + 40, y + 70), 15)
        pygame.draw.circle(screen, wheel_color, (x + 140, y + 70), 15)
        
        name = ["СПОРТКАР", "ГОНОЧНЫЙ", "ГОРОДСКОЙ"][i]
        name_surf = font_small.render(name, True, TEXT_COLOR)
        screen.blit(name_surf, (x + car_w // 2 - name_surf.get_width() // 2, y + 85))

    back_rect = pygame.Rect(20, HEIGHT - 60, 150, 40)
    pygame.draw.rect(screen, BTN_NORMAL, back_rect, border_radius=5)
    back_txt = font_small.render("НАЗАД", True, BTN_TEXT)
    screen.blit(back_txt, (back_rect.centerx - back_txt.get_width()//2, back_rect.centery - back_txt.get_height()//2))

def draw_menu_settings():
    title = font_medium.render("НАСТРОЙКИ", True, TEXT_COLOR)
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 50))
    
    mouse_pos = pygame.mouse.get_pos()
    
    time_txt = font_small.render("ВРЕМЯ СУТОК:", True, TEXT_COLOR)
    screen.blit(time_txt, (100, 150))
    
    t_rect_day = pygame.Rect(100, 190, 120, 40)
    t_rect_night = pygame.Rect(240, 190, 120, 40)
    
    pygame.draw.rect(screen, BTN_NORMAL, t_rect_day, border_radius=5)
    pygame.draw.rect(screen, BTN_NORMAL, t_rect_night, border_radius=5)
    
    day_txt = font_small.render("ДЕНЬ", True, BTN_TEXT)
    night_txt = font_small.render("НОЧЬ", True, BTN_TEXT)
    screen.blit(day_txt, (t_rect_day.centerx - day_txt.get_width()//2, t_rect_day.centery - day_txt.get_height()//2))
    screen.blit(night_txt, (t_rect_night.centerx - night_txt.get_width()//2, t_rect_night.centery - night_txt.get_height()//2))
    
    if time_of_day == 'day':
        pygame.draw.rect(screen, (255, 215, 0), t_rect_day, 3, border_radius=5)
    else:
        pygame.draw.rect(screen, (255, 215, 0), t_rect_night, 3, border_radius=5)

    diff_txt = font_small.render("СЛОЖНОСТЬ:", True, TEXT_COLOR)
    screen.blit(diff_txt, (100, 260))
    
    d_rect_easy = pygame.Rect(100, 300, 120, 40)
    d_rect_med = pygame.Rect(240, 300, 120, 40)
    d_rect_hard = pygame.Rect(380, 300, 120, 40)
    
    pygame.draw.rect(screen, BTN_NORMAL, d_rect_easy, border_radius=5)
    pygame.draw.rect(screen, BTN_NORMAL, d_rect_med, border_radius=5)
    pygame.draw.rect(screen, BTN_NORMAL, d_rect_hard, border_radius=5)
    
    e_txt = font_small.render("ЛЕГКО", True, BTN_TEXT)
    m_txt = font_small.render("СРЕДНЕ", True, BTN_TEXT)
    h_txt = font_small.render("СЛОЖНО", True, BTN_TEXT)
    
    screen.blit(e_txt, (d_rect_easy.centerx - e_txt.get_width()//2, d_rect_easy.centery - e_txt.get_height()//2))
    screen.blit(m_txt, (d_rect_med.centerx - m_txt.get_width()//2, d_rect_med.centery - m_txt.get_height()//2))
    screen.blit(h_txt, (d_rect_hard.centerx - h_txt.get_width()//2, d_rect_hard.centery - h_txt.get_height()//2))
    
    if difficulty == 'easy': pygame.draw.rect(screen, (255, 215, 0), d_rect_easy, 3, border_radius=5)
    elif difficulty == 'medium': pygame.draw.rect(screen, (255, 215, 0), d_rect_med, 3, border_radius=5)
    else: pygame.draw.rect(screen, (255, 215, 0), d_rect_hard, 3, border_radius=5)

    back_rect = pygame.Rect(20, HEIGHT - 60, 150, 40)
    pygame.draw.rect(screen, BTN_NORMAL, back_rect, border_radius=5)
    back_txt = font_small.render("НАЗАД", True, BTN_TEXT)
    screen.blit(back_txt, (back_rect.centerx - back_txt.get_width()//2, back_rect.centery - back_txt.get_height()//2))

def draw_game_over():
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    screen.blit(overlay, (0, 0))
    
    title = font_big.render("GAME OVER", True, ACCENT_COLOR)
    final_score = font_medium.render(f"SCORE: {score // 10}", True, TEXT_COLOR)
    best = font_medium.render(f"BEST: {best_score // 10}", True, HUB_COLOR)
    restart = font_medium.render("НАЖМИ НА ЭКРАН", True, BTN_TEXT)
    
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 150))
    screen.blit(final_score, (WIDTH // 2 - final_score.get_width() // 2, 240))
    screen.blit(best, (WIDTH // 2 - best.get_width() // 2, 300))
    screen.blit(restart, (WIDTH // 2 - restart.get_width() // 2, 400))

def draw_pause_menu():
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 160))
    screen.blit(overlay, (0, 0))
    
    title = font_big.render("ПАУЗА", True, ACCENT_COLOR)
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 150))
    
    btn_w, btn_h = 300, 60
    start_y = 280
    gap = 30
    
    buttons = [
        ("ПРОДОЛЖИТЬ", "continue"),
        ("ВЫЙТИ В МЕНЮ", "menu")
    ]
    
    mouse_pos = pygame.mouse.get_pos()
    
    for i, (text, action) in enumerate(buttons):
        y = start_y + (btn_h + gap) * i
        rect = pygame.Rect(WIDTH // 2 - btn_w // 2, y, btn_w, btn_h)
        
        is_hover = rect.collidepoint(mouse_pos)
        color = BTN_HOVER if is_hover else BTN_NORMAL
        
        if action == "menu":
            color = BTN_ACTION if is_hover else (150, 50, 50)
        
        pygame.draw.rect(screen, color, rect, border_radius=10)
        pygame.draw.rect(screen, (100, 100, 100), rect, 2, border_radius=10)
        
        txt_surf = font_medium.render(text, True, BTN_TEXT)
        txt_rect = txt_surf.get_rect(center=rect.center)
        screen.blit(txt_surf, txt_rect)

# ==========================================
# ГЛАВНЫЙ ЦИКЛ
# ==========================================
running = True

intro_stage = 0 
stage_timer = 0
alpha_title = 0
alpha_hub = 0

while running:
    clock.tick(FPS)
    current_time = pygame.time.get_ticks()
    dt = clock.get_time() 
    
    mouse_clicked = False
    mouse_pos = pygame.mouse.get_pos()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mouse_clicked = True
            
            # Логика нажатия кнопок
            if state == GAME:
                # Проверка кнопки Прыжка
                if check_touch(btn_jump, mouse_pos):
                    is_jump_active = True
                # Проверка кнопки Нитро
                if check_touch(btn_nitro, mouse_pos):
                    is_nitro_active = True
                # Проверка кнопки Пауза
                if check_touch(btn_pause, mouse_pos):
                    state = PAUSED
                    
            elif state == PAUSED:
                btn_w, btn_h = 300, 60
                start_y = 280
                gap = 30
                buttons = [("ПРОДОЛЖИТЬ", "continue"), ("ВЫЙТИ В МЕНЮ", "menu")]
                for i, (text, action) in enumerate(buttons):
                    y = start_y + (btn_h + gap) * i
                    rect = pygame.Rect(WIDTH // 2 - btn_w // 2, y, btn_w, btn_h)
                    if rect.collidepoint(mouse_pos):
                        if action == "continue": state = GAME
                        elif action == "menu": 
                            state = MENU_MAIN
                            reset_game()

        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            # Отпускание кнопки
            if state == GAME:
                is_jump_active = False
                is_nitro_active = False

        # Обработка клавиш (только для меню и паузы, для игры используем кнопки)
        if event.type == pygame.KEYDOWN:
            if state == INTRO:
                state = MENU_MAIN
            elif state == MENU_MAIN and event.key == pygame.K_SPACE:
                state = GAME
                reset_game()
            elif state == GAME_OVER and event.key == pygame.K_SPACE:
                state = GAME
                reset_game()
            elif state == PAUSED and event.key == pygame.K_SPACE:
                state = GAME

    # --- ЛОГИКА И ОБРАБОТКА КЛИКОВ ---
    
    if state == INTRO:
        if intro_stage == 0:
            alpha_title += 8
            if alpha_title >= 255: alpha_title = 255; intro_stage = 1; stage_timer = 0
        elif intro_stage == 1:
            stage_timer += dt
            if stage_timer >= 800:
                alpha_hub += 8
                if alpha_hub >= 255: alpha_hub = 255; intro_stage = 2; stage_timer = 0
        elif intro_stage == 2:
            stage_timer += dt
            if stage_timer >= 2000: intro_stage = 3; stage_timer = 0
        elif intro_stage == 3:
            alpha_title -= 8
            alpha_hub -= 8
            if alpha_title <= 0: alpha_title = 0; alpha_hub = 0; state = MENU_MAIN

    elif state == MENU_MAIN:
        btn_w, btn_h = 300, 60
        start_y = 280
        gap = 20
        buttons = [("ИГРАТЬ", MENU_MAIN), ("ВЫБОР МАШИНЫ", MENU_CAR), ("НАСТРОЙКИ", MENU_SETTINGS)]
        
        for i, (text, target_state) in enumerate(buttons):
            y = start_y + (btn_h + gap) * i
            rect = pygame.Rect(WIDTH // 2 - btn_w // 2, y, btn_w, btn_h)
            
            if mouse_clicked and rect.collidepoint(mouse_pos):
                if text == "ИГРАТЬ":
                    state = GAME
                    reset_game()
                else:
                    state = target_state

    elif state == MENU_CAR:
        car_w, car_h = 200, 100
        start_x = (WIDTH - (3 * car_w) - (2 * 40)) // 2
        start_y = 150
        
        for i in range(3):
            x = start_x + (car_w + 40) * i
            y = start_y
            rect = pygame.Rect(x, y, car_w, car_h)
            
            if mouse_clicked and rect.collidepoint(mouse_pos):
                selected_car_index = i
        
        back_rect = pygame.Rect(20, HEIGHT - 60, 150, 40)
        if mouse_clicked and back_rect.collidepoint(mouse_pos):
            state = MENU_MAIN

    elif state == MENU_SETTINGS:
        t_rect_day = pygame.Rect(100, 190, 120, 40)
        t_rect_night = pygame.Rect(240, 190, 120, 40)
        
        if mouse_clicked and t_rect_day.collidepoint(mouse_pos):
            time_of_day = 'day'
        if mouse_clicked and t_rect_night.collidepoint(mouse_pos):
            time_of_day = 'night'
            
        d_rect_easy = pygame.Rect(100, 300, 120, 40)
        d_rect_med = pygame.Rect(240, 300, 120, 40)
        d_rect_hard = pygame.Rect(380, 300, 120, 40)
        
        if mouse_clicked and d_rect_easy.collidepoint(mouse_pos):
            difficulty = 'easy'
        if mouse_clicked and d_rect_med.collidepoint(mouse_pos):
            difficulty = 'medium'
        if mouse_clicked and d_rect_hard.collidepoint(mouse_pos):
            difficulty = 'hard'
            
        back_rect = pygame.Rect(20, HEIGHT - 60, 150, 40)
        if mouse_clicked and back_rect.collidepoint(mouse_pos):
            state = MENU_MAIN

    elif state == GAME:
        # --- ЛОГИКА НИТРО (МОБИЛЬНАЯ) ---
        if is_nitro_active and nitro > 0:
            current_speed = base_speed * 1.5
            nitro -= 1.5 
        else:
            if current_speed > base_speed:
                current_speed -= 0.2
            else:
                current_speed = base_speed
            
            if nitro < 100 and not is_nitro_active:
                nitro += nitro_recharge_rate
        
        if nitro > 100: nitro = 100
        if nitro < 0: nitro = 0
        
        # --- ФИЗИКА ПРЫЖКА (МОБИЛЬНАЯ) ---
        if is_jump_active and on_ground:
            velocity_y = jump_power
            on_ground = False
            is_jump_active = False # Сбрасываем, чтобы прыжок был одиночным

        if not on_ground:
            velocity_y += gravity
            player.y += velocity_y
            if velocity_y > 0: rotation += 5
            else: rotation -= 5
            if rotation > 45: rotation = 45
            if rotation < -45: rotation = -45

        if player.bottom >= GROUND:
            player.bottom = GROUND
            on_ground = True
            velocity_y = 0
            rotation = 0
        
        # --- ГЕНЕРАЦИЯ ПРЕПЯТСТВИЙ ---
        spawn_rate = 90
        if difficulty == 'easy': spawn_rate = 120
        elif difficulty == 'hard': spawn_rate = 60
        
        obstacle_timer += 1
        if obstacle_timer > spawn_rate:
            create_obstacle()
            obstacle_timer = 0
        
        coin_timer += 1
        if coin_timer > 120:
            create_coin()
            coin_timer = 0
            
        nitro_timer += 1
        if nitro_timer > 600:
            create_nitro()
            nitro_timer = 0

        # --- ДВИЖЕНИЕ МИРА ---
        for rect in obstacles_rects: rect.x -= int(current_speed)
        for coin in coin_objects: coin.x -= int(current_speed)
        for obj in nitro_objects: obj.x -= int(current_speed)

        # --- ПРОВЕРКА СТОЛКНОВЕНИЙ ---
        game_over_flag = False
        for rect in obstacles_rects:
            if player.colliderect(rect):
                game_over_flag = True
                break
        
        for coin in coin_objects[:]:
            if player.colliderect(coin):
                coins += 1
                coin_objects.remove(coin)
        
        for obj in nitro_objects[:]:
            if player.colliderect(obj):
                nitro = min(100, nitro + 20)
                nitro_objects.remove(obj)

        # --- ОЧИСТКА УШЕДШИХ ОБЪЕКТОВ ---
        new_rects = []
        new_types = []
        for r, t in zip(obstacles_rects, obstacles_types):
            if r.right > -100:
                new_rects.append(r)
                new_types.append(t)
        obstacles_rects = new_rects
        obstacles_types = new_types

        coin_objects = [c for c in coin_objects if c.right > -100]
        nitro_objects = [n for n in nitro_objects if n.right > -100]

        score += int(current_speed)
        if score // 10 > best_score // 10:
            best_score = score

        if game_over_flag:
            state = GAME_OVER

    # --- ОТРИСОВКА ---
    if state == INTRO:
        screen.fill(BG_COLOR)
        # Основной заголовок
        title_surf = font_big.render("RIDER", True, ACCENT_COLOR)
        title_surf.set_alpha(alpha_title)
        title_rect = title_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 40))
        screen.blit(title_surf, title_rect)
        
        # Надпись PYATIGORSK HUB
        hub_surf = font_medium.render("PYATIGORSK HUB", True, HUB_COLOR)
        hub_surf.set_alpha(alpha_hub)
        hub_rect = hub_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 60))
        screen.blit(hub_surf, hub_rect)

    elif state == MENU_MAIN:
        screen.fill(BG_COLOR)
        draw_menu_main()
        
    elif state == MENU_CAR:
        screen.fill(BG_COLOR)
        draw_menu_car()
        
    elif state == MENU_SETTINGS:
        screen.fill(BG_COLOR)
        draw_menu_settings()
        
    elif state == GAME:
        draw_background_game()
        draw_obstacles()
        draw_coins()
        draw_nitro()
        draw_player()
        draw_hud()
        draw_mobile_controls() # Рисуем кнопки поверх всего
        
    elif state == GAME_OVER:
        draw_background_game()
        draw_obstacles()
        draw_coins()
        draw_nitro()
        draw_player()
        draw_hud()
        draw_game_over()
        
    elif state == PAUSED:
        # При паузе мы рисуем фон и объекты, но они затемнены оверлеем в draw_pause_menu
        draw_background_game()
        draw_obstacles()
        draw_coins()
        draw_nitro()
        draw_player()
        draw_hud()
        draw_mobile_controls() # Кнопки тоже рисуем, но они неактивны
        draw_pause_menu()

    pygame.display.flip()

pygame.quit()
sys.exit()
