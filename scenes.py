import pygame
import random
import math
from config import *
from math_utils import Vec2
from ui import *
from physics import *

class Scene:
    def __init__(self, app):
        self.app = app
        self.ui_elements = []
    


    def enter(self): pass
    def exit(self): pass
    def update(self): pass
    def draw(self, surface): pass
    def handle_event(self, event):
        for el in self.ui_elements:
            if el.handle_event(event):
                return True
        return False
    


class MenuScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        cx = SCREEN_WIDTH // 2
        cy = SCREEN_HEIGHT // 2
        theme = get_theme()
        self.ui_elements.append(UILabel(cx, cy - 100, "ELECTROSTATICS SUITE", font_size=48, align="center", bold=True, color=theme.accent))
        self.ui_elements.append(UILabel(cx, cy - 40, "Physics Simulation", font_size=20, align="center", color=theme.text))
        btn_w = 200
        self.ui_elements.append(UIButton(cx - btn_w//2, cy + 40, btn_w, 50, "NEW SIMULATION", self.go_sim))
        self.ui_elements.append(UIButton(cx - btn_w//2, cy + 100, btn_w, 50, "EXIT", self.exit_app, base_color=(50, 20, 20)))


    def go_sim(self):
        self.app.change_scene('sim')
    

    def exit_app(self):
        self.app.running = False

    def draw(self, surface):
        surface.fill((10, 10, 15))
        for _ in range(20):
            x = random.randint(0, SCREEN_WIDTH)
            y = random.randint(0, SCREEN_HEIGHT)
            col = (0, random.randint(50, 150), 0)
            pygame.draw.rect(surface, col, (x, y, 2, 10))
        for el in self.ui_elements:
            el.draw(surface)






class SimulationScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        self.solver = ElectrostaticsSolver()
        self.particle_system = ParticleSystem()
        self.charges = []
        self.materials = []
        self.sensors = []
        self.selection = []
        self.show_grid = True
        self.show_vectors = True
        self.show_field_lines = False
        self.show_equipotential = False
        self.grid_res = 40
        self.dragging_obj = None
        self.drag_offset = Vec2(0,0)
        self.drag_mode = None
        self.build_ui()

    def build_ui(self):
        self.ui_elements = []
        theme = get_theme()
        sb_w = SIDEBAR_WIDTH
        self.ui_elements.append(UILabel(20, 20, "SIMULATION", font_size=28, color=theme.accent, bold=True))
        self.ui_elements.append(UIButton(sb_w - 90, 20, 70, 30, "MENU", lambda: self.app.change_scene("menu")))
        y = 80
        self.ui_elements.append(UIPanel(15, y, sb_w-30, 260))
        self.ui_elements.append(UILabel(30 ,y+15, "VISUALIZATION", font_size=14, color=theme.accent))
        self.ui_elements.append(UIToggle(30, y+45, "Vector Grid", True, lambda v: setattr(self, 'show_vectors', v)))
        self.ui_elements.append(UIToggle(30, y+80, "Field Lines", False, lambda v: setattr(self, 'show_field_lines', v)))
        self.ui_elements.append(UIToggle(30, y+115, "Equipotential", False, lambda v: setattr(self, 'show_equipotential', v)))
        self.ui_elements.append(UIToggle(30, y+150, "Particle Flow", False, lambda v: setattr(self.particle_system, 'active', v)))
        self.ui_elements.append(UISlider(30, y+200, 200, 20, 80, 40, "Res", lambda v: setattr(self, 'grid_res', int(v))))
        y = 360
        self.ui_elements.append(UIPanel(15, y, sb_w-30, 200))
        self.ui_elements.append(UILabel(30, y+15, "DATA ANALYSIS", font_size=14, color=theme.accent))
        self.graph = UIGraph(30, y+45, sb_w-60, 80, "FIELD STRENGTH")
        self.ui_elements.append(self.graph)
        self.lbl_force = UILabel(30, y+140, "Force: -- N", font_size=14)
        self.ui_elements.append(self.lbl_force)
        self.lbl_dist = UILabel(30, y+165, "Dist: -- m", font_size=14)
        self.ui_elements.append(self.lbl_dist)
        y = 580
        self.ui_elements.append(UIPanel(15, y, sb_w-30, 100))
        self.ui_elements.append(UILabel(30, y+15, "SYSTEM", font_size=14, color=theme.accent))
        themes = list(THEMES.keys())
        self.ui_elements.append(UIDropdown(30, y+45, 120, 30, themes, self.change_theme))
        self.ui_elements.append(UIButton(160, y+45, 120, 30, "CLEAR", self.reset_sim, base_color=(100, 40, 40)))


        tb_w = 600
        tb_x = (SCREEN_WIDTH - tb_w) //2 + SIDEBAR_WIDTH //2
        tb_y = SCREEN_HEIGHT - 70
        self.ui_elements.append(UIPanel(tb_x-10, tb_y-10, tb_w+20, 80))
        btns = [
            ("+ CHARGE", lambda: self.spawn_charge(1)),
            ("- CHARGE", lambda: self.spawn_charge(-1)),
            ("SENSOR", self.spawn_sensor),
            ("DIELECTRIC", lambda: self.spawn_mat(MaterialType.DIELECTRIC)),
            ("CONDUCTOR", lambda: self.spawn_mat(MaterialType.CONDUCTOR))
        ]
        for i, (txt, cb) in enumerate(btns):
            self.ui_elements.append(UIButton(tb_x + i*120, tb_y, 110, 50, txt, cb))

    def change_theme(self, name):
        set_theme(name)
        self.build_ui()

    def spawn_charge(self, q):
        c = ChargeEntity(SCREEN_WIDTH /2 + SIDEBAR_WIDTH/2, SCREEN_HEIGHT/2, q, len(self.charges))
        self.charges.append(c)
        self.solver.add_charge(c)

    def spawn_sensor(self):
        self.sensors = [SensorTool(SCREEN_WIDTH/2 + SIDEBAR_WIDTH/2, SCREEN_HEIGHT/2)]

    def spawn_mat(self, mtype):
        m = MaterialBlock(SCREEN_WIDTH/2 + SIDEBAR_WIDTH/2, SCREEN_HEIGHT/2, 100, 100, mtype)
        self.materials.append(m)
        self.solver.add_material(m)


    def reset_sim(self):
        self.charges = []
        self.materials = []
        self.sensors = []
        self.selection = []
        self.solver.clear()
        self.particle_system.particles = []


    def update(self):
        self.particle_system.update(self.solver)
        if self.sensors:
            s = self.sensors[0]
            f = self.solver.get_field_at(s.pos.x, s.pos.y)
            self.graph.push_data(f.mag())
        if len(self.selection) == 2:
            c1 = self.selection[0]
            c2 = self.selection[1]
            r = c1.pos.dist(c2.pos) * METERS_PER_PIXEL
            if r > 0.001:
                f_val = (9e9 * abs(c1.q*c2.q*1e-18)) / (r**2)
                self.lbl_force.set_text(f"Force: {f_val:.2e} N")
                self.lbl_dist.set_text(f"Dist: {r:.3f} m")
        else:
            self.lbl_force.set_text("Force: --")
            self.lbl_dist.set_text("Dist: --")
    

    def handle_event(self, event):
        if super().handle_event(event): return True
        mouse_pos = pygame.mouse.get_pos()
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                for m in self.materials:
                    resize_rect = pygame.Rect(m.rect.right-15, m.rect.bottom-15, 15, 15)
                    if resize_rect.collidepoint(mouse_pos):
                        self.dragging_obj = m
                        self.drag_mode = 'resize'
                        self.drag_offset = Vec2(m.rect.x - mouse_pos[0], m.rect.y - mouse_pos[1])
                        return
                    if m.rect.collidepoint(mouse_pos):
                        self.dragging_obj = m
                        self.drag_mode = 'move'
                        self.drag_offset = Vec2(m.rect.x - mouse_pos[0], m.rect.y - mouse_pos[1])
                        return
                
                for s in self.sensors:
                    if s.get_rect().collidepoint(mouse_pos):
                        self.dragging_obj = s
                        self.drag_mode = 'move'
                        self.drag_offset = s.pos.sub(Vec2(*mouse_pos))
                        return
                
                for c in self.charges:
                    if c.get_rect().collidepoint(mouse_pos):
                        self.dragging_obj = c
                        self.drag_mode = 'move'
                        self.drag_offset = c.pos.sub(Vec2(*mouse_pos))
                        if c not in self.selection:
                            if len(self.selection) >= 2: self.selection.pop(0)
                            self.selection.append(c)
                            c.selected = True
                        return
                
                self.selection = []
                for c in self.charges: c.selected = False
                
            elif event.button == 3:
                to_rem_c = [c for c in self.charges if c.get_rect().collidepoint(mouse_pos)]
                for c in to_rem_c:
                    self.charges.remove(c)
                    self.solver.charges.remove(c)
                to_rem_m = [m for m in self.materials if m.rect.collidepoint(mouse_pos)]
                for m in to_rem_m:
                    self.materials.remove(m)
                    self.solver.materials.remove(m)

        elif event.type == pygame.MOUSEBUTTONUP:
            self.dragging_obj = None
            self.drag_mode = None
            
        if self.dragging_obj:
            mx, my = mouse_pos
            mx = max(SIDEBAR_WIDTH, min(mx, SCREEN_WIDTH))
            my = max(0, min(my, SCREEN_HEIGHT))
            
            if isinstance(self.dragging_obj, (ChargeEntity, SensorTool)):
                self.dragging_obj.pos = Vec2(mx, my).add(self.drag_offset)
            elif isinstance(self.dragging_obj, MaterialBlock):
                if self.drag_mode == 'move':
                    self.dragging_obj.rect.x = mx + self.drag_offset.x
                    self.dragging_obj.rect.y = my + self.drag_offset.y
                elif self.drag_mode == 'resize':
                    self.dragging_obj.rect.width = max(20, mx - self.dragging_obj.rect.x)
                    self.dragging_obj.rect.height = max(20, my - self.dragging_obj.rect.y)
    


    def draw(self, surface):
        theme = get_theme()
        surface.fill(theme.bg)
        if self.show_grid:
            col = theme.grid
            for x in range(SIDEBAR_WIDTH, SCREEN_WIDTH, 100):
                pygame.draw.line(surface, col, (x, 0), (x, SCREEN_HEIGHT))
            for y in range(0, SCREEN_HEIGHT, 100):
                pygame.draw.line(surface, col, (SIDEBAR_WIDTH, y), (SCREEN_WIDTH, y))
    
        for m in self.materials: m.draw(surface)
        if self.show_equipotential:
            for _ in range(300):
                x = random.randint(SIDEBAR_WIDTH, SCREEN_WIDTH)
                y = random.randint(0, SCREEN_HEIGHT)
                v = self.solver.get_potential_at(x, y)
                if abs(v) % 1000 < 100:
                    surface.set_at((x, y), theme.text)
        if self.show_field_lines:
            seeds = []
            for c in self.charges:
                if c.q > 0:
                    for i in range(8):
                        a = (i / 8)*math.pi*2
                        seeds.append(Vec2(c.pos.x + math.cos(a)*25, c.pos.y + math.sin(a)*25))
            

            for start in seeds:
                pts = [start.to_tuple()]
                curr = start
                for _ in range(100):
                    f = self.solver.get_field_at(curr.x, curr.y )
                    if f.mag() == 0: break
                    curr = curr.add(f.normalize().mul(10))
                    stop = False
                    for c in self.charges:
                        if c.pos.dist(curr) < c.radius: stop = True
                    for m in self.materials:
                        if m.mat_type == MaterialType.CONDUCTOR and m.rect.collidepoint(curr.to_tuple()): stop = True
                    
                    if not (SIDEBAR_WIDTH < curr.x < SCREEN_WIDTH and 0 < curr.y < SCREEN_HEIGHT): stop = True
                    pts.append(curr.to_tuple())
                    if stop: break
                if len(pts) > 1:
                    pygame.draw.lines(surface, (*theme.accent, 100), False, pts, 1)
        

        if self.show_vectors:
            step = self.grid_res
            for x in range(SIDEBAR_WIDTH + step//2, SCREEN_WIDTH, step):
                for y in range(step//2, SCREEN_HEIGHT, step):
                    field = self.solver.get_field_at(x, y)
                    mag = field.mag()
                    if mag > 0.1:
                        angle = math.atan2(field.y, field.x)
                        alpha = min(200, mag*10)
                        if alpha > 20:
                            s = pygame.Surface((20, 20), pygame.SRCALPHA)
                            col = (*theme.accent, int(alpha))
                            pygame.draw.line(s, col, (0, 10), (15, 10), 1)
                            s = pygame.transform.rotate(s, -math.degrees(angle))
                            surface.blit(s, s.get_rect(center=(x,y)))
        


        
        self.particle_system.draw(surface)
        if len(self.selection) == 2:
            pygame.draw.line(surface, (150, 150, 150), self.selection[0].pos.to_tuple(), self.selection[1].pos.to_tuple(), 1)
        for c in self.charges: c.draw(surface)
        for s in self.sensors: s.draw(surface, self.solver)
        pygame.draw.rect(surface, theme.panel, (0, 0, SIDEBAR_WIDTH, SCREEN_HEIGHT))
        pygame.draw.line(surface, theme.border, (SIDEBAR_WIDTH, 0), (SIDEBAR_WIDTH, SCREEN_HEIGHT))
        for el in self.ui_elements: el.draw(surface)