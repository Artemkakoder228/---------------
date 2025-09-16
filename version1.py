import pygame
import math
import cmath
import itertools

WIDTH, HEIGHT = 800, 850
PANEL_HEIGHT = 80
epsilon = 0.1
allCircles = []
queue = []
outerCircle = None   # окремо тримаємо зовнішнє коло

class Circle:
    def __init__(self, bend, x, y):
        self.bend = bend
        self.radius = abs(1 / bend)
        self.center = complex(x, y)

    def dist(self, other):
        return abs(self.center - other.center)

    def show(self, surface, color=(0, 0, 0)):
        if self.radius > 1:
            pygame.draw.circle(surface, color,
                               (int(self.center.real), int(self.center.imag)),
                               int(self.radius), 1)

def isTangent(c1, c2):
    d = c1.dist(c2)
    return abs(d - (c1.radius + c2.radius)) < epsilon or abs(d - abs(c1.radius - c2.radius)) < epsilon

def validate(c4, c1, c2, c3):
    if c4.radius < 2:
        return False
    for other in allCircles:
        d = c4.dist(other)
        if d < epsilon and abs(c4.radius - other.radius) < epsilon:
            return False
    if not isTangent(c4, c1): return False
    if not isTangent(c4, c2): return False
    if not isTangent(c4, c3): return False
    return True

def descartes(c1, c2, c3):
    k1, k2, k3 = c1.bend, c2.bend, c3.bend
    s = k1 + k2 + k3
    prod = k1*k2 + k2*k3 + k1*k3
    root = 2 * math.sqrt(abs(prod))
    return [s + root, s - root]

def complexDescartes(c1, c2, c3, k4):
    k1, k2, k3 = c1.bend, c2.bend, c3.bend
    z1, z2, z3 = c1.center, c2.center, c3.center

    sum_z = k1*z1 + k2*z2 + k3*z3
    root = cmath.sqrt(k1*k2*z1*z2 + k2*k3*z2*z3 + k1*k3*z1*z3) * 2

    return [
        Circle(k4[0], (sum_z + root).real / k4[0], (sum_z + root).imag / k4[0]),
        Circle(k4[0], (sum_z - root).real / k4[0], (sum_z - root).imag / k4[0]),
        Circle(k4[1], (sum_z + root).real / k4[1], (sum_z + root).imag / k4[1]),
        Circle(k4[1], (sum_z - root).real / k4[1], (sum_z - root).imag / k4[1]),
    ]

def nextGeneration():
    global queue
    nextQueue = []
    for triplet in queue:
        c1, c2, c3 = triplet
        k4 = descartes(c1, c2, c3)
        newCircles = complexDescartes(c1, c2, c3, k4)
        for nc in newCircles:
            if validate(nc, c1, c2, c3):
                allCircles.append(nc)
                nextQueue.extend([[c1, c2, nc], [c1, c3, nc], [c2, c3, nc]])
    queue = nextQueue

def initCircles(n_start):
    """Створює зовнішнє коло + n_start внутрішніх дотичних кіл"""
    global allCircles, queue, outerCircle
    allCircles = []
    queue = []

    # зовнішнє коло
    R = WIDTH/2 - 50
    outerCircle = Circle(-1/R, WIDTH/2, (HEIGHT-PANEL_HEIGHT)/2)
    allCircles.append(outerCircle)

    # внутрішні кола
    r = R * math.sin(math.pi/n_start) / (1 + math.sin(math.pi/n_start))
    inner_circles = []
    for i in range(n_start):
        angle = 2*math.pi*i/n_start
        x = WIDTH/2 + (R-r) * math.cos(angle)
        y = (HEIGHT-PANEL_HEIGHT)/2 + (R-r) * math.sin(angle)
        c = Circle(1/r, x, y)
        allCircles.append(c)
        inner_circles.append(c)

    # початкові трійки: outer + будь-які два внутрішні
    queue = [ [outerCircle, c1, c2] for c1, c2 in itertools.combinations(inner_circles, 2) ]

class RoundButton:
    def __init__(self, center, radius, text, action, font_size=28):
        self.center = center
        self.radius = radius
        self.text = text
        self.action = action
        self.font = pygame.font.SysFont(None, font_size)

    def draw(self, surface):
        pygame.draw.circle(surface, (200,200,200), self.center, self.radius)
        pygame.draw.circle(surface, (0,0,0), self.center, self.radius, 2)
        label = self.font.render(self.text, True, (0,0,0))
        text_rect = label.get_rect(center=self.center)
        surface.blit(label, text_rect)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            dx = event.pos[0] - self.center[0]
            dy = event.pos[1] - self.center[1]
            if dx*dx + dy*dy <= self.radius*self.radius:
                self.action()

def main():
    global allCircles, queue, outerCircle
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()

    n_start = 3
    initCircles(n_start)

    y_pos = HEIGHT - PANEL_HEIGHT//2

    def decrease():
        nonlocal n_start
        if n_start > 3:
            n_start -= 1
            initCircles(n_start)

    def increase():
        nonlocal n_start
        if n_start < 6:
            n_start += 1
            initCircles(n_start)

    minus_btn = RoundButton((WIDTH//2 - 100, y_pos), 25, "-", decrease)
    plus_btn  = RoundButton((WIDTH//2 + 100, y_pos), 25, "+", increase)
    font = pygame.font.SysFont(None, 30)

    close_rect = pygame.Rect(WIDTH-120, HEIGHT-PANEL_HEIGHT+20, 100, 40)

    running = True
    while running:
        screen.fill((255,255,255))

        gasket_surface = pygame.Surface((WIDTH, HEIGHT-PANEL_HEIGHT))
        gasket_surface.fill((255,255,255))

        nextGeneration()
        for c in allCircles:
            if c == outerCircle:
                c.show(gasket_surface, color=(100,100,100))  # зовнішнє – сіре
            else:
                c.show(gasket_surface)

        screen.blit(gasket_surface, (0,0))

        # панель
        pygame.draw.rect(screen, (220,220,220), (0, HEIGHT-PANEL_HEIGHT, WIDTH, PANEL_HEIGHT))

        # кількість кіл
        label = font.render(f"Кіл: {n_start}", True, (0,0,0))
        screen.blit(label, (WIDTH//2 - label.get_width()//2, y_pos - 10))

        # кнопки
        minus_btn.draw(screen)
        plus_btn.draw(screen)

        pygame.draw.rect(screen, (200,200,200), close_rect)
        pygame.draw.rect(screen, (0,0,0), close_rect, 2)
        close_label = font.render("Закрити", True, (0,0,0))
        screen.blit(close_label, close_rect.move(10,5))

        pygame.display.flip()
        clock.tick(10)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            minus_btn.handle_event(event)
            plus_btn.handle_event(event)
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if close_rect.collidepoint(event.pos):
                    running = False

    pygame.quit()

if __name__ == "__main__":
    main()