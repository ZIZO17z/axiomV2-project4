import math
import pygame

class Vec2:
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)

    def add(self, other):
        return Vec2(self.x + other.x, self.y + other.y)
    

    def sub(self, other):
        return Vec2(self.x - other.x, self.y - other.y)
    
    def mul(self, scalar):
        return Vec2(self.x * scalar, self.y * scalar)


    def div(self, scalar):
        if scalar == 0: return Vec2(0,0)
        return Vec2(self.x / scalar, self.y / scalar)
    
    def mag(self):
        return math.sqrt(self.x**2 + self.y**2)
    

    def normalize(self):
        m = self.mag()
        if m == 0: return Vec2(0,0)
        return self.div(m)
    
    def dist(self, other):
        dx = self.x - other.x
        dy = self.y - other.y
        return math.sqrt(dx*dx + dy*dy)


    def to_tuple(self):
        return (int(self.x), int(self.y))
    
    def limit(self, max_val):
        if self.mag() > max_val:
            return self.normalize().mul(max_val)
        return self



def clamp(val, min_val, max_val):
    return max(min_val, min(val, max_val))


def draw_rect_rounded(surface, rect, color, radius=0.4):
    rect = pygame.Rect(rect)
    color = pygame.Color(*color)
    alpha = color.a
    color.a = 0
    pos = rect.topleft
    rect.topleft = 0,0
    rectangle = pygame.Surface(rect.size, pygame.SRCALPHA)
    circle = pygame.Surface([min(rect.size)*3]*2, pygame.SRCALPHA)
    pygame.draw.ellipse(circle, (0,0,0), circle.get_rect(), 0)
    circle = pygame.transform.smoothscale(circle, [int(min(rect.size)*radius)]*2)
    
    radius_s = rectangle.blit(circle, (0,0))
   
    radius_s.bottomright = rect.bottomright
    rectangle.blit(circle, radius_s)
    radius_s.topright = rect.topright
   
    rectangle.blit(circle, radius_s)
    radius_s.bottomleft = rect.bottomleft
    rectangle.blit(circle, radius_s)
    

    rectangle.fill((0,0,0), rect.inflate(-radius_s.w, 0))
    rectangle.fill((0,0,0), rect.inflate(0, -radius_s.h))
    


    rectangle.fill(color, special_flags=pygame.BLEND_RGBA_MAX)
    rectangle.fill((255, 255, 255, alpha), special_flags=pygame.BLEND_RGBA_MIN)
    
    return surface.blit(rectangle, pos)