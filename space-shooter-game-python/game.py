"""Orbit Watch, a keyboard arcade game drawn entirely with Pygame."""
import math
import random
import pygame as pg

W, H = 720, 820
ICE, CYAN = (232, 247, 255), (76, 236, 242)
CORAL, GOLD = (255, 103, 123), (255, 202, 115)
NAVY, DIM = (10, 16, 39), (157, 179, 212)


class Game:
    """The simulation is separate from drawing so it can be tested directly."""
    def __init__(self):
        self.ship = pg.Vector2(W / 2, H - 70)
        self.shots = []
        self.enemies = []
        self.sparks = []
        self.score = 0
        self.lives = 3
        self.cooldown = 0
        self.spawn = 0.6
        self.shield = 0
        self.state = "ready"

    def key(self, key):
        if key == pg.K_RETURN and self.state in ("ready", "over"):
            self.__init__()
            self.state = "playing"
        elif key == pg.K_p and self.state in ("playing", "paused"):
            self.state = "paused" if self.state == "playing" else "playing"

    def burst(self, position, color):
        for _ in range(16):
            velocity = pg.Vector2(random.uniform(40, 210), 0).rotate(random.randrange(360))
            self.sparks.append((position.copy(), velocity, 0.36, color))

    def update(self, dt, direction, firing):
        if self.state != "playing":
            return
        self.cooldown -= dt
        self.spawn -= dt
        self.shield = max(0, self.shield - dt)
        if direction.length_squared():
            self.ship += direction.normalize() * 335 * dt
        self.ship.x = max(24, min(W - 24, self.ship.x))
        self.ship.y = max(104, min(H - 36, self.ship.y))

        if firing and self.cooldown <= 0:
            self.shots.append(self.ship + (0, -20))
            self.cooldown = 0.16
        if self.spawn <= 0:
            self.enemies.append(pg.Vector2(random.randint(30, W - 30), 44))
            self.spawn = max(0.35, 1.03 - self.score / 1600)

        for shot in self.shots:
            shot.y -= 650 * dt
        self.shots = [shot for shot in self.shots if shot.y > 0]

        # Build a new list so a destroyed enemy cannot hit the player too.
        survivors = []
        for enemy in self.enemies:
            enemy.y += min(330, 125 + self.score * 0.22) * dt
            hit = next((s for s in self.shots if s.distance_to(enemy) <= 22), None)
            if hit is not None:
                self.shots.remove(hit)
                self.score += 10
                self.burst(enemy, GOLD)
            elif enemy.y > H + 18 or enemy.distance_to(self.ship) <= 32:
                if self.shield <= 0:
                    self.lives -= 1
                    self.shield = 1.1
                    self.burst(self.ship, CYAN)
                    if self.lives == 0:
                        self.state = "over"
                        break
            else:
                survivors.append(enemy)
        self.enemies = survivors
        self.sparks = [(pos + v * dt, v, life - dt, color)
                       for pos, v, life, color in self.sparks if life > dt]


def backdrop():
    """Paint the distant planet and rings once, outside the game loop."""
    sky = pg.Surface((W, H))
    for y in range(H):
        pg.draw.line(sky, (8 + y // 75, 13 + y // 120, 34 + y // 36), (0, y), (W, y))
    planet = pg.Surface((520, 390), pg.SRCALPHA)
    pg.draw.ellipse(planet, (57, 59, 111), (9, 139, 502, 112), 9)
    for radius in range(157, 0, -1):
        t = radius / 157
        color = (int(19 + 33*t**4), int(24 + 38*t**4), int(56 + 61*t**4))
        pg.draw.circle(planet, color, (260, 195), radius)
    for offset in (0, 12, 16):
        pg.draw.arc(planet, (74, 77, 136), (9+offset, 139+offset//2, 502-2*offset, 112-offset),
                    math.pi, 2*math.pi, 3)
    sky.blit(pg.transform.rotate(planet, 22), (146, -45))
    return sky


def craft(screen, pos, enemy=False):
    """Draw a ship from local coordinates relative to its center."""
    def shape(color, points):
        pg.draw.polygon(screen, color, [pos + point for point in points])
    if enemy:
        shape(CORAL, [(-22,-13), (-9,-4), (9,-4), (22,-13), (15,10), (0,17), (-15,10)])
        shape((105,34,79), [(-14,-3), (0,2), (14,-3), (0,13)])
        pg.draw.circle(screen, GOLD, pos, 5)
    else:
        shape(CYAN, [(-6,12), (6,12), (0,26)])
        shape((61,140,221), [(-23,18), (0,-15), (23,18), (0,11)])
        shape(ICE, [(-11,15), (0,-25), (11,15), (0,10)])
        shape((32,90,153), [(-4,5), (0,-10), (4,5)])


class View:
    def __init__(self, screen):
        self.screen = screen
        self.sky = backdrop()
        self.fonts = {size: pg.font.Font(None, size) for size in (22, 30, 64)}
        rng = random.Random(8)
        self.stars = [(rng.randrange(W), rng.randrange(H), rng.choice((1, 2, 3)))
                      for _ in range(140)]

    def text(self, value, size, color, x, y):
        image = self.fonts[size].render(value, True, color)
        self.screen.blit(image, image.get_rect(center=(x, y)))

    def draw(self, game, time):
        screen = self.screen
        screen.blit(self.sky, (0, 0))
        for x, y, layer in self.stars:
            pg.draw.circle(screen, (52*layer, 65*layer, 84*layer),
                           (x, int(y + time * 15 * layer) % H), 2 if layer == 3 else 1)
        for shot in game.shots:
            pg.draw.line(screen, CYAN, shot, shot + (0, 14), 4)
        for enemy in game.enemies:
            craft(screen, enemy, True)
        for pos, _, life, color in game.sparks:
            pg.draw.circle(screen, color, pos, int(life * 9) + 1)
        if game.lives:
            craft(screen, game.ship)
            if game.shield:
                pg.draw.circle(screen, CYAN, game.ship, 32, 2)

        pg.draw.rect(screen, NAVY, (0, 0, W, 62))
        pg.draw.line(screen, (55, 79, 115), (0, 62), (W, 62))
        self.text("ORBIT  /  WATCH", 22, CYAN, 95, 32)
        self.text(f"SCORE   {game.score:05d}", 30, ICE, W//2, 32)
        self.text(f"LIVES   {game.lives}", 22, GOLD, W-74, 32)
        if game.state == "playing":
            return
        title, subtitle, action = {
            "ready": ("ORBIT WATCH", "Move with arrows or WASD. Hold Space to fire.", "ENTER   /   START"),
            "paused": ("PAUSED", "Keep enemy ships from reaching the bottom.", "P   /   RESUME"),
            "over": ("GAME OVER", f"Final score   {game.score}", "ENTER   /   PLAY AGAIN")
        }[game.state]
        pg.draw.rect(screen, NAVY, (93, 310, 534, 217), border_radius=14)
        pg.draw.rect(screen, (65, 87, 139), (93, 310, 534, 217), 2, border_radius=14)
        self.text(title, 64, ICE, W//2, 369)
        self.text(subtitle, 22, DIM, W//2, 422)
        self.text(action, 30, CYAN, W//2, 477)
        self.text("P   Pause      /      Esc   Quit", 22, DIM, W//2, 570)


def main():
    pg.display.init()
    pg.font.init()
    # Fit smaller laptop screens without changing the collision coordinates.
    desktop = pg.display.get_desktop_sizes()[0]
    scale = min(1.0, desktop[0] * 0.90 / W, desktop[1] * 0.85 / H)
    window = pg.display.set_mode((int(W * scale), int(H * scale)), pg.RESIZABLE)
    screen = pg.Surface((W, H))
    pg.display.set_caption("Orbit Watch | Space Shooter")
    view, game = View(screen), Game()
    clock = pg.time.Clock()
    time = 0
    running = True
    while running:
        # Limit long frames to keep bullets from jumping through enemies.
        dt = min(clock.tick(60) / 1000, 1 / 30)
        for event in pg.event.get():
            if event.type == pg.QUIT:
                running = False
            elif event.type == pg.KEYDOWN:
                if event.key == pg.K_ESCAPE:
                    running = False
                else:
                    game.key(event.key)
            elif event.type == pg.WINDOWFOCUSLOST and game.state == "playing":
                game.state = "paused"
        keys = pg.key.get_pressed()
        dx = int(keys[pg.K_RIGHT] or keys[pg.K_d]) - int(keys[pg.K_LEFT] or keys[pg.K_a])
        dy = int(keys[pg.K_DOWN] or keys[pg.K_s]) - int(keys[pg.K_UP] or keys[pg.K_w])
        game.update(dt, pg.Vector2(dx, dy), keys[pg.K_SPACE])
        if game.state != "paused":
            time += dt
        view.draw(game, time)
        viewport = screen.get_rect().fit(window.get_rect())
        window.fill(NAVY)
        window.blit(pg.transform.smoothscale(screen, viewport.size), viewport)
        pg.display.flip()
    pg.quit()


if __name__ == "__main__":
    main()
