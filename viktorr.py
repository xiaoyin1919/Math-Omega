import math
import random
from collections import deque
import pygame
import asyncio
WIDTH, HEIGHT = 1200, 800
CENTER = pygame.Vector2(WIDTH / 2 - 400, HEIGHT / 2 + 10)
SCALE = 100
R = 1
R_start = 1
move = 35
R_max = 1.0
SMOKE = (0, 0, 0)
FPS = 60
N = 100
end = False
TRAIL = 22
BG = (127, 125, 145)
GOLD = [(164, 90, 25), (214, 140, 50), (255, 195, 94), (255, 230, 171)]
BLUE = (116, 200, 224)

# Coordinates are mathematical: positive y points upward.
def field(p, omega=0.8):
    x, y = p
    if x*x + y*y <= R*R:
            return omega * pygame.Vector2(-y, x) / (x*x + y*y + 0.3)
    return pygame.Vector2(0, 0)


def screen_pos(p):
    return CENTER + pygame.Vector2(p.x, -p.y) * SCALE


def arrow(surface, start, end, color, width=1, tip=5):
    d = end - start
    if d.length_squared() < 1:
        return
    u = d.normalize()
    side = pygame.Vector2(-u.y, u.x)
    tip = min(tip, d.length() * 0.8)
    base = end - u * tip
    pygame.draw.line(surface, color, start, end, width)
    pygame.draw.polygon(surface, color, [end, base + side * tip * .48, base - side * tip * .48])


class Particle:
    def __init__(self, i):
        self.i = i
        global S
        # Square-root sampling distributes particles uniformly by area.
        r = math.sqrt(random.uniform(0.18**2, (R - 0.06)**2))
        a = random.uniform(0, math.tau)
        self.pos = pygame.Vector2(r * math.cos(a), r * math.sin(a))
        self.history = deque([self.pos.copy()], maxlen=TRAIL)
        self.color = (135, 206, 250)

    def update(self, dt, omega):
        # Fourth-order Runge-Kutta integration of dr/dt = F(r).
        p = self.pos
        k1 = field(p, omega)
        k2 = field(p + k1 * dt / 2, omega)
        k3 = field(p + k2 * dt / 2, omega)
        k4 = field(p + k3 * dt, omega)
        self.pos = p + (k1 + 2*k2 + 2*k3 + k4) * dt / 6
        self.history.append(self.pos.copy())
        if self.pos.length() >= R - 0.05:
            r = math.sqrt(random.uniform(0.18**2, (R - 0.06)**2))
            a = random.uniform(0, math.tau)
            self.pos = pygame.Vector2(r * math.cos(a), r * math.sin(a))
            self.history.clear()
            self.history.append(self.pos.copy())

    def draw(self, surface, show_tip):
        points = [screen_pos(p) for p in self.history]
        for j in range(1, len(points)):
            fade = .15 + .85 * j / (len(points) - 1)
            color = tuple(round(b + (c-b)*fade) for b,c in zip(SMOKE,self.color))
            pygame.draw.aaline(surface, color, points[j-1], points[j])
        if show_tip and len(points) > 1:
            d = points[-1] - points[-2]
            if d.length_squared() > 0.0001:
                arrow(surface, points[-1] - d.normalize()*8, points[-1], BLUE, tip=5)


def draw_field(surface, omega):
    for i in range(-7, 8):
        for j in range(-7, 8):
            p = pygame.Vector2(i * .4, j * .4)
            v = field(p, omega)
            if v.length_squared() == 0:
                continue
            # Scale vector length for visibility, but preserve direction.
            d = v.normalize() * min(v.length() * .13, .28)
            arrow(surface, screen_pos(p), screen_pos(p+d), BLUE, tip=5)


async def main():
    global R
    global S
    global move
    global CENTER
    global R_max
    SMOKE = (0, 0, 0)
    end = False
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption('Garen E | Vector Field Simulator')
    clock = pygame.time.Clock()
    font = pygame.font.SysFont('arial', 23)
    small = pygame.font.SysFont('arial', 17)
    particles = []
    active = False
    duration = 10
    elasped = 0.0
    omega = 1.0
    show_field = False
    show_tips = True
    paused = False
    running = True
    f6count = 0
    while running:
        dt = min(clock.tick(FPS) / 1000, .03)
        keys = pygame.key.get_pressed()
        if keys[pygame.K_DOWN]:
            CENTER.y += move *dt

        if keys[pygame.K_RIGHT]:
            CENTER.x += move * dt

        if keys[pygame.K_UP]:
            CENTER.y -= move * dt

        if keys[pygame.K_LEFT]:
            CENTER.x -= move * dt

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return
                elif event.key == pygame.K_F2:
                    end = True
                elif event.key == pygame.K_F3:
                    R *= 1.5
                    for particle in particles:
                        particle.pos *= 1.5

                        for p in particle.history:
                            p *= 1.5

                elif event.key == pygame.K_F4:
                    R /= 1.5
                    for particle in particles:
                        particle.pos /= 1.5

                        for p in particle.history:
                            p*=1.5
                elif event.key == pygame.K_F1:
                    if not active:
                        end = False
                        R = R_start
                        active = True
                        elapsed = 0.0
                        particles = [Particle(i) for i in range(N)]
                elif event.key == pygame.K_F6:
                    if f6count %2 == 0:
                        show_field = True
                    else:
                        show_field = False
                    f6count += 1
                
        if active and not paused:
            elapsed += dt
            if end:
                active = False
                particles.clear()
        screen.fill(BG)
        if active:
            smoke = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            pygame.draw.circle(smoke, (252, 28, 0, 140), CENTER, round(R * SCALE))
            pygame.draw.circle(smoke, (36, 100, 255), CENTER, round(10))
            screen.blit(smoke, (0, 0))

            for i, particle in enumerate(particles):
                if not paused:
                    particle.update(dt, omega)
                particle.draw(screen, show_tips)
            if show_field:
                draw_field(screen, omega)
        screen.blit(font.render('VIKTOR/ R-Arcane Storm', True, (27, 195, 242)), (24, 20))
        info = f'F(x, y) = {omega:g}((-y, x) / (x*x + y*y + 0.3))      Curl = {2*omega:g} (inside)'
        screen.blit(font.render(info, True, GOLD[-1]), (24, HEIGHT-65))
        help_text = 'F1: Start, UP/DOWN/LEFT/RIGHT: Movement, F2: End, F3: Enlarge the Circle, F4: Shrink the Circle, F6: Show Vector Field    ESC: Back To Main Menu'
        screen.blit(small.render(help_text, True, GOLD[-1]), (24, HEIGHT-30))
        pygame.display.flip()
        await asyncio.sleep(0)
    pygame.quit()


if __name__ == '__main__':
    asyncio.run(main())