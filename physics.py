import pygame
import math
import random
from config import *
from math_utils import Vec2

class MaterialType:
    CONDUCTOR = 1
    DIELECTRIC = 2

class MaterialBlock:
    def __init__(self, x, y, w, h, mat_type):
        self.rect = pygame.Rect(x, y, w, h)
        self.mat_type = mat_type
        self.permittivity = 4.0 if mat_type == MaterialType.DIELECTRIC else 999999
        self.dragging = False
    

    def draw(self, surface):
        theme = get_theme()
        col = (200, 200, 200) if self.mat_type == MaterialType.CONDUCTOR else theme.material
        s = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
        s.fill((*col, 100))
        surface.blit(s, (self.rect.x, self.rect.y))
        pygame.draw.rect(surface, col, self.rect, 2)
        font = pygame.font.SysFont(FONT_MAIN, 12, bold=True)
        lbl = "CONDUCTOR" if self.mat_type == MaterialType.CONDUCTOR else "DIELECTRIC"
        t = font.render(lbl, True, (255, 255, 255))
        surface.blit(t, (self.rect.x + 5, self.rect.y + 5))
        pygame.draw.rect(surface, (255, 255, 255), (self.rect.right-10, self.rect.bottom-10, 10, 10))



class ChargeEntity:
    def __init__(self, x, y, q, uid):
        self.pos = Vec2(x,y)
        self.q = q
        self.uid = uid
        self.radius = 20
        self.selected = False

    def draw(self, surface):
        theme = get_theme()
        col = theme.pos if self.q > 0 else theme.neg
        glow_surf = pygame.Surface((self.radius*6, self.radius*6), pygame.SRCALPHA)
        pygame.draw.circle(glow_surf, (*col, 40), (self.radius*3, self.radius*3), self.radius*3)
        pygame.draw.circle(glow_surf, (*col, 80), (self.radius*3, self.radius*3), self.radius*1.5)
        surface.blit(glow_surf, (self.pos.x - self.radius*3, self.pos.y - self.radius*3))
        if self.selected:
            pygame.draw.circle(surface, theme.text, self.pos.to_tuple(), self.radius + 4, 2)
        pygame.draw.circle(surface, col, self.pos.to_tuple(), self.radius)
        hl_pos = (int(self.pos.x - self.radius/3), int(self.pos.y - self.radius/3))
        pygame.draw.circle(surface, (255, 255, 255, 100), hl_pos, self.radius/2.5)
        font = pygame.font.SysFont(FONT_MAIN, 24, bold=True)
        sym = "+" if self.q > 0 else "-"
        txt = font.render(sym, True, (255, 255, 255))
        r = txt.get_rect(center=self.pos.to_tuple())
        surface.blit(txt, r)
    

    def get_rect(self):
        return pygame.Rect(self.pos.x - self.radius, self.pos.y - self.radius, self.radius*2, self.radius*2)
    

class SensorTool:
    def __init__(self, x,y):
        self.pos = Vec2(x,y)
        self.radius = 15
        self.dragging = False

    def draw(self, surface, solver):
        theme = get_theme()
        pygame.draw.circle(surface, (0,0,0,100), self.pos.to_tuple(), self.radius)
        pygame.draw.circle(surface, (255, 215, 0), self.pos.to_tuple(), self.radius, 2)
        pygame.draw.line(surface, (255, 215, 0), (self.pos.x - 20, self.pos.y), (self.pos.x + 20, self.pos.y))
        pygame.draw.line(surface, (255, 215, 0), (self.pos.x, self.pos.y - 20), (self.pos.x, self.pos.y + 20))
        if not self.dragging:
            pot = solver.get_potential_at(self.pos.x, self.pos.y)
            field = solver.get_field_at(self.pos.x, self.pos.y)
            info_surf = pygame.Surface((150, 50))
            info_surf.fill((20, 20, 20))
            pygame.draw.rect(info_surf, (100, 100, 100), (0,0,150,50), 1)
            info_surf.set_alpha(220)
            f_font = pygame.font.SysFont(FONT_MONO, 12)
            t1 = f_font.render(f"V: {pot:.1f} V", True, (255, 215, 0))
            t2 = f_font.render(f"E: {field.mag():.1f} N/C", True, theme.accent)
            info_surf.blit(t1, (5, 5))
            info_surf.blit(t2, (5, 25))
            surface.blit(info_surf, (self.pos.x + 20, self.pos.y - 40))

    def get_rect(self):
        return pygame.Rect(self.pos.x - self.radius, self.pos.y - self.radius, self.radius*2, self.radius*2)




class Particle:
    def __init__(self, x, y):
        self.pos = Vec2(x,y)
        self.vel = Vec2(0,0)
        self.life = 255
        self.q = 0.1

    def update(self, solver):
        field = solver.get_field_at(self.pos.x, self.pos.y) 
        acc = field.mul(self.q * 5.0)
        self.vel = self.vel.add(acc)
        self.vel = self.vel.limit(8.0)
        self.pos = self.pos.add(self.vel)
        self.life -= 2.0
        for c in solver.charges:
            if c.q < 0 and self.pos.dist(c.pos) < c.radius:
                self.life = 0
        
        for m in solver.materials:
            if m.mat_type == MaterialType.CONDUCTOR:
                if m.rect.collidepoint(self.pos.to_tuple()):
                    self.life = 0
    
    def draw(self, surface):
        if self.life <= 0: return
        theme = get_theme()
        alpha = int(max(0, min(255, self.life)))
        col = (*theme.accent, alpha)
        pygame.draw.circle(surface, col, self.pos.to_tuple(), 2)



class ParticleSystem:
    def __init__(self):
        self.particles = []
        self.active = False
        self.spawn_timer = 0

    def update(self, solver):
        if not self.active:
            self.particles = []
            return
        
        self.spawn_timer += 1
        if self.spawn_timer > 3:
            self.spawn_timer = 0
            for c in solver.charges:
                if c.q > 0:
                    for _ in range(2):
                        angle = random.uniform(0, math.pi*2)
                        off_x = math.cos(angle) * (c.radius + 5)
                        off_y = math.sin(angle) * (c.radius + 5)
                        self.particles.append(Particle(c.pos.x + off_x, c.pos.y + off_y))
        
        for p in self.particles:
            p.update(solver)
        self.particles = [p for p in self.particles if p.life > 0 and
                          SIDEBAR_WIDTH < p.pos.x < SCREEN_WIDTH and 0 < p.pos.y < SCREEN_HEIGHT]
    

    def draw(self, surface):
        if not self.active: return
        for p in self.particles:
            p.draw(surface)



class ElectrostaticsSolver:
    def __init__(self):
        self.charges = []
        self.materials = []

    def add_charge(self, c):
        self.charges.append(c)



    def add_material(self, m):
        self.materials.append(m)

    def clear(self):
        self.charges = []
        self.materials = []



    def get_field_at(self, x, y):
        for m in self.materials:
            if  m.mat_type == MaterialType.CONDUCTOR:
                if m.rect.collidepoint(x, y):
                    return Vec2(0,0)

        ex, ey = 0, 0
        for c in self.charges:
            dx = x - c.pos.x
            dy = y - c.pos.y
            d2 = dx*dx + dy*dy
            d = math.sqrt(d2)
            if d < 10: d = 10
            mag = (K_COULOMB * c.q) / (d*d)
            ex += mag * (dx/d)
            ey += mag * (dy/d)
        result = Vec2(ex,ey)
        for m in self.materials:
            if m.mat_type == MaterialType.DIELECTRIC:
                if m.rect.collidepoint(x, y):
                    result = result.div(m.permittivity)
        return result

    def get_potential_at(self, x, y):
        for m in self.materials:
            if m.mat_type == MaterialType.CONDUCTOR:
                if m.rect.collidepoint(x, y):
                    return 0
        
        v = 0
        for c in self.charges:
            d = c.pos.dist(Vec2(x, y))
            if d < 5: d = 5
            v += (K_COULOMB * c.q) / d
        return v