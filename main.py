import pygame
import sys
import random
from units import Unit, UNIT_STATS
from simulation import BattleSimulation

# Setup Lingkungan
WIDTH, HEIGHT = 1000, 600
pygame.init()
pygame.mixer.init() 
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Total Command - Tactical War")

try:
    pygame.mixer.music.load("background.mp3")
    pygame.mixer.music.set_volume(0.3) 
    pygame.mixer.music.play(-1) 
except: pass

victory_sound, gameover_sound = None, None
try:
    victory_sound = pygame.mixer.Sound("victory.mp3")
    gameover_sound = pygame.mixer.Sound("gameover.mp3")
    if victory_sound: victory_sound.set_volume(0.6)
    if gameover_sound: gameover_sound.set_volume(0.6)
except: pass

font_title = pygame.font.SysFont("Impact", 64)
font_big = pygame.font.SysFont("Impact", 36)
font_med = pygame.font.SysFont("Arial", 20, bold=True)
font_sml = pygame.font.SysFont("Arial", 14)
clock = pygame.time.Clock()

class Button:
    def __init__(self, x, y, w, h, text, color, hover_color):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.color, self.hover_color = color, hover_color

    def draw(self, surface, mouse_pos):
        color = self.hover_color if self.rect.collidepoint(mouse_pos) else self.color
        pygame.draw.rect(surface, color, self.rect, border_radius=8)
        pygame.draw.rect(surface, (255,255,255), self.rect, 2, border_radius=8)
        txt_surf = font_med.render(self.text, True, (255,255,255))
        surface.blit(txt_surf, txt_surf.get_rect(center=self.rect.center))

    def is_clicked(self, mouse_pos, mouse_click):
        return self.rect.collidepoint(mouse_pos) and mouse_click

def draw_text(font, txt, x, y, color=(255,255,255)):
    screen.blit(font.render(txt, True, color), (x, y))

def draw_castle(screen, x, y, base_color, flag_color, hp, max_hp):
    pygame.draw.rect(screen, base_color, (x, y, 160, 150))
    pygame.draw.rect(screen, (max(0, base_color[0]-30), max(0, base_color[1]-30), max(0, base_color[2]-30)), (x-10, y+130, 180, 20))
    for i in range(5): pygame.draw.rect(screen, base_color, (x + (i*35), y - 25, 20, 25))
    pygame.draw.rect(screen, (60, 40, 20), (x + 50, y + 70, 60, 80), border_radius=25)
    pygame.draw.rect(screen, (40, 20, 10), (x + 50, y + 70, 60, 80), 3, border_radius=25)
    pygame.draw.rect(screen, (30, 30, 30), (x + 30, y + 30, 10, 30))
    pygame.draw.rect(screen, (30, 30, 30), (x + 120, y + 30, 10, 30))
    pygame.draw.line(screen, (200, 200, 200), (x + 80, y - 50), (x + 80, y), 3) 
    pygame.draw.polygon(screen, flag_color, [(x + 80, y - 50), (x + 130, y - 35), (x + 80, y - 20)])
    
    # HP Bar Markas
    pygame.draw.rect(screen, (255,0,0), (x, y - 60, 160, 10))
    pygame.draw.rect(screen, (0,255,0), (x, y - 60, 160 * (max(0, hp)/max_hp), 10))

def draw_environment(cam_x, cam_y, sim):
    screen.fill((135, 206, 235)) 
    pygame.draw.circle(screen, (255, 223, 0), (WIDTH - 150, 100 - cam_y), 50)

    for i in range(5):
        cx = (i * 500 + 100) - (cam_x * 0.1)
        pygame.draw.ellipse(screen, (255, 255, 255), (cx, 80 + (i%2)*30 - cam_y, 120, 50))

    for i in range(6):
        gx = (i * 500) - (cam_x * 0.2)
        pygame.draw.polygon(screen, (90, 110, 120), [(gx, 350-cam_y), (gx+250, 120-cam_y), (gx+500, 350-cam_y)])

    pygame.draw.rect(screen, (50, 150, 60), (0, 350-cam_y, WIDTH, HEIGHT))
    pygame.draw.rect(screen, (34, 139, 34), (0, 350-cam_y, WIDTH, 15)) 
    
    px = 50 - cam_x
    draw_castle(screen, px, 200 - cam_y, (140, 140, 140), (0, 100, 255), sim.player_base_hp, sim.max_base_hp)
    
    ex = sim.world_width - 210 - cam_x
    draw_castle(screen, ex, 200 - cam_y, (110, 110, 110), (255, 50, 50), sim.enemy_base_hp, sim.max_base_hp)

    for mx, my in [sim.mine_p_pos, sim.mine_e_pos]:
        smx = mx - cam_x
        if -100 < smx < WIDTH + 100:
            pygame.draw.ellipse(screen, (80, 80, 80), (smx-60, my-20-cam_y, 120, 40))
            pygame.draw.circle(screen, (255, 215, 0), (smx-15, my-10-cam_y), 15)
            pygame.draw.circle(screen, (218, 165, 32), (smx+15, my-5-cam_y), 12)

sim = BattleSimulation("MEDIUM")
game_state = "MENU"
camera_x = 0
error_msg = ""
error_timer = 0
index_idx = 0  
unit_names = list(UNIT_STATS.keys())
battle_result = ""
sound_played = False 

btn_play = Button(WIDTH//2 - 100, 270, 200, 50, "START BATTLE", (0, 150, 200), (0, 200, 255))
btn_index = Button(WIDTH//2 - 100, 340, 200, 50, "UNIT INDEX", (138, 43, 226), (180, 80, 255))
btn_exit = Button(WIDTH//2 - 100, 410, 200, 50, "EXIT", (200, 50, 50), (255, 100, 100))

btn_easy = Button(WIDTH//2 - 100, 200, 200, 50, "EASY", (50, 200, 50), (100, 255, 100))
btn_med = Button(WIDTH//2 - 100, 270, 200, 50, "MEDIUM", (200, 150, 0), (255, 200, 0))
btn_hard = Button(WIDTH//2 - 100, 340, 200, 50, "HARD", (200, 50, 50), (255, 100, 100))
btn_back_diff = Button(WIDTH//2 - 100, 410, 200, 50, "BACK", (100, 100, 100), (150, 150, 150))

btn_resume = Button(WIDTH//2 - 100, 250, 200, 50, "RESUME", (0, 150, 100), (0, 200, 150))
btn_restart = Button(WIDTH//2 - 100, 320, 200, 50, "RESTART", (200, 150, 0), (255, 200, 0))
btn_menu = Button(WIDTH//2 - 100, 390, 200, 50, "MAIN MENU", (100, 100, 100), (150, 150, 150))
btn_pause_ui = Button(WIDTH - 70, 20, 50, 40, "||", (200, 50, 50), (255, 100, 100)) 

btn_attack = Button(WIDTH - 230, HEIGHT - 90, 90, 40, "ATTACK", (200, 50, 50), (255, 100, 100))
btn_defend = Button(WIDTH - 120, HEIGHT - 90, 90, 40, "DEFEND", (50, 100, 200), (100, 150, 255))

btn_next = Button(WIDTH//2 + 100, 450, 120, 40, "NEXT >>", (50, 50, 50), (100, 100, 100))
btn_prev = Button(WIDTH//2 - 220, 450, 120, 40, "<< PREV", (50, 50, 50), (100, 100, 100))
btn_back = Button(WIDTH//2 - 60, 520, 120, 40, "BACK", (200, 50, 50), (255, 100, 100))

cards = [pygame.Rect(160 + (i * 85), HEIGHT - 95, 75, 85) for i in range(len(unit_names))]

def restart_game(difficulty):
    global sim, camera_x, game_state, sound_played
    sim = BattleSimulation(difficulty)
    camera_x = 0
    game_state = "PLAY"
    sound_played = False
    pygame.mixer.music.play(-1)

while True:
    mx, my = pygame.mouse.get_pos()
    mouse_clicked = False

    for event in pygame.event.get():
        if event.type == pygame.QUIT: sys.exit()
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1: mouse_clicked = True
        if event.type == pygame.KEYDOWN and game_state == "PLAY":
            if event.key == pygame.K_p or event.key == pygame.K_ESCAPE: game_state = "PAUSE"

    if game_state == "MENU":
        screen.fill((20, 20, 30))
        draw_text(font_title, "TOTAL COMMAND", WIDTH//2 - 200, 100, (255, 215, 0))
        btn_play.draw(screen, (mx, my)); btn_index.draw(screen, (mx, my)); btn_exit.draw(screen, (mx, my))

        if btn_play.is_clicked((mx, my), mouse_clicked): game_state = "DIFFICULTY"
        if btn_index.is_clicked((mx, my), mouse_clicked): game_state = "INDEX"
        if btn_exit.is_clicked((mx, my), mouse_clicked): sys.exit()

    elif game_state == "DIFFICULTY":
        screen.fill((20, 20, 30))
        draw_text(font_big, "SELECT DIFFICULTY", WIDTH//2 - 130, 100, (255,215,0))
        btn_easy.draw(screen, (mx, my)); btn_med.draw(screen, (mx, my)); btn_hard.draw(screen, (mx, my)); btn_back_diff.draw(screen, (mx, my))

        if btn_easy.is_clicked((mx, my), mouse_clicked): restart_game("EASY")
        if btn_med.is_clicked((mx, my), mouse_clicked): restart_game("MEDIUM")
        if btn_hard.is_clicked((mx, my), mouse_clicked): restart_game("HARD")
        if btn_back_diff.is_clicked((mx, my), mouse_clicked): game_state = "MENU"

    # --- UI INDEX ---
    elif game_state == "INDEX":
        screen.fill((30, 40, 50))
        draw_text(font_big, "UNIT INDEX", WIDTH//2 - 80, 50, (255,215,0))
        
        name = unit_names[index_idx]
        stats = UNIT_STATS[name]
        
        pygame.draw.rect(screen, (50, 60, 70), (WIDTH//2 - 250, 120, 500, 300), border_radius=10)
        draw_text(font_title, name.upper(), WIDTH//2 - 100, 140, (0, 255, 150))
        
        draw_text(font_med, f"Health Points (HP) : {stats['hp']}", WIDTH//2 - 200, 220)
        draw_text(font_med, f"Attack Damage      : {stats['atk']}", WIDTH//2 - 200, 250)
        draw_text(font_med, f"Attack Speed       : {stats['aspd']} ms", WIDTH//2 - 200, 280)
        draw_text(font_med, f"Movement Speed     : {stats['spd']}", WIDTH//2 - 200, 310)
        draw_text(font_med, f"Gold Cost          : {stats['cost']} Gold", WIDTH//2 - 200, 340, (255,215,0))
        draw_text(font_sml, f'"{stats["desc"]}"', WIDTH//2 - 200, 380, (200,200,200))

        pedestal_x, pedestal_y = WIDTH//2 + 100, 250
        pygame.draw.ellipse(screen, (30, 40, 50), (pedestal_x - 30, pedestal_y + 10, 60, 20)) 
        
        dummy_unit = Unit(pedestal_x, pedestal_y, name, "P")
        dummy_unit.draw(screen, 0, 0) # Animasi otomatis jalan

        btn_next.draw(screen, (mx, my)); btn_prev.draw(screen, (mx, my)); btn_back.draw(screen, (mx, my))
        if btn_next.is_clicked((mx, my), mouse_clicked): index_idx = (index_idx + 1) % len(unit_names)
        if btn_prev.is_clicked((mx, my), mouse_clicked): index_idx = (index_idx - 1) % len(unit_names)
        if btn_back.is_clicked((mx, my), mouse_clicked): game_state = "MENU"

    elif game_state == "PLAY":
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]: camera_x -= 15
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]: camera_x += 15
        camera_x = max(0, min(camera_x, sim.world_width - WIDTH))

        # --- EFEK CAMERA SHAKE ---
        shake_y = random.randint(-5, 5) if sim.screen_shake > 0 else 0

        draw_environment(camera_x, shake_y, sim)
        sim.update()
        
        if sim.enemy_base_hp <= 0 or sim.player_base_hp <= 0:
            battle_result = "VICTORY!" if sim.enemy_base_hp <= 0 else "DEFEAT!"
            game_state = "GAMEOVER"
            if not sound_played:
                pygame.mixer.music.stop()
                if battle_result == "VICTORY!" and victory_sound: victory_sound.play()
                elif gameover_sound: gameover_sound.play()
                sound_played = True

        player_units = 0
        for u in sim.units:
            if u.alive: 
                u.draw(screen, camera_x, shake_y)
                if u.team == "P": player_units += 1
        sim.units = [u for u in sim.units if u.alive]

        # --- EFEK PARTIKEL & TEKS ---
        for p in sim.death_particles: p.draw(screen, camera_x, shake_y)
        for t in sim.floating_texts: draw_text(font_sml, t.text, t.x - camera_x, t.y - shake_y, t.color)

        pygame.draw.rect(screen, (30, 35, 40), (0, HEIGHT-110, WIDTH, 110))
        pygame.draw.line(screen, (255, 215, 0), (0, HEIGHT-110), (WIDTH, HEIGHT-110), 3)
        draw_text(font_big, f"GOLD: {int(sim.gold)}", 20, HEIGHT-100, (255,215,0))
        draw_text(font_med, f"Units: {player_units}/50", 20, HEIGHT-50, (200,200,200))

        stance_color = (255, 100, 100) if sim.player_stance == "ATTACK" else (100, 150, 255)
        draw_text(font_med, f"STANCE: {sim.player_stance}", WIDTH - 230, HEIGHT - 140, stance_color)
        btn_attack.draw(screen, (mx, my)); btn_defend.draw(screen, (mx, my))

        if btn_attack.is_clicked((mx, my), mouse_clicked): sim.player_stance = "ATTACK"
        if btn_defend.is_clicked((mx, my), mouse_clicked): sim.player_stance = "DEFEND"
        
        btn_pause_ui.draw(screen, (mx, my))
        if btn_pause_ui.is_clicked((mx, my), mouse_clicked): game_state = "PAUSE"

        for i, card in enumerate(cards):
            name = unit_names[i]
            cost = UNIT_STATS[name]["cost"]
            card_color = (60, 70, 80) if card.collidepoint((mx, my)) else (40, 50, 60)
            pygame.draw.rect(screen, card_color, card, border_radius=8)
            pygame.draw.rect(screen, (100, 100, 100), card, 2, border_radius=8)
            
            draw_text(font_med, name, card.x + 5, card.y + 10, (255,255,255))
            draw_text(font_sml, f"${cost}", card.x + 5, card.y + 35, (0, 255, 100) if sim.gold >= cost else (255, 100, 100))
            draw_text(font_sml, f"[{i+1}]", card.x + 5, card.y + 60, (150,150,150))

            if (card.collidepoint((mx, my)) and mouse_clicked) or (keys[pygame.K_1 + i] and not mouse_clicked):
                if player_units >= 50: error_msg = "UNIT LIMIT REACHED!"; error_timer = 60
                elif sim.gold >= cost:
                    sim.units.append(Unit(150, random.randint(350, 500), name, "P"))
                    sim.gold -= cost
                    mouse_clicked = False 
                else: error_msg = "NOT ENOUGH GOLD!"; error_timer = 40

        if error_timer > 0:
            draw_text(font_big, error_msg, WIDTH//2 - 200, 100, (255, 50, 50))
            error_timer -= 1

    elif game_state == "PAUSE":
        overlay = pygame.Surface((WIDTH, HEIGHT)); overlay.set_alpha(150); screen.blit(overlay, (0, 0))
        draw_text(font_title, "GAME PAUSED", WIDTH//2 - 160, 150)
        btn_resume.draw(screen, (mx, my)); btn_restart.draw(screen, (mx, my)); btn_menu.draw(screen, (mx, my))
        if btn_resume.is_clicked((mx, my), mouse_clicked): game_state = "PLAY"
        if btn_restart.is_clicked((mx, my), mouse_clicked): restart_game(sim.difficulty)
        if btn_menu.is_clicked((mx, my), mouse_clicked): pygame.mixer.music.play(-1); game_state = "MENU"

    elif game_state == "GAMEOVER":
        overlay = pygame.Surface((WIDTH, HEIGHT)); overlay.set_alpha(180); screen.blit(overlay, (0, 0))
        draw_text(font_title, battle_result, WIDTH//2 - 120, 150, (0, 255, 100) if battle_result == "VICTORY!" else (255, 50, 50))
        btn_menu.rect.y = 300; btn_menu.draw(screen, (mx, my))
        if btn_menu.is_clicked((mx, my), mouse_clicked): btn_menu.rect.y = 390; pygame.mixer.music.play(-1); game_state = "MENU"

    pygame.display.flip()
    clock.tick(60)