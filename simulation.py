import math
import random
import pygame
from units import Unit, UNIT_STATS, DeathParticle, FloatingText, Particle

class BattleSimulation:
    def __init__(self, difficulty="MEDIUM"):
        self.units = []
        self.gold = 100
        self.world_width = 2500
        self.mine_p_pos = (400, 400) 
        self.mine_e_pos = (2100, 400) 
        self.last_enemy_spawn = 0
        self.player_stance = "ATTACK" 
        
        self.max_base_hp = 2000
        self.player_base_hp = 2000
        self.enemy_base_hp = 2000

        self.death_particles = []
        self.floating_texts = []
        self.screen_shake = 0 

        self.difficulty = difficulty
        if difficulty == "EASY":
            self.enemy_gold = 0
            self.enemy_income = 0.05
            self.spawn_delay = 6000 
        elif difficulty == "MEDIUM":
            self.enemy_gold = 50
            self.enemy_income = 0.1
            self.spawn_delay = 4500 
        elif difficulty == "HARD":
            self.enemy_gold = 100 
            self.enemy_income = 0.2
            self.spawn_delay = 3000 

    def attack_unit(self, attacker, target):
        now = pygame.time.get_ticks()
        if now - attacker.last_atk > attacker.aspd:
            attacker.state = "attack"
            target.hp -= attacker.atk
            target.hit_timer = 5 # Trigger kedip putih
            attacker.last_atk = now
            
            # Spawn Floating Damage Text
            self.floating_texts.append(FloatingText(target.x, target.y - 40, str(attacker.atk), (255,50,50)))

            if target.hp <= 0: 
                target.alive = False
                color = (0, 100, 255) if target.team == "P" else (220, 20, 60)
                for _ in range(15): self.death_particles.append(DeathParticle(target.x, target.y, color))

            if attacker.name == "Archer": attacker.particles.append(Particle(attacker.x, attacker.y, target.x, target.y, "arrow", attacker.team))
            elif attacker.name == "Wizard": attacker.particles.append(Particle(attacker.x, attacker.y, target.x, target.y, "magic", attacker.team))
            elif attacker.name == "Dragon":
                for _ in range(5): attacker.particles.append(Particle(attacker.x, attacker.y, target.x, target.y, "fire", attacker.team))

    def update(self):
        self.enemy_gold += self.enemy_income
        now = pygame.time.get_ticks()
        
        # Update Efek
        for p in self.death_particles: p.update()
        self.death_particles = [p for p in self.death_particles if p.life > 0]
        for t in self.floating_texts: t.update()
        self.floating_texts = [t for t in self.floating_texts if t.life > 0]
        if self.screen_shake > 0: self.screen_shake -= 1

        if now - self.last_enemy_spawn > self.spawn_delay:
            choices = ["Miner", "Goblin", "Kesatria"] if self.difficulty == "EASY" else ["Miner", "Goblin", "Kesatria", "Archer", "Golem"] if self.difficulty == "MEDIUM" else ["Miner", "Goblin", "Kesatria", "Archer", "Wizard", "Golem", "Dragon"]
            pick = random.choice(choices)
            cost = UNIT_STATS[pick]["cost"]
            if self.enemy_gold >= cost:
                self.units.append(Unit(self.world_width - 150, random.randint(300, 500), pick, "E"))
                self.enemy_gold -= cost
                self.last_enemy_spawn = now

        for u in self.units:
            if not u.alive: continue
            
            if u.name == "Miner":
                target_mine = self.mine_p_pos if u.team == "P" else self.mine_e_pos
                dist = math.hypot(target_mine[0]-u.x, target_mine[1]-u.y)
                if dist > 20: u.move_towards(target_mine[0], target_mine[1])
                else:
                    u.state = "attack"
                    if u.team == "P": self.gold += 0.1 
                    else: self.enemy_gold += self.enemy_income
                continue

            enemies = [e for e in self.units if e.team != u.team and e.alive]

            if u.team == "P" and self.player_stance == "DEFEND":
                threats = [e for e in enemies if e.x < 700]
                target = self.get_nearest(u, threats)
                if target:
                    dist = math.hypot(target.x - u.x, target.y - u.y)
                    range_serang = 120 if u.name in ["Archer", "Wizard", "Dragon"] else 30
                    if dist > range_serang: u.move_towards(target.x, target.y)
                    else: self.attack_unit(u, target)
                else:
                    defend_x = 480
                    if u.x > defend_x + 5: u.move_towards(defend_x, u.y) 
                    elif u.x < defend_x - 5: u.move_towards(defend_x, u.y) 
                    else: u.state = "idle" 
            else:
                target = self.get_nearest(u, enemies)
                if target:
                    dist = math.hypot(target.x - u.x, target.y - u.y)
                    range_serang = 120 if u.name in ["Archer", "Wizard", "Dragon"] else 30
                    if dist > range_serang: u.move_towards(target.x, target.y)
                    else: self.attack_unit(u, target)
                else:
                    if u.team == "P": 
                        if u.x < self.world_width - 250: u.move_towards(self.world_width, u.y)
                        else:
                            if now - u.last_atk > u.aspd:
                                u.state = "attack"
                                self.enemy_base_hp -= u.atk
                                u.last_atk = now
                                self.screen_shake = 5 # Gempa
                                self.floating_texts.append(FloatingText(self.world_width - 200, 200, str(u.atk), (255,200,0)))
                    else: 
                        if u.x > 250: u.move_towards(0, u.y)
                        else:
                            if now - u.last_atk > u.aspd:
                                u.state = "attack"
                                self.player_base_hp -= u.atk
                                u.last_atk = now
                                self.screen_shake = 5 # Gempa
                                self.floating_texts.append(FloatingText(100, 200, str(u.atk), (255,0,0)))

    def get_nearest(self, u, targets):
        nearest = None
        min_d = 9999
        for t in targets:
            d = math.hypot(t.x - u.x, t.y - u.y)
            if d < min_d: min_d, nearest = d, t
        return nearest