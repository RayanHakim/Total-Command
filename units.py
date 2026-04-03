import pygame
import math
import random

UNIT_STATS = {
    "Miner":    {"hp": 50,  "atk": 0,  "aspd": 0,    "spd": 1.2, "cost": 50,  "desc": "Menambang emas di area tambang."},
    "Kesatria": {"hp": 150, "atk": 15, "aspd": 800,  "spd": 1.0, "cost": 100, "desc": "Petarung jarak dekat dengan pedang & perisai."},
    "Archer":   {"hp": 80,  "atk": 10, "aspd": 1200, "spd": 1.1, "cost": 120, "desc": "Menembakkan panah dari jarak jauh."},
    "Wizard":   {"hp": 70,  "atk": 25, "aspd": 2000, "spd": 0.8, "cost": 200, "desc": "Penyihir dengan serangan area mematikan."},
    "Goblin":   {"hp": 60,  "atk": 8,  "aspd": 500,  "spd": 2.0, "cost": 40,  "desc": "Sangat cepat, cocok untuk serangan dadakan."},
    "Golem":    {"hp": 500, "atk": 20, "aspd": 2500, "spd": 0.4, "cost": 400, "desc": "Raksasa batu dengan HP sangat tebal."},
    "Dragon":   {"hp": 350, "atk": 40, "aspd": 1500, "spd": 1.5, "cost": 600, "desc": "Naga terbang yang menyemburkan api."}
}

# --- KELAS PARTIKEL MATI ---
class DeathParticle:
    def __init__(self, x, y, color):
        self.x, self.y = x, y
        self.color = color
        angle = random.uniform(0, math.pi * 2)
        speed = random.uniform(2, 7)
        self.dx = math.cos(angle) * speed
        self.dy = math.sin(angle) * speed
        self.life = random.randint(20, 40)
        self.size = random.randint(3, 6)

    def update(self):
        self.x += self.dx
        self.y += self.dy
        self.dy += 0.5 
        self.life -= 1

    def draw(self, screen, cam_x, cam_y):
        pygame.draw.rect(screen, self.color, (int(self.x - cam_x), int(self.y - cam_y), self.size, self.size))

# --- KELAS ANGKA DAMAGE MELAYANG ---
class FloatingText:
    def __init__(self, x, y, text, color):
        self.x, self.y = x, y
        self.text = text
        self.color = color
        self.life = 30 

    def update(self):
        self.y -= 1 
        self.life -= 1

# --- PROYEKTIL SERANGAN ---
class Particle:
    def __init__(self, x, y, tx, ty, type_name, team):
        self.x, self.y = x, y
        self.tx, self.ty = tx, ty
        self.type = type_name
        self.team = team
        self.speed = 8
        self.alive = True
        angle = math.atan2(ty - y, tx - x)
        self.dx = math.cos(angle) * self.speed
        self.dy = math.sin(angle) * self.speed

    def update(self):
        self.x += self.dx
        self.y += self.dy
        if math.hypot(self.tx - self.x, self.ty - self.y) < 10: self.alive = False

    def draw(self, screen, cam_x, cam_y):
        sx, sy = int(self.x - cam_x), int(self.y - cam_y)
        if self.type == "arrow": pygame.draw.line(screen, (255,255,255), (sx, sy), (sx-int(self.dx*2), sy-int(self.dy*2)), 2)
        elif self.type == "magic": 
            pygame.draw.circle(screen, (138,43,226), (sx, sy), random.randint(3,6))
            pygame.draw.circle(screen, (255,255,255), (sx, sy), 2)
        elif self.type == "fire": pygame.draw.circle(screen, (255, random.randint(100,200), 0), (sx+random.randint(-5,5), sy+random.randint(-5,5)), random.randint(4,8))

class Unit:
    def __init__(self, x, y, name, team):
        stats = UNIT_STATS[name]
        self.name = name
        self.x, self.y = x, y
        self.team = team 
        self.hp = self.max_hp = stats["hp"]
        self.atk = stats["atk"]
        self.aspd = stats["aspd"]
        self.speed = stats["spd"]
        self.alive = True
        self.last_atk = 0
        self.state = "idle"
        self.particles = []
        self.anim_offset = 0
        self.hit_timer = 0 # Timer berkedip putih

    def move_towards(self, tx, ty):
        self.state = "walk"
        angle = math.atan2(ty - self.y, tx - self.x)
        self.x += math.cos(angle) * self.speed
        self.y += math.sin(angle) * self.speed

    def draw(self, screen, cam_x, cam_y):
        for p in self.particles: p.update()
        self.particles = [p for p in self.particles if p.alive]
        for p in self.particles: p.draw(screen, cam_x, cam_y)

        sx, sy = int(self.x - cam_x), int(self.y - cam_y)
        if sx < -100 or sx > 1100: return

        time_tick = pygame.time.get_ticks()
        if self.state == "walk": self.anim_offset = math.sin(time_tick * 0.01) * 3
        elif self.state == "attack": self.anim_offset = math.sin(time_tick * 0.05) * 5
        else: self.anim_offset = math.sin(time_tick * 0.005) * 1

        sy += int(self.anim_offset)
        dir_mod = 1 if self.team == "P" else -1
        
        is_hit = self.hit_timer > 0
        if is_hit: self.hit_timer -= 1
        
        # Logika Warna Kedip Putih saat kena hit
        skin = (255, 255, 255) if is_hit else (255, 224, 189)
        base = (255, 255, 255) if is_hit else ((0, 100, 255) if self.team == "P" else (220, 20, 60))

        pygame.draw.ellipse(screen, (20, 40, 20), (sx-15, int(self.y - cam_y)+10, 30, 8))

        # --- Tampilan Unit ---
        if self.name == "Miner":
            pygame.draw.rect(screen, (139, 69, 19) if not is_hit else base, (sx-6, sy-5, 12, 15)) 
            pygame.draw.circle(screen, skin, (sx, sy-10), 6) 
            pygame.draw.rect(screen, (255, 215, 0) if not is_hit else base, (sx-7, sy-14, 14, 4)) 
            px = sx + (12 * dir_mod)
            pygame.draw.line(screen, (100,50,0) if not is_hit else base, (sx, sy), (px, sy-10), 3)
            pygame.draw.line(screen, (200,200,200) if not is_hit else base, (px-5, sy-8), (px+5, sy-12), 4)

        elif self.name == "Kesatria":
            pygame.draw.rect(screen, base, (sx-8, sy-8, 16, 18), border_radius=2) 
            pygame.draw.circle(screen, (200,200,200) if not is_hit else skin, (sx, sy-12), 7) 
            sword_y = sy-15 if self.state == "attack" else sy-5
            pygame.draw.line(screen, (220,220,220) if not is_hit else base, (sx, sy), (sx+(18*dir_mod), sword_y), 4)
            pygame.draw.circle(screen, (100,100,100) if not is_hit else base, (sx+(5*dir_mod), sy+2), 8)

        elif self.name == "Archer":
            pygame.draw.rect(screen, (34, 139, 34) if not is_hit else base, (sx-6, sy-5, 12, 15)) 
            pygame.draw.circle(screen, skin, (sx, sy-10), 6)
            bow_x = sx + (10 * dir_mod)
            pygame.draw.arc(screen, (139, 69, 19) if not is_hit else base, (bow_x-10, sy-15, 20, 30), -math.pi/2, math.pi/2 if dir_mod==1 else 3*math.pi/2, 3)

        elif self.name == "Wizard":
            pygame.draw.polygon(screen, (75, 0, 130) if not is_hit else base, [(sx, sy-10), (sx-10, sy+10), (sx+10, sy+10)]) 
            pygame.draw.circle(screen, skin, (sx, sy-12), 6)
            pygame.draw.polygon(screen, (50, 50, 50) if not is_hit else base, [(sx-10, sy-15), (sx+10, sy-15), (sx, sy-25)]) 
            pygame.draw.line(screen, (139, 69, 19) if not is_hit else base, (sx+(8*dir_mod), sy+5), (sx+(12*dir_mod), sy-15), 3)
            pygame.draw.circle(screen, (0, 255, 255) if not is_hit else base, (sx+(12*dir_mod), sy-17), 4) 

        elif self.name == "Goblin":
            pygame.draw.rect(screen, (100, 50, 0) if not is_hit else base, (sx-5, sy, 10, 10)) 
            pygame.draw.circle(screen, (50, 205, 50) if not is_hit else skin, (sx, sy-5), 5) 
            pygame.draw.polygon(screen, (50, 205, 50) if not is_hit else skin, [(sx, sy-5), (sx+(8*dir_mod), sy-8), (sx, sy-10)]) 
            pygame.draw.line(screen, (200,200,200) if not is_hit else base, (sx, sy+2), (sx+(10*dir_mod), sy+2), 3) 

        elif self.name == "Golem":
            pygame.draw.rect(screen, (105, 105, 105) if not is_hit else base, (sx-15, sy-15, 30, 30), border_radius=4) 
            pygame.draw.rect(screen, (80, 80, 80) if not is_hit else skin, (sx-10, sy-25, 20, 10), border_radius=2) 
            arm_y = sy+5 if self.state == "attack" else sy-5
            pygame.draw.rect(screen, (90, 90, 90) if not is_hit else base, (sx+(15*dir_mod), arm_y, 10, 20), border_radius=2)
            pygame.draw.circle(screen, (255,0,0) if not is_hit else skin, (sx+(5*dir_mod), sy-20), 2) 

        elif self.name == "Dragon":
            pygame.draw.ellipse(screen, (200, 50, 0) if not is_hit else base, (sx-15, sy-10, 30, 20))
            pygame.draw.polygon(screen, (200, 50, 0) if not is_hit else base, [(sx+(10*dir_mod), sy-5), (sx+(25*dir_mod), sy-15), (sx+(15*dir_mod), sy+5)])
            wing_y = sy - 25 if self.state == "walk" else sy - 10
            pygame.draw.polygon(screen, (139, 0, 0) if not is_hit else skin, [(sx, sy-5), (sx-20, wing_y), (sx+10, wing_y)])

        pygame.draw.rect(screen, (255,0,0), (sx-15, sy-35, 30, 4))
        pygame.draw.rect(screen, (0,255,0), (sx-15, sy-35, (self.hp/self.max_hp)*30, 4))
        self.state = "idle"