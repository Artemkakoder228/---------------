import pygame
import random
import math
import cmath

WIDTH, HEIGHT = 800, 850
PANEL_HEIGHT = 50
epsilon = 0.1
allCircles = []
queue = []

class Circle:
    def __init__(self, bend, x, y):
        self.bend = bend
        self.radius = abs(1 / bend)
        self.center = complex(x, y)

    def dist(self, other):
        return abs(self.center - other.center)

    def show(self, surface):
        if self.radius > 1:
            pygame.draw.circle(surface, (0, 0, 0), (int(self.center.real), int(self.center.imag)), int(self.radius), 1)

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

def initCircles():
    global allCircles, queue
    allCircles = []
    queue = []

    c1 = Circle(-1 / (WIDTH/2), WIDTH/2, (HEIGHT-PANEL_HEIGHT)/2)
    r2 = random.uniform(100, c1.radius/2)
    angle = random.uniform(0, 2*math.pi)
    v = complex(math.cos(angle), math.sin(angle)) * (c1.radius - r2)
    c2 = Circle(1 / r2, WIDTH/2 + v.real, (HEIGHT-PANEL_HEIGHT)/2 + v.imag)
    r3 = abs(v)
    v = -v / abs(v) * (c1.radius - r3)
    c3 = Circle(1 / r3, WIDTH/2 + v.real, (HEIGHT-PANEL_HEIGHT)/2 + v.imag)

    allCircles = [c1, c2, c3]
    queue = [[c1, c2, c3]]

class Button:
    def __init__(self, rect, text, action):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.action = action
        self.font = pygame.font.SysFont(None, 24)

    def draw(self, surface):
        pygame.draw.rect(surface, (200,200,200), self.rect)
        pygame.draw.rect(surface, (0,0,0), self.rect, 2)
        label = self.font.render(self.text, True, (0,0,0))
        text_rect = label.get_rect(center=self.rect.center)
        surface.blit(label, text_rect)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.action()

def main():
    global allCircles, queue
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()

    initCircles()

    button_width = 150
    button_height = 40
    spacing = 50
    total_width = button_width*2 + spacing
    start_x = (WIDTH - total_width) // 2
    y_pos = HEIGHT - PANEL_HEIGHT + (PANEL_HEIGHT - button_height)//2

    buttons = [
        Button((start_x, y_pos, button_width, button_height), "Перемішати", initCircles),
        Button((start_x + button_width + spacing, y_pos, button_width, button_height), "Закрити", 
               lambda: pygame.event.post(pygame.event.Event(pygame.QUIT)))
    ]

    running = True
    while running:
        screen.fill((255, 255, 255))

        gasket_surface = pygame.Surface((WIDTH, HEIGHT-PANEL_HEIGHT))
        gasket_surface.fill((255,255,255))

        prev_len = len(allCircles)
        nextGeneration()

        for c in allCircles:
            c.show(gasket_surface)

        screen.blit(gasket_surface, (0,0))

        pygame.draw.rect(screen, (220,220,220), (0, HEIGHT-PANEL_HEIGHT, WIDTH, PANEL_HEIGHT))
        for b in buttons:
            b.draw(screen)

        pygame.display.flip()
        clock.tick(10)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            for b in buttons:
                b.handle_event(event)

    pygame.quit()

if __name__ == "__main__":
    main()
