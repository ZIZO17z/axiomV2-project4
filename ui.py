import pygame
from config import *
from math_utils import draw_rect_rounded, clamp

class UIElement:
    def __init__(self, x, y, w, h):
        self.rect = pygame.Rect(x, y, w, h)
        self.visible = True
        self.hovered = False
        self.active = False

    def update(self):
        pass


    def handle_event(self, event):
        if not self.visible: return False
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        return False
    
    def draw(self, surface):
        pass




class UIPanel(UIElement):
    def __init__(self, x, y, w, h, border=True, bg_color=None):
        super().__init__(x,y,w,h)
        self.border = border
        self.bg_color = bg_color


    def draw(self, surface):
        if not self.visible: return
        theme = get_theme()
        color = self.bg_color if self.bg_color else theme.panel
        draw_rect_rounded(surface, self.rect, color, 0.15)
        if self.border:
            pygame.draw.rect(surface, theme.border, self.rect, 1, border_radius=10)


class UILabel(UIElement):
    def __init__(self, x , y, text, font_size=16, color=None, align="left", bold=False):
        super().__init__(x, y, 0, 0)
        self.text = str(text)
        self.font_size = font_size
        self.color = color
        self.align = align
        self.font = pygame.font.SysFont(FONT_MAIN, font_size, bold=bold)


    def set_text(self, text):
        self.text = str(text)
    
    def draw(self, surface):
        if not self.visible: return
        theme = get_theme()
        c = self.color if self.color else theme.text
        surf = self.font.render(self.text, True, c)
        pos_x = self.rect.x
        if self.align == "center":
            pos_x = self.rect.x - surf.get_width()//2
        elif self.align == "right":
            pos_x = self.rect.x - surf.get_width()
        surface.blit(surf, (pos_x, self.rect.y))




class UIButton(UIElement):
    def __init__(self, x, y, w, h, text, callback, base_color=None, text_color=None):
        super().__init__(x, y, w, h)
        self.text = text
        self.callback = callback
        self.base_color = base_color
        self.text_color = text_color
        self.font = pygame.font.SysFont(FONT_MAIN, 14, bold=True)
        self.anim_offset = 0

    def handle_event(self, event):
        if not self.visible: return False
        super().handle_event(event)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.active = True
                self.anim_offset = 2
                return True
        elif event.type == pygame.MOUSEBUTTONUP:
            if self.active and self.rect.collidepoint(event.pos):
                self.callback()
                self.active = False
                self.anim_offset= 0
                return True
            self.active = False
            self.anim_offset = 0
        return False
    


    def draw(self, surface):
        if not self.visible: return
        theme = get_theme()
        base = self.base_color if self.base_color else theme.panel
        col = theme.accent if self.active else (theme.border if self.hovered else base)
        draw_rect = self.rect.move(0, self.anim_offset)
        draw_rect_rounded(surface, draw_rect, col, 0.3)
        pygame.draw.rect(surface, theme.border, draw_rect, 1, border_radius=8)
        
        t_col = self.text_color if self.text_color else theme.text
        txt = self.font.render(self.text, True, t_col)
        txt_rect = txt.get_rect(center=draw_rect.center)
        surface.blit(txt, txt_rect)


class UISlider(UIElement):
    def __init__(self, x, y, w, min_val, max_val, initial, label, callback):
        super().__init__(x, y, w, 28)
        self.min_val = min_val
        self.max_val = max_val
        self.val = initial
        self.label = label
        self.callback = callback
        self.dragging = False
        self.font = pygame.font.SysFont(FONT_MONO, 12)

    def handle_event(self, event):
        if not self.visible: return False
        super().handle_event(event)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.dragging = True
                self.update_val(event.pos[0])
                return True
        elif event.type == pygame.MOUSEBUTTONUP:
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            self.update_val(event.pos[0])
            return True
        return False


    def update_val(self, mouse_x):
        ratio = (mouse_x - self.rect.x) / self.rect.width
        ratio = clamp(ratio, 0, 1)
        self.val = self.min_val + ratio * (self.max_val - self.min_val)
        self.callback(self.val)

    def draw(self, surface):
        if not self.visible: return
        theme = get_theme()
        pygame.draw.rect(surface, theme.border, (self.rect.x, self.rect.centery - 2, self.rect.width, 4), border_radius=2)
        ratio = (self.val - self.min_val) / (self.max_val - self.min_val)
        fill_w = ratio * self.rect.width
        pygame.draw.rect(surface, theme.accent, (self.rect.x, self.rect.centery - 2, fill_w, 4), border_radius=2)
        
        handle_x = self.rect.x + fill_w
        color = theme.accent if self.hovered or self.dragging else theme.text
        pygame.draw.circle(surface, color, (int(handle_x), self.rect.centery), 8)
        txt = self.font.render(f"{self.label}: {self.val:.2f}", True, theme.text)
        surface.blit(txt, (self.rect.x, self.rect.y - 18))










class UIToggle(UIElement):
    def __init__(self, x, y, label, initial, callback):
        super().__init__(x, y, 40, 20)
        self.label = label
        self.state = initial
        self.callback = callback
        self.font= pygame.font.SysFont(FONT_MAIN, 14)



    def handle_event(self, event):
        if not self.visible: return False
        super().handle_event(event)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            click_area = self.rect.union(pygame.Rect(self.rect.right, self.rect.y, 150, 20))
            if click_area.collidepoint(event.pos):
                self.state = not self.state
                self.callback(self.state)
                return True
        return False




    def draw(self, surface):
        if not self.visible: return
        theme = get_theme()
        bg_col = theme.accent if self.state else theme.border
        pygame.draw.rect(surface, bg_col, self.rect, border_radius=10)
        knob_x = self.rect.right - 12 if self.state else self.rect.x + 2
        pygame.draw.circle(surface, theme.text, (knob_x + 5, self.rect.centery), 8)
        txt = self.font.render(self.label, True, theme.text)
        surface.blit(txt, (self.rect.right + 15, self.rect.y))





class UIDropdown(UIElement):
    def __init__(self, x, y, w, h, options, callback):
        super().__init__(x, y, w, h)
        self.options = options
        self.callback = callback
        self.selected_index = 0
        self.is_open = False
        self.font = pygame.font.SysFont(FONT_MAIN, 14)
        


    def handle_event(self, event):
        if not self.visible: return False
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.is_open = not self.is_open
                return True
            if self.is_open:
                drop_rect = pygame.Rect(self.rect.x, self.rect.bottom, self.rect.width, len(self.options) * 30)
                if drop_rect.collidepoint(event.pos):
                    idx = (event.pos[1] - self.rect.bottom) // 30
                    if 0 <= idx < len(self.options):
                        self.selected_index = idx
                        self.callback(self.options[idx])
                        self.is_open = False
                    return True
                else:
                    self.is_open = False
        return False



    def draw(self, surface):
        if not self.visible: return
        theme = get_theme()
        pygame.draw.rect(surface, theme.panel, self.rect, border_radius=5)
        pygame.draw.rect(surface, theme.border, self.rect, 1, border_radius=5)
        txt = self.font.render(self.options[self.selected_index], True, theme.text)
        surface.blit(txt, (self.rect.x + 10, self.rect.centery - txt.get_height()//2))
        
        tri_points = [
            (self.rect.right - 15, self.rect.centery - 2),
            (self.rect.right - 5, self.rect.centery - 2),
            (self.rect.right - 10, self.rect.centery + 3)
        ]
        pygame.draw.polygon(surface, theme.text, tri_points)
        
        if self.is_open:
            h = len(self.options) * 30
            drop_rect = pygame.Rect(self.rect.x, self.rect.bottom, self.rect.width, h)
            pygame.draw.rect(surface, theme.panel, drop_rect)
            pygame.draw.rect(surface, theme.border, drop_rect, 1)
            for i, opt in enumerate(self.options):
                opt_rect = pygame.Rect(self.rect.x, self.rect.bottom + i*30, self.rect.width, 30)
                if opt_rect.collidepoint(pygame.mouse.get_pos()):
                    pygame.draw.rect(surface, theme.border, opt_rect)
                t_surf = self.font.render(opt, True, theme.text)
                surface.blit(t_surf, (opt_rect.x + 10, opt_rect.centery - t_surf.get_height()//2))





class UIGraph(UIElement):
    def __init__(self, x, y, w, h, title):
        super().__init__(x, y, w, h)
        self.title = title
        self.data_points = []
        self.max_points = 150
        self.font = pygame.font.SysFont(FONT_MONO, 10)



    def push_data(self, val):
        self.data_points.append(val)
        if len(self.data_points) > self.max_points:
            self.data_points.pop(0)

    def draw(self, surface):
        if not self.visible: return
        theme = get_theme()
        pygame.draw.rect(surface, (10, 10, 12), self.rect)
        pygame.draw.rect(surface, theme.border, self.rect, 1)
        t = self.font.render(self.title, True, (120, 120, 120))
        surface.blit(t, (self.rect.x + 5, self.rect.y + 5))
        if len(self.data_points) < 2: return
        max_val = max(self.data_points) if max(self.data_points) > 0.001 else 1
        min_val = min(self.data_points)
        rng = max_val - min_val if max_val != min_val else 1
        pts = []

        step_x = self.rect.width / (self.max_points - 1)
        for i, d in enumerate(self.data_points):
            px = self.rect.x + i * step_x
            norm = (d - min_val) / rng
            py = self.rect.bottom - (norm * self.rect.height)
            pts.append((px, py))
        if len(pts) > 1:
            pygame.draw.lines(surface, theme.accent, False, pts, 2)
        
        curr = self.data_points[-1]
        v = self.font.render(f"{curr:.2e}", True, theme.accent)
        surface.blit(v, (self.rect.right - v.get_width() - 5, self.rect.y + 5))