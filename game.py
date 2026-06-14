import pygame
import random
import math
import sys
import time

pygame.init()
pygame.mixer.init(44100, -16, 2, 512)

SW, SH = 1024, 768
TILE = 20
FPS = 60
PI = math.pi
TAU = math.pi * 2

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (100, 100, 100)
DARK_GRAY = (40, 40, 40)
LIGHT_GRAY = (160, 160, 170)
BG = (10, 8, 15)

RED = (220, 50, 50)
DARK_RED = (140, 30, 30)
BLOOD_RED = (100, 15, 15)
GREEN = (50, 200, 70)
DARK_GREEN = (30, 120, 40)
BLUE = (60, 110, 220)
LIGHT_BLUE = (120, 180, 255)
DARK_BLUE = (30, 50, 120)
YELLOW = (255, 220, 50)
GOLD = (255, 200, 50)
DARK_GOLD = (180, 140, 30)
PURPLE = (150, 50, 200)
DARK_PURPLE = (80, 40, 100)
DEEP_PURPLE = (50, 20, 70)
ORANGE = (255, 140, 50)
DARK_ORANGE = (180, 90, 30)
PINK = (255, 180, 200)
LIGHT_PINK = (255, 210, 225)
SILVER = (180, 190, 200)
BONE = (200, 195, 185)
CYAN = (80, 220, 220)
DARK_CYAN = (40, 120, 120)
BROWN = (120, 80, 40)
DARK_BROWN = (70, 45, 25)
SKIN = (235, 200, 170)
DARK_SKIN = (200, 165, 130)
HAIR_BROWN = (100, 70, 40)
HAIR_BLONDE = (230, 200, 80)

ICE_BLUE = (160, 220, 255)
DARK_ICE = (80, 140, 200)
FROST = (200, 240, 255)
POISON_GREEN = (80, 200, 40)
DARK_POISON = (40, 120, 20)
GHOST_WHITE = (220, 220, 240)
GHOST_BLUE = (150, 170, 220)
FIRE_RED = (255, 80, 30)
FIRE_ORANGE = (255, 160, 40)
DEMON_RED = (180, 30, 30)
DEMON_DARK = (100, 15, 15)
GOLEM_GRAY = (140, 135, 125)
GOLEM_DARK = (90, 85, 75)
SPIDER_BROWN = (80, 50, 30)
SPIDER_DARK = (50, 30, 15)
NECRO_GREEN = (100, 180, 80)
NECRO_DARK = (40, 80, 30)
CRYSTAL_BLUE = (100, 160, 255)
CRYSTAL_PINK = (255, 100, 200)
LAVA_ORANGE = (255, 120, 30)
EMERALD = (50, 200, 100)
RUBY = (200, 30, 60)

MENU, HOW_TO_PLAY, INTRO, MAP_OVERVIEW, PLAYING, BOSS_INTRO, DEAD, WIN, PAUSED, SHOP = range(10)

FLOOR_NORMAL = 1
FLOOR_CRACKED = 2
FLOOR_MOSSY = 3
FLOOR_BLOODY = 4
FLOOR_WATER = 5
FLOOR_LAVA = 6
WALL = 0
WALL_TORCH = 7
WALL_CHAIN = 8
WALL_SKULL = 9
WALL_BANNER = 10
WALL_CRYSTAL = 11
WALL_VINE = 12
FLOOR_ICE = 13
FLOOR_POISON = 14

WALL_TYPES = frozenset({WALL, WALL_TORCH, WALL_CHAIN, WALL_SKULL, WALL_BANNER, WALL_CRYSTAL, WALL_VINE})


def clamp(v, lo=0, hi=255):
    return max(lo, min(hi, int(v)))


def make_beep(freq=440, dur=0.1, vol=0.3):
    sr = 44100
    n = int(sr * dur)
    buf = bytearray(n * 4)
    for i in range(n):
        t = i / sr
        env = max(0, 1 - t / dur)
        val = int(vol * 32767 * env * math.sin(2 * PI * freq * t))
        val = max(-32768, min(32767, val))
        lo_b = val & 0xFF
        hi_b = (val >> 8) & 0xFF
        buf[i * 4] = lo_b
        buf[i * 4 + 1] = hi_b
        buf[i * 4 + 2] = lo_b
        buf[i * 4 + 3] = hi_b
    snd = pygame.mixer.Sound(buffer=bytes(buf))
    return snd


try:
    snd_hit = make_beep(200, 0.08, 0.2)
    snd_kill = make_beep(500, 0.15, 0.2)
    snd_pickup = make_beep(800, 0.1, 0.15)
    snd_levelup = make_beep(1000, 0.3, 0.2)
    snd_dash = make_beep(300, 0.1, 0.15)
    snd_hurt = make_beep(150, 0.12, 0.2)
    snd_swing = make_beep(350, 0.06, 0.1)
    snd_fireball = make_beep(250, 0.15, 0.2)
    snd_ice = make_beep(900, 0.12, 0.15)
    snd_shield = make_beep(600, 0.1, 0.1)
    snd_arrow = make_beep(700, 0.08, 0.15)
    snd_bomb = make_beep(120, 0.25, 0.25)
    snd_poison = make_beep(180, 0.1, 0.1)
    snd_summon = make_beep(220, 0.2, 0.15)
    snd_charge = make_beep(400, 0.2, 0.2)
    snd_shop = make_beep(650, 0.12, 0.12)
    snd_freeze = make_beep(850, 0.15, 0.1)
except Exception:
    snd_hit = snd_kill = snd_pickup = snd_levelup = snd_dash = snd_hurt = snd_swing = None
    snd_fireball = snd_ice = snd_shield = snd_arrow = snd_bomb = snd_poison = None
    snd_summon = snd_charge = snd_shop = snd_freeze = None


def play_snd(snd):
    if snd:
        try:
            snd.play()
        except Exception:
            pass


class Decoration:
    def __init__(self, x, y, kind):
        self.x, self.y = x, y
        self.kind = kind
        self.anim = random.random() * TAU
        self.variant = random.randint(0, 3)


class Dungeon:
    def __init__(self, floor=1):
        self.W, self.H = 55, 55
        self.tiles = [[WALL] * self.W for _ in range(self.H)]
        self.rooms = []
        self.floor = floor
        self.decorations = []
        self.traps = []
        self.chests = []
        self.doors = []
        self._gen()
        self._decorate()

    def _gen(self):
        gen = [self._gen_crypt, self._gen_catacombs, self._gen_caverns,
               self._gen_frozen, self._gen_demon_lair]
        gen[min(self.floor - 1, 4)]()
        self._add_room_features()

    def _carve(self, gx, gy, tile=FLOOR_NORMAL):
        if 1 <= gx < self.W - 1 and 1 <= gy < self.H - 1:
            self.tiles[gy][gx] = tile

    def _carve_rect(self, x, y, w, h, tile=FLOOR_NORMAL):
        for ry in range(y, y + h):
            for rx in range(x, x + w):
                self._carve(rx, ry, tile)

    def _carve_circle(self, cx, cy, r, tile=FLOOR_NORMAL):
        rsq = r * r
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                if dx * dx + dy * dy <= rsq:
                    self._carve(cx + dx, cy + dy, tile)

    def _carve_diamond(self, cx, cy, r, tile=FLOOR_NORMAL):
        for dy in range(-r, r + 1):
            span = r - abs(dy)
            for dx in range(-span, span + 1):
                self._carve(cx + dx, cy + dy, tile)

    def _try_room(self, x, y, w, h, pad=3):
        if x < 2 or y < 2 or x + w >= self.W - 1 or y + h >= self.H - 1:
            return False
        rect = pygame.Rect(x, y, w, h)
        if any(rect.inflate(pad, pad).colliderect(pygame.Rect(*r)) for r in self.rooms):
            return False
        self.rooms.append((x, y, w, h))
        return True

    def _add_pillars(self, room, style="corners"):
        rx, ry, rw, rh = room
        if style == "corners" and rw >= 7 and rh >= 7:
            for px, py in [(rx + 1, ry + 1), (rx + rw - 2, ry + 1),
                           (rx + 1, ry + rh - 2), (rx + rw - 2, ry + rh - 2)]:
                if 1 <= px < self.W - 1 and 1 <= py < self.H - 1:
                    self.tiles[py][px] = WALL
        elif style == "rows" and rw >= 9 and rh >= 6:
            for py in range(ry + 2, ry + rh - 2, 3):
                if 1 <= py < self.H - 1:
                    if 1 <= rx + 1 < self.W - 1:
                        self.tiles[py][rx + 1] = WALL
                    if 1 <= rx + rw - 2 < self.W - 1:
                        self.tiles[py][rx + rw - 2] = WALL
        elif style == "center" and rw >= 7 and rh >= 7:
            cx, cy = rx + rw // 2, ry + rh // 2
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nx, ny = cx + dx, cy + dy
                if 1 <= nx < self.W - 1 and 1 <= ny < self.H - 1:
                    self.tiles[ny][nx] = WALL

    def _corr(self, r1, r2, cw=0):
        x1, y1 = r1[0] + r1[2] // 2, r1[1] + r1[3] // 2
        x2, y2 = r2[0] + r2[2] // 2, r2[1] + r2[3] // 2
        if cw <= 0:
            cw = random.randint(1, 2)
        if random.random() < 0.5:
            for x in range(min(x1, x2), max(x1, x2) + 1):
                for d in range(-cw + 1, cw):
                    yy = y1 + d
                    if 0 <= yy < self.H:
                        self.tiles[yy][x] = FLOOR_NORMAL
            for y in range(min(y1, y2), max(y1, y2) + 1):
                for d in range(-cw + 1, cw):
                    xx = x2 + d
                    if 0 <= xx < self.W:
                        self.tiles[y][xx] = FLOOR_NORMAL
        else:
            for y in range(min(y1, y2), max(y1, y2) + 1):
                for d in range(-cw + 1, cw):
                    xx = x1 + d
                    if 0 <= xx < self.W:
                        self.tiles[y][xx] = FLOOR_NORMAL
            for x in range(min(x1, x2), max(x1, x2) + 1):
                for d in range(-cw + 1, cw):
                    yy = y2 + d
                    if 0 <= yy < self.H:
                        self.tiles[yy][x] = FLOOR_NORMAL

    def _winding_corr(self, r1, r2, cw=1):
        x1, y1 = r1[0] + r1[2] // 2, r1[1] + r1[3] // 2
        x2, y2 = r2[0] + r2[2] // 2, r2[1] + r2[3] // 2
        cx, cy = x1, y1
        limit = abs(x2 - x1) + abs(y2 - y1) + 40
        for _ in range(limit):
            if cx == x2 and cy == y2:
                break
            for d in range(-cw + 1, cw):
                self._carve(cx + d, cy)
                self._carve(cx, cy + d)
            if random.random() < 0.65:
                if abs(cx - x2) >= abs(cy - y2):
                    cx += 1 if cx < x2 else -1
                else:
                    cy += 1 if cy < y2 else -1
            else:
                if abs(cx - x2) >= abs(cy - y2):
                    cy = max(1, min(self.H - 2, cy + random.choice([-1, 1])))
                else:
                    cx = max(1, min(self.W - 2, cx + random.choice([-1, 1])))

    def _order_rooms(self):
        if len(self.rooms) < 3:
            return
        r0 = self.rooms[0]
        sx, sy = r0[0] + r0[2] // 2, r0[1] + r0[3] // 2
        best_i, best_d = 1, 0
        for i in range(1, len(self.rooms)):
            r = self.rooms[i]
            d = abs(r[0] + r[2] // 2 - sx) + abs(r[1] + r[3] // 2 - sy)
            if d > best_d:
                best_d, best_i = d, i
        farthest = self.rooms[best_i]
        remaining = list(self.rooms[1:])
        remaining.remove(farthest)
        ordered = [self.rooms[0]]
        cx, cy = sx, sy
        while remaining:
            best_j, best_md = 0, float('inf')
            for j, r in enumerate(remaining):
                d = abs(r[0] + r[2] // 2 - cx) + abs(r[1] + r[3] // 2 - cy)
                if d < best_md:
                    best_md, best_j = d, j
            chosen = remaining.pop(best_j)
            ordered.append(chosen)
            cx = chosen[0] + chosen[2] // 2
            cy = chosen[1] + chosen[3] // 2
        ordered.append(farthest)
        self.rooms = ordered

    def _add_room_features(self):
        for i, room in enumerate(self.rooms):
            if i == 0 or i == len(self.rooms) - 1:
                continue
            rx, ry, rw, rh = room
            if rw < 7 or rh < 7:
                continue
            cx, cy = rx + rw // 2, ry + rh // 2
            feat = random.random()
            if feat < 0.2:
                pr = min(rw, rh) // 4
                if self.floor <= 2:
                    self._carve_circle(cx, cy, pr, FLOOR_WATER)
                elif self.floor == 4:
                    self._carve_circle(cx, cy, pr, FLOOR_ICE)
                else:
                    self._carve_circle(cx, cy, pr, FLOOR_LAVA)
            elif feat < 0.35 and rw >= 9 and rh >= 9:
                tile = FLOOR_WATER if self.floor <= 3 else FLOOR_ICE if self.floor == 4 else FLOOR_LAVA
                for mx in range(rx + 1, rx + rw - 1):
                    self._carve(mx, ry + 1, tile)
                    self._carve(mx, ry + rh - 2, tile)
                for my in range(ry + 2, ry + rh - 2):
                    self._carve(rx + 1, my, tile)
                    self._carve(rx + rw - 2, my, tile)
            elif feat < 0.5 and rw >= 8 and rh >= 8:
                pr = min(rw, rh) // 3
                for ai in range(4):
                    a = math.pi * 2 * ai / 4 + math.pi / 4
                    px = cx + int(pr * math.cos(a))
                    py = cy + int(pr * math.sin(a))
                    if 1 <= px < self.W - 1 and 1 <= py < self.H - 1:
                        self.tiles[py][px] = WALL

    # ---- Floor 1: Ancient Crypt ----
    def _gen_crypt(self):
        hw, hh = random.randint(9, 12), random.randint(7, 9)
        hx, hy = random.randint(3, 12), random.randint(3, 12)
        self._carve_rect(hx, hy, hw, hh)
        self.rooms.append((hx, hy, hw, hh))
        self._add_pillars(self.rooms[0], "corners")
        shapes = ["rect", "rect", "cross", "rect", "L", "rect", "rect", "cross"]
        for si in range(8):
            for _ in range(300):
                w, h = random.randint(5, 11), random.randint(5, 9)
                x = random.randint(2, self.W - w - 2)
                y = random.randint(2, self.H - h - 2)
                if self._try_room(x, y, w, h, pad=2):
                    shape = shapes[si % len(shapes)]
                    if shape == "cross" and w >= 7 and h >= 7:
                        cx, cy = x + w // 2, y + h // 2
                        aw, ah = w // 3, h // 3
                        self._carve_rect(x, cy - ah, w, ah * 2 + 1)
                        self._carve_rect(cx - aw, y, aw * 2 + 1, h)
                    elif shape == "L":
                        hw2, hh2 = max(3, w // 2), max(3, h // 2)
                        corner = random.randint(0, 3)
                        if corner == 0:
                            self._carve_rect(x, y, w, hh2)
                            self._carve_rect(x, y, hw2, h)
                        elif corner == 1:
                            self._carve_rect(x, y, w, hh2)
                            self._carve_rect(x + w - hw2, y, hw2, h)
                        elif corner == 2:
                            self._carve_rect(x, y + h - hh2, w, hh2)
                            self._carve_rect(x, y, hw2, h)
                        else:
                            self._carve_rect(x, y + h - hh2, w, hh2)
                            self._carve_rect(x + w - hw2, y, hw2, h)
                    else:
                        self._carve_rect(x, y, w, h)
                    if w >= 8 and h >= 7 and random.random() < 0.35:
                        self._add_pillars(self.rooms[-1], random.choice(["corners", "rows"]))
                    break
        self._order_rooms()
        for i in range(1, len(self.rooms)):
            self._corr(self.rooms[i - 1], self.rooms[i], cw=random.randint(1, 2))

    # ---- Floor 2: Flooded Catacombs ----
    def _gen_catacombs(self):
        spine_y = self.H // 2
        for x in range(4, self.W - 4):
            for d in range(-1, 2):
                self._carve(x, spine_y + d)
        ew, eh = 7, 6
        ex, ey = 4, spine_y - eh // 2
        self._carve_rect(ex, ey, ew, eh)
        self.rooms.append((ex, ey, ew, eh))
        for si in range(10):
            for _ in range(300):
                w, h = random.randint(4, 7), random.randint(4, 7)
                x = random.randint(4, self.W - w - 4)
                if si % 2 == 0:
                    y = random.randint(3, max(3, spine_y - h - 2))
                else:
                    y = random.randint(spine_y + 3, max(spine_y + 3, self.H - h - 3))
                if self._try_room(x, y, w, h, pad=2):
                    cx, cy = x + w // 2, y + h // 2
                    if random.random() < 0.3:
                        self._carve_circle(cx, cy, min(w, h) // 2)
                    else:
                        self._carve_rect(x, y, w, h)
                    break
        self._order_rooms()
        for i in range(1, len(self.rooms)):
            self._corr(self.rooms[i - 1], self.rooms[i], cw=1)
        wy = spine_y + random.choice([-5, 5])
        for x in range(8, self.W - 8):
            if random.random() < 0.85:
                self._carve(x, wy, FLOOR_WATER)
                if random.random() < 0.5:
                    self._carve(x, wy + 1, FLOOR_WATER)

    # ---- Floor 3: Spider Caverns (cellular automata) ----
    def _gen_caverns(self):
        for gy in range(1, self.H - 1):
            for gx in range(1, self.W - 1):
                self.tiles[gy][gx] = FLOOR_NORMAL if random.random() < 0.47 else WALL
        for _ in range(5):
            new = [[WALL] * self.W for _ in range(self.H)]
            for gy in range(1, self.H - 1):
                for gx in range(1, self.W - 1):
                    walls = sum(1 for dy2 in range(-1, 2) for dx2 in range(-1, 2)
                                if self.tiles[gy + dy2][gx + dx2] in WALL_TYPES)
                    new[gy][gx] = WALL if walls >= 5 else FLOOR_NORMAL
            self.tiles = new
        visited = [[False] * self.W for _ in range(self.H)]
        regions = []
        for gy in range(1, self.H - 1):
            for gx in range(1, self.W - 1):
                if not visited[gy][gx] and self.tiles[gy][gx] not in WALL_TYPES:
                    region = []
                    stk = [(gx, gy)]
                    while stk:
                        sx, sy = stk.pop()
                        if visited[sy][sx]:
                            continue
                        visited[sy][sx] = True
                        region.append((sx, sy))
                        for dx2, dy2 in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                            nx, ny = sx + dx2, sy + dy2
                            if 0 < nx < self.W - 1 and 0 < ny < self.H - 1:
                                if not visited[ny][nx] and self.tiles[ny][nx] not in WALL_TYPES:
                                    stk.append((nx, ny))
                    regions.append(region)
        if not regions:
            self._gen_crypt()
            return
        regions.sort(key=len, reverse=True)
        main = set(regions[0])
        for gy in range(self.H):
            for gx in range(self.W):
                if self.tiles[gy][gx] not in WALL_TYPES and (gx, gy) not in main:
                    self.tiles[gy][gx] = WALL
        for reg in regions[1:6]:
            if len(reg) < 20:
                continue
            best_d = 9999
            best_a, best_b = reg[0], list(main)[0]
            for ax, ay in reg[:30]:
                samp = random.sample(list(main), min(50, len(main)))
                for bx, by in samp:
                    d = abs(ax - bx) + abs(ay - by)
                    if d < best_d:
                        best_d, best_a, best_b = d, (ax, ay), (bx, by)
            ra = (best_a[0] - 1, best_a[1] - 1, 3, 3)
            rb = (best_b[0] - 1, best_b[1] - 1, 3, 3)
            self._corr(ra, rb, cw=2)
            for px, py in reg:
                main.add((px, py))
                self.tiles[py][px] = FLOOR_NORMAL
        for _ in range(4):
            pt = random.choice(list(main))
            self._carve_circle(pt[0], pt[1], random.randint(3, 5))
        attempts = 0
        while len(self.rooms) < 13 and attempts < 2000:
            attempts += 1
            gx = random.randint(5, self.W - 6)
            gy = random.randint(5, self.H - 6)
            floors = sum(1 for dy2 in range(-2, 3) for dx2 in range(-2, 3)
                         if 0 <= gy + dy2 < self.H and 0 <= gx + dx2 < self.W
                         and self.tiles[gy + dy2][gx + dx2] not in WALL_TYPES)
            if floors >= 18:
                room = (gx - 2, gy - 2, 5, 5)
                rect = pygame.Rect(*room)
                if not any(rect.inflate(5, 5).colliderect(pygame.Rect(*r)) for r in self.rooms):
                    self.rooms.append(room)
        while len(self.rooms) < 13:
            for _ in range(300):
                cx = random.randint(6, self.W - 7)
                cy = random.randint(6, self.H - 7)
                self._carve_circle(cx, cy, 3)
                room = (cx - 3, cy - 3, 7, 7)
                rect = pygame.Rect(*room)
                if not any(rect.inflate(3, 3).colliderect(pygame.Rect(*r)) for r in self.rooms):
                    self.rooms.append(room)
                    break
            else:
                break
        self._order_rooms()

    # ---- Floor 4: Frozen Depths ----
    def _gen_frozen(self):
        lake_cx, lake_cy = self.W // 4, self.H // 2
        lake_r = 7
        self._carve_circle(lake_cx, lake_cy, lake_r)
        inner = (lake_r - 2) ** 2
        for dy in range(-lake_r, lake_r + 1):
            for dx in range(-lake_r, lake_r + 1):
                if dx * dx + dy * dy <= inner:
                    self._carve(lake_cx + dx, lake_cy + dy, FLOOR_ICE)
        self.rooms.append((lake_cx - lake_r, lake_cy - lake_r, lake_r * 2 + 1, lake_r * 2 + 1))
        for _ in range(4):
            px = lake_cx + random.randint(-lake_r + 3, lake_r - 3)
            py = lake_cy + random.randint(-lake_r + 3, lake_r - 3)
            if (px - lake_cx) ** 2 + (py - lake_cy) ** 2 <= inner:
                if 1 <= px < self.W - 1 and 1 <= py < self.H - 1:
                    self.tiles[py][px] = WALL_CRYSTAL
        for _ in range(14):
            for _ in range(300):
                w, h = random.randint(6, 12), random.randint(6, 10)
                x = random.randint(3, self.W - w - 3)
                y = random.randint(3, self.H - h - 3)
                if self._try_room(x, y, w, h, pad=2):
                    cx, cy = x + w // 2, y + h // 2
                    shape = random.random()
                    if shape < 0.3:
                        self._carve_diamond(cx, cy, min(w, h) // 2)
                    elif shape < 0.5:
                        self._carve_circle(cx, cy, min(w, h) // 2)
                    else:
                        self._carve_rect(x, y, w, h)
                        if w >= 8 and h >= 7 and random.random() < 0.4:
                            self._add_pillars(self.rooms[-1], random.choice(["corners", "center"]))
                    break
        self._order_rooms()
        for i in range(1, len(self.rooms)):
            self._corr(self.rooms[i - 1], self.rooms[i], cw=2)

    # ---- Floor 5: Demon's Lair ----
    def _gen_demon_lair(self):
        mid_x, mid_y = self.W // 2, self.H // 2
        entry_y = self.H - 12
        self._carve_rect(mid_x - 5, entry_y, 11, 8)
        self.rooms.append((mid_x - 5, entry_y, 11, 8))
        arena_r = 9
        self._carve_circle(mid_x, mid_y, arena_r)
        for x in range(3, self.W - 3):
            if abs(x - mid_x) > arena_r + 1:
                self._carve(x, mid_y, FLOOR_LAVA)
                self._carve(x, mid_y + 1, FLOOR_LAVA)
        for y in range(3, self.H - 3):
            if abs(y - mid_y) > arena_r + 1:
                self._carve(mid_x, y, FLOOR_LAVA)
                self._carve(mid_x + 1, y, FLOOR_LAVA)
        throne_w, throne_h = 15, 9
        tx = mid_x - throne_w // 2
        ty = 4
        self._carve_rect(tx, ty, throne_w, throne_h)
        for ox, oy in [(-16, -7), (10, -7), (-16, 4), (10, 4)]:
            gx, gy = mid_x + ox, mid_y + oy
            gw, gh = 7, 7
            if 2 < gx and gx + gw < self.W - 2 and 2 < gy and gy + gh < self.H - 2:
                self._carve_rect(gx, gy, gw, gh)
                self.rooms.append((gx, gy, gw, gh))
                self._add_pillars(self.rooms[-1], "corners")
        for sx, sy, sw, sh in [(5, 8, 6, 5), (self.W - 12, 8, 6, 5),
                                (5, self.H - 14, 6, 5), (self.W - 12, self.H - 14, 6, 5)]:
            if 2 < sx and sx + sw < self.W - 2 and 2 < sy and sy + sh < self.H - 2:
                self._carve_rect(sx, sy, sw, sh)
                self.rooms.append((sx, sy, sw, sh))
        while len(self.rooms) < 14:
            placed = False
            for _ in range(300):
                w, h = random.randint(5, 8), random.randint(5, 7)
                x = random.randint(3, self.W - w - 3)
                y = random.randint(3, self.H - h - 3)
                if self._try_room(x, y, w, h, pad=2):
                    self._carve_rect(x, y, w, h)
                    placed = True
                    break
            if not placed:
                break
        arena_room = (mid_x - arena_r, mid_y - arena_r, arena_r * 2 + 1, arena_r * 2 + 1)
        self.rooms.append(arena_room)
        self.rooms.append((tx, ty, throne_w, throne_h))
        for i in range(1, len(self.rooms)):
            self._corr(self.rooms[i - 1], self.rooms[i], cw=2)
        self._corr(self.rooms[0], self.rooms[-2], cw=3)
        self._corr(self.rooms[-2], self.rooms[-1], cw=3)
        for ai in range(8):
            a = math.pi * 2 * ai / 8
            px = mid_x + int((arena_r - 2) * math.cos(a))
            py = mid_y + int((arena_r - 2) * math.sin(a))
            if 1 <= px < self.W - 1 and 1 <= py < self.H - 1:
                self.tiles[py][px] = WALL_TORCH
        self._add_pillars((tx, ty, throne_w, throne_h), "rows")

    def _decorate(self):
        for gy in range(self.H):
            for gx in range(self.W):
                if self.tiles[gy][gx] == FLOOR_NORMAL:
                    r = random.random()
                    if self.floor == 1:
                        if r < 0.10:
                            self.tiles[gy][gx] = FLOOR_CRACKED
                        elif r < 0.15:
                            self.tiles[gy][gx] = FLOOR_MOSSY
                        elif r < 0.18:
                            self.tiles[gy][gx] = FLOOR_BLOODY
                    elif self.floor == 2:
                        if r < 0.06:
                            self.tiles[gy][gx] = FLOOR_CRACKED
                        elif r < 0.14:
                            self.tiles[gy][gx] = FLOOR_MOSSY
                        elif r < 0.16:
                            self.tiles[gy][gx] = FLOOR_BLOODY
                        elif r < 0.22:
                            self.tiles[gy][gx] = FLOOR_WATER
                    elif self.floor == 3:
                        if r < 0.05:
                            self.tiles[gy][gx] = FLOOR_CRACKED
                        elif r < 0.18:
                            self.tiles[gy][gx] = FLOOR_MOSSY
                        elif r < 0.22:
                            self.tiles[gy][gx] = FLOOR_WATER
                        elif r < 0.24:
                            self.tiles[gy][gx] = FLOOR_LAVA
                    elif self.floor == 4:
                        if r < 0.04:
                            self.tiles[gy][gx] = FLOOR_CRACKED
                        elif r < 0.07:
                            self.tiles[gy][gx] = FLOOR_MOSSY
                        elif r < 0.20:
                            self.tiles[gy][gx] = FLOOR_ICE
                        elif r < 0.23:
                            self.tiles[gy][gx] = FLOOR_WATER
                    else:
                        if r < 0.06:
                            self.tiles[gy][gx] = FLOOR_CRACKED
                        elif r < 0.10:
                            self.tiles[gy][gx] = FLOOR_BLOODY
                        elif r < 0.16:
                            self.tiles[gy][gx] = FLOOR_LAVA
                        elif r < 0.20:
                            self.tiles[gy][gx] = FLOOR_POISON
                elif self.tiles[gy][gx] == WALL:
                    has_floor_neighbor = False
                    for dx2, dy2 in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
                        nx, ny = gx + dx2, gy + dy2
                        if 0 <= nx < self.W and 0 <= ny < self.H and self.tiles[ny][nx] not in WALL_TYPES:
                            has_floor_neighbor = True
                            break
                    if has_floor_neighbor:
                        wr = random.random()
                        if self.floor <= 2:
                            if wr < 0.08:
                                self.tiles[gy][gx] = WALL_TORCH
                            elif wr < 0.12:
                                self.tiles[gy][gx] = WALL_CHAIN
                            elif wr < 0.15:
                                self.tiles[gy][gx] = WALL_SKULL
                            elif wr < 0.17:
                                self.tiles[gy][gx] = WALL_BANNER
                        elif self.floor == 3:
                            if wr < 0.06:
                                self.tiles[gy][gx] = WALL_TORCH
                            elif wr < 0.10:
                                self.tiles[gy][gx] = WALL_VINE
                            elif wr < 0.12:
                                self.tiles[gy][gx] = WALL_SKULL
                            elif wr < 0.16:
                                self.tiles[gy][gx] = WALL_VINE
                        elif self.floor == 4:
                            if wr < 0.06:
                                self.tiles[gy][gx] = WALL_TORCH
                            elif wr < 0.12:
                                self.tiles[gy][gx] = WALL_CRYSTAL
                            elif wr < 0.14:
                                self.tiles[gy][gx] = WALL_CHAIN
                        else:
                            if wr < 0.12:
                                self.tiles[gy][gx] = WALL_TORCH
                            elif wr < 0.16:
                                self.tiles[gy][gx] = WALL_SKULL
                            elif wr < 0.20:
                                self.tiles[gy][gx] = WALL_BANNER
                            elif wr < 0.22:
                                self.tiles[gy][gx] = WALL_CHAIN

        for room in self.rooms:
            rx, ry, rw, rh = room
            n_deco = random.randint(1, 3 + self.floor // 2)
            for _ in range(n_deco):
                dx2 = random.randint(rx + 1, max(rx + 1, rx + rw - 2))
                dy2 = random.randint(ry + 1, max(ry + 1, ry + rh - 2))
                if self.floor == 1:
                    decos = ["bones", "rubble", "cobweb", "barrel", "crate"]
                elif self.floor == 2:
                    decos = ["bones", "rubble", "cobweb", "mushroom", "bloodpool", "barrel"]
                elif self.floor == 3:
                    decos = ["cobweb", "cobweb", "mushroom", "bones", "rubble", "bloodpool"]
                elif self.floor == 4:
                    decos = ["crystal", "icicle", "rubble", "cobweb", "statue", "barrel"]
                else:
                    decos = ["demon_skull", "fire_pit", "dark_crystal", "lava_pool", "bones", "bloodpool", "rubble"]
                kind = random.choice(decos)
                self.decorations.append(Decoration(dx2 * TILE + TILE // 2, dy2 * TILE + TILE // 2, kind))

            if random.random() < 0.25:
                ttx = random.randint(rx + 1, max(rx + 1, rx + rw - 2))
                tty = random.randint(ry + 1, max(ry + 1, ry + rh - 2))
                self.traps.append({"x": ttx * TILE + TILE // 2, "y": tty * TILE + TILE // 2,
                                   "active": True, "anim": 0, "triggered": False, "cooldown": 0})

            if random.random() < 0.2:
                chx = random.randint(rx + 1, max(rx + 1, rx + rw - 2))
                chy = random.randint(ry + 1, max(ry + 1, ry + rh - 2))
                self.chests.append({"x": chx * TILE + TILE // 2, "y": chy * TILE + TILE // 2,
                                    "opened": False, "anim": 0, "tier": random.randint(1, 3)})

    def is_wall(self, gx, gy):
        if 0 <= gx < self.W and 0 <= gy < self.H:
            return self.tiles[gy][gx] in WALL_TYPES
        return True

    def is_lava(self, gx, gy):
        if 0 <= gx < self.W and 0 <= gy < self.H:
            return self.tiles[gy][gx] == FLOOR_LAVA
        return False

    def room_center_px(self, idx):
        r = self.rooms[idx]
        return (r[0] + r[2] // 2) * TILE, (r[1] + r[3] // 2) * TILE


class Entity:
    def __init__(self, x, y, kind, color, hp=0, speed=1.0):
        self.x, self.y = float(x), float(y)
        self.kind = kind
        self.color = color
        self.hp = hp
        self.max_hp = hp
        self.speed = speed
        self.alive = True
        self.anim = random.random() * TAU
        self.anim_state = "idle"
        self.hit_timer = 0
        self.atk_cd = 0
        self.move_timer = random.random() * 3
        self.dx, self.dy = 0, 0
        self.facing_x = 1
        self.blink_timer = random.uniform(2, 5)
        self.blinking = False
        self.blink_dur = 0
        self.mouth_state = 0
        self.walk_cycle = 0
        self.death_anim = 0
        self.aggro = False
        self.boss_phase = 1
        self.summon_cd = 0
        self.charge_timer = 0
        self.charging = False
        self.charge_dir = (0, 0)
        self.footstep_timer = 0
        self.shadow_trail = []

    def update(self, dt, px, py, dungeon):
        self.anim += dt * 3
        self.hit_timer = max(0, self.hit_timer - dt)
        self.atk_cd = max(0, self.atk_cd - dt)
        self.summon_cd = max(0, self.summon_cd - dt)

        self.blink_timer -= dt
        if self.blink_timer <= 0 and not self.blinking:
            self.blinking = True
            self.blink_dur = 0.15
        if self.blinking:
            self.blink_dur -= dt
            if self.blink_dur <= 0:
                self.blinking = False
                self.blink_timer = random.uniform(2, 6)

        if not self.alive:
            self.death_anim += dt * 3
            return

        if self.kind not in ("enemy", "ranged", "boss", "bat", "skeleton", "ghost", "spider", "necromancer", "golem", "demon", "frost_lich", "demon_king"):
            return

        dist = math.hypot(px - self.x, py - self.y)
        if dist < 300:
            self.aggro = True
        if not self.aggro:
            return

        old_x, old_y = self.x, self.y
        self.walk_cycle += dt * 8

        if self.kind == "enemy":
            if dist < 250:
                self.anim_state = "walk"
                ang = math.atan2(py - self.y, px - self.x)
                self.facing_x = 1 if px > self.x else -1
                spd = self.speed * TILE * 2.0 * dt
                nx = self.x + math.cos(ang) * spd
                ny = self.y + math.sin(ang) * spd
                gx, gy = int(nx // TILE), int(ny // TILE)
                if not dungeon.is_wall(gx, int(self.y // TILE)):
                    self.x = nx
                if not dungeon.is_wall(int(self.x // TILE), int(ny // TILE)):
                    self.y = ny
            else:
                self.anim_state = "idle"

        elif self.kind == "bat":
            self.anim_state = "fly"
            if dist < 200:
                ang = math.atan2(py - self.y, px - self.x)
                self.facing_x = 1 if px > self.x else -1
                spd = self.speed * TILE * 2.5 * dt
                wobble = math.sin(self.anim * 4) * TILE * 1.5 * dt
                nx = self.x + math.cos(ang) * spd + math.cos(ang + PI / 2) * wobble
                ny = self.y + math.sin(ang) * spd + math.sin(ang + PI / 2) * wobble
                gx, gy = int(nx // TILE), int(ny // TILE)
                if not dungeon.is_wall(gx, gy):
                    self.x, self.y = nx, ny

        elif self.kind == "skeleton":
            if dist < 280:
                self.anim_state = "walk"
                ang = math.atan2(py - self.y, px - self.x)
                self.facing_x = 1 if px > self.x else -1
                spd = self.speed * TILE * 1.5 * dt
                nx = self.x + math.cos(ang) * spd
                ny = self.y + math.sin(ang) * spd
                gx, gy = int(nx // TILE), int(ny // TILE)
                if not dungeon.is_wall(gx, int(self.y // TILE)):
                    self.x = nx
                if not dungeon.is_wall(int(self.x // TILE), int(ny // TILE)):
                    self.y = ny
            else:
                self.anim_state = "idle"

        elif self.kind == "ranged":
            self.move_timer -= dt
            self.facing_x = 1 if px > self.x else -1
            if self.move_timer <= 0:
                self.dx = random.choice([-1, 0, 1]) * self.speed * TILE * 1.5
                self.dy = random.choice([-1, 0, 1]) * self.speed * TILE * 1.5
                self.move_timer = random.uniform(0.5, 1.5)
            nx = self.x + self.dx * dt
            ny = self.y + self.dy * dt
            gx, gy = int(nx // TILE), int(ny // TILE)
            if not dungeon.is_wall(gx, int(self.y // TILE)):
                self.x = nx
            if not dungeon.is_wall(int(self.x // TILE), int(ny // TILE)):
                self.y = ny
            self.anim_state = "idle" if abs(self.dx) < 1 and abs(self.dy) < 1 else "walk"

        elif self.kind == "boss":
            self.facing_x = 1 if px > self.x else -1
            if self.hp < self.max_hp * 0.5:
                self.boss_phase = 2
            if self.hp < self.max_hp * 0.2:
                self.boss_phase = 3

            if self.charging:
                self.charge_timer -= dt
                spd = TILE * 8 * dt
                self.x += self.charge_dir[0] * spd
                self.y += self.charge_dir[1] * spd
                self.shadow_trail.append((self.x, self.y, 0.3))
                if self.charge_timer <= 0:
                    self.charging = False
                    self.atk_cd = 1.5
                gx, gy = int(self.x // TILE), int(self.y // TILE)
                if dungeon.is_wall(gx, gy):
                    self.charging = False
                    self.atk_cd = 2.0
            elif dist < 400:
                self.anim_state = "walk"
                ang = math.atan2(py - self.y, px - self.x)
                spd_mult = 1.2 + self.boss_phase * 0.3
                spd = self.speed * TILE * spd_mult * dt
                nx = self.x + math.cos(ang) * spd
                ny = self.y + math.sin(ang) * spd
                gx, gy = int(nx // TILE), int(ny // TILE)
                if not dungeon.is_wall(gx, int(self.y // TILE)):
                    self.x = nx
                if not dungeon.is_wall(int(self.x // TILE), int(ny // TILE)):
                    self.y = ny

                if self.boss_phase >= 2 and self.atk_cd <= 0 and dist < 250 and random.random() < 0.02:
                    self.charging = True
                    self.charge_timer = 0.4
                    ang2 = math.atan2(py - self.y, px - self.x)
                    self.charge_dir = (math.cos(ang2), math.sin(ang2))

            self.shadow_trail = [(sx, sy, sl - dt) for sx, sy, sl in self.shadow_trail if sl > 0]

        elif self.kind == "ghost":
            self.anim_state = "float"
            if dist < 250:
                ang = math.atan2(py - self.y, px - self.x)
                self.facing_x = 1 if px > self.x else -1
                spd = self.speed * TILE * 2.0 * dt
                wobble_x = math.sin(self.anim * 3) * TILE * 1.0 * dt
                wobble_y = math.cos(self.anim * 2.5) * TILE * 0.8 * dt
                self.x += math.cos(ang) * spd + wobble_x
                self.y += math.sin(ang) * spd + wobble_y

        elif self.kind == "spider":
            if dist < 220:
                self.anim_state = "walk"
                ang = math.atan2(py - self.y, px - self.x)
                self.facing_x = 1 if px > self.x else -1
                spd = self.speed * TILE * 3.0 * dt
                if random.random() < 0.03:
                    strafe = random.choice([-1, 1]) * PI / 2
                    ang += strafe * 0.5
                nx = self.x + math.cos(ang) * spd
                ny = self.y + math.sin(ang) * spd
                gx, gy = int(nx // TILE), int(ny // TILE)
                if not dungeon.is_wall(gx, int(self.y // TILE)):
                    self.x = nx
                if not dungeon.is_wall(int(self.x // TILE), int(ny // TILE)):
                    self.y = ny
            else:
                self.anim_state = "idle"

        elif self.kind == "necromancer":
            self.move_timer -= dt
            self.facing_x = 1 if px > self.x else -1
            if dist < 300 and dist > 120:
                ang = math.atan2(py - self.y, px - self.x)
                spd = self.speed * TILE * 1.0 * dt
                nx = self.x + math.cos(ang) * spd
                ny = self.y + math.sin(ang) * spd
                gx, gy = int(nx // TILE), int(ny // TILE)
                if not dungeon.is_wall(gx, int(self.y // TILE)):
                    self.x = nx
                if not dungeon.is_wall(int(self.x // TILE), int(ny // TILE)):
                    self.y = ny
                self.anim_state = "walk"
            elif dist <= 120:
                ang = math.atan2(py - self.y, px - self.x)
                spd = self.speed * TILE * 1.5 * dt
                self.x -= math.cos(ang) * spd
                self.y -= math.sin(ang) * spd
                self.anim_state = "flee"
            else:
                self.anim_state = "idle"

        elif self.kind == "golem":
            if dist < 300:
                self.anim_state = "walk"
                ang = math.atan2(py - self.y, px - self.x)
                self.facing_x = 1 if px > self.x else -1
                spd = self.speed * TILE * 1.0 * dt
                nx = self.x + math.cos(ang) * spd
                ny = self.y + math.sin(ang) * spd
                gx, gy = int(nx // TILE), int(ny // TILE)
                if not dungeon.is_wall(gx, int(self.y // TILE)):
                    self.x = nx
                if not dungeon.is_wall(int(self.x // TILE), int(ny // TILE)):
                    self.y = ny
            else:
                self.anim_state = "idle"

        elif self.kind == "demon":
            self.move_timer -= dt
            self.facing_x = 1 if px > self.x else -1
            if dist < 280:
                if self.move_timer <= 0:
                    self.dx = random.choice([-1, 0, 0, 1]) * self.speed * TILE * 2.0
                    self.dy = random.choice([-1, 0, 0, 1]) * self.speed * TILE * 2.0
                    self.move_timer = random.uniform(0.4, 1.0)
                nx = self.x + self.dx * dt
                ny = self.y + self.dy * dt
                gx, gy = int(nx // TILE), int(ny // TILE)
                if not dungeon.is_wall(gx, int(self.y // TILE)):
                    self.x = nx
                if not dungeon.is_wall(int(self.x // TILE), int(ny // TILE)):
                    self.y = ny
                self.anim_state = "fly"
            else:
                self.anim_state = "idle"

        elif self.kind == "frost_lich":
            self.facing_x = 1 if px > self.x else -1
            if self.hp < self.max_hp * 0.5:
                self.boss_phase = 2
            if self.hp < self.max_hp * 0.2:
                self.boss_phase = 3
            if self.charging:
                self.charge_timer -= dt
                spd = TILE * 6 * dt
                self.x += self.charge_dir[0] * spd
                self.y += self.charge_dir[1] * spd
                self.shadow_trail.append((self.x, self.y, 0.3))
                if self.charge_timer <= 0:
                    self.charging = False
                    self.atk_cd = 2.0
                gx, gy = int(self.x // TILE), int(self.y // TILE)
                if dungeon.is_wall(gx, gy):
                    self.charging = False
                    self.atk_cd = 2.5
            elif dist < 400:
                self.anim_state = "walk"
                ang = math.atan2(py - self.y, px - self.x)
                spd_mult = 1.0 + self.boss_phase * 0.4
                spd = self.speed * TILE * spd_mult * dt
                nx = self.x + math.cos(ang) * spd
                ny = self.y + math.sin(ang) * spd
                gx, gy = int(nx // TILE), int(ny // TILE)
                if not dungeon.is_wall(gx, int(self.y // TILE)):
                    self.x = nx
                if not dungeon.is_wall(int(self.x // TILE), int(ny // TILE)):
                    self.y = ny
                if self.boss_phase >= 2 and self.atk_cd <= 0 and dist < 200 and random.random() < 0.015:
                    self.charging = True
                    self.charge_timer = 0.35
                    ang2 = math.atan2(py - self.y, px - self.x)
                    self.charge_dir = (math.cos(ang2), math.sin(ang2))
            self.shadow_trail = [(sx, sy, sl - dt) for sx, sy, sl in self.shadow_trail if sl > 0]

        elif self.kind == "demon_king":
            self.facing_x = 1 if px > self.x else -1
            if self.hp < self.max_hp * 0.6:
                self.boss_phase = 2
            if self.hp < self.max_hp * 0.3:
                self.boss_phase = 3
            if self.charging:
                self.charge_timer -= dt
                spd = TILE * 10 * dt
                self.x += self.charge_dir[0] * spd
                self.y += self.charge_dir[1] * spd
                self.shadow_trail.append((self.x, self.y, 0.4))
                if self.charge_timer <= 0:
                    self.charging = False
                    self.atk_cd = 1.0
                gx, gy = int(self.x // TILE), int(self.y // TILE)
                if dungeon.is_wall(gx, gy):
                    self.charging = False
                    self.atk_cd = 1.5
            elif dist < 500:
                self.anim_state = "walk"
                ang = math.atan2(py - self.y, px - self.x)
                spd_mult = 1.5 + self.boss_phase * 0.5
                spd = self.speed * TILE * spd_mult * dt
                nx = self.x + math.cos(ang) * spd
                ny = self.y + math.sin(ang) * spd
                gx, gy = int(nx // TILE), int(ny // TILE)
                if not dungeon.is_wall(gx, int(self.y // TILE)):
                    self.x = nx
                if not dungeon.is_wall(int(self.x // TILE), int(ny // TILE)):
                    self.y = ny
                if self.boss_phase >= 2 and self.atk_cd <= 0 and dist < 300 and random.random() < 0.025:
                    self.charging = True
                    self.charge_timer = 0.5
                    ang2 = math.atan2(py - self.y, px - self.x)
                    self.charge_dir = (math.cos(ang2), math.sin(ang2))
            self.shadow_trail = [(sx, sy, sl - dt) for sx, sy, sl in self.shadow_trail if sl > 0]

        if abs(self.x - old_x) > 0.1 or abs(self.y - old_y) > 0.1:
            self.footstep_timer += dt


class Projectile:
    def __init__(self, x, y, dx, dy, friendly, color=RED, size=4, trail=True):
        self.x, self.y = x, y
        self.dx, self.dy = dx, dy
        self.friendly = friendly
        self.color = color
        self.alive = True
        self.life = 3.0
        self.size = size
        self.trail = trail
        self.positions = []

    def update(self, dt, dungeon):
        self.life -= dt
        if self.life <= 0:
            self.alive = False
            return
        if self.trail:
            self.positions.append((self.x, self.y))
            if len(self.positions) > 8:
                self.positions.pop(0)
        self.x += self.dx * dt
        self.y += self.dy * dt
        gx, gy = int(self.x // TILE), int(self.y // TILE)
        if dungeon.is_wall(gx, gy):
            self.alive = False


class Player:
    def __init__(self, x, y):
        self.x, self.y = float(x), float(y)
        self.hp = 35
        self.max_hp = 35
        self.speed = TILE * 5.5
        self.atk_range = TILE * 2.5
        self.atk_dmg = 6
        self.atk_cd = 0
        self.hit_timer = 0
        self.potions = 3
        self.keys = 0
        self.coins = 0
        self.xp = 0
        self.level = 1
        self.xp_to_next = 20
        self.combo = 0
        self.combo_timer = 0
        self.dash_cd = 0
        self.dashing = False
        self.dash_timer = 0
        self.dash_dir = (0, 0)
        self.facing_x = 1
        self.facing_y = 0
        self.swing_timer = 0
        self.swing_angle = 0
        self.walk_cycle = 0
        self.blink_timer = random.uniform(2, 5)
        self.blinking = False
        self.blink_dur = 0
        self.lava_timer = 0
        self.kills = 0
        self.armor = 0
        self.shield_timer = 0
        self.footsteps = []
        self.total_dmg = 0
        self.fireball_cd = 0
        self.fireball_max_cd = 3.0
        self.ice_cd = 0
        self.ice_max_cd = 4.0
        self.arrow_cd = 0
        self.arrow_max_cd = 1.5
        self.block_cd = 0
        self.block_max_cd = 5.0
        self.blocking = False
        self.block_timer = 0
        self.bombs = 0
        self.speed_boost = 0
        self.poison_timer = 0
        self.freeze_timer = 0
        self.fire_ring_timer = 0
        self.life_regen_timer = 0
        self.has_life_ring = False
        self.mana = 50
        self.max_mana = 50
        self.mana_regen = 2.0
        self.charge_atk_cd = 0
        self.charge_atk_max_cd = 6.0
        self.charge_atk_charging = False
        self.charge_atk_time = 0


class Particle:
    def __init__(self, x, y, dx, dy, color, life, size=3, glow=False, gravity=False):
        self.x, self.y = x, y
        self.dx, self.dy = dx, dy
        self.color = color
        self.life = life
        self.max_life = life
        self.size = size
        self.glow = glow
        self.gravity = gravity

    def update(self, dt):
        self.x += self.dx * dt
        self.y += self.dy * dt
        if self.gravity:
            self.dy += 200 * dt
        self.life -= dt
        return self.life > 0


class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SW, SH))
        pygame.display.set_caption("DUNGEON OF SHADOWS")
        self.clock = pygame.time.Clock()
        self.font_big = pygame.font.SysFont("consolas", 48, bold=True)
        self.font_md = pygame.font.SysFont("consolas", 28, bold=True)
        self.font_sm = pygame.font.SysFont("consolas", 20)
        self.font_xs = pygame.font.SysFont("consolas", 15)
        self.font_tiny = pygame.font.SysFont("consolas", 12)
        self.font_title = pygame.font.SysFont("consolas", 72, bold=True)
        self.font_sub = pygame.font.SysFont("consolas", 36, bold=True)

        self.state = MENU
        self.menu_anim = 0
        self.htp_page = 0
        self.story_timer = 0
        self.story_scene = 0
        self.ending_scene = 0
        self.ending_timer = 0
        self.floor = 1
        self.shake = 0
        self.shake_x = 0
        self.shake_y = 0
        self.shake_amt = 0
        self.particles = []
        self.dmg_texts = []
        self.screen_flash = 0
        self.screen_flash_color = WHITE
        self.transition_alpha = 0
        self.transitioning = False
        self.transition_target = None
        self.game_time = 0
        self.kills_total = 0

        self.player = None
        self.dungeon = None
        self.entities = []
        self.projectiles = []
        self.cam_x, self.cam_y = 0, 0
        self.target_cam_x, self.target_cam_y = 0, 0
        self.vignette = self._make_vignette()
        self.torch_surfaces = {}
        self.water_anim = 0
        self.wall_edge_particles = []
        self._parallax_layers = self._build_parallax()
        self.shop_items = []
        self.boss_intro_timer = 0
        self.boss_intro_name = ""

    def _make_vignette(self):
        s = pygame.Surface((SW, SH), pygame.SRCALPHA)
        cx, cy = SW // 2, SH // 2
        max_r = math.hypot(cx, cy)
        for r in range(int(max_r), 0, -2):
            frac = r / max_r
            a = clamp(130 * (frac ** 1.3), 0, 130)
            pygame.draw.circle(s, (0, 0, 0, a), (cx, cy), r)
        for y in range(15):
            a = clamp(60 * (1 - y / 15))
            pygame.draw.line(s, (0, 0, 0, a), (0, y), (SW, y))
            pygame.draw.line(s, (0, 0, 0, a), (0, SH - 1 - y), (SW, SH - 1 - y))
        return s

    def _build_parallax(self):
        layers = []
        for depth in [0.15, 0.3, 0.5]:
            s = pygame.Surface((SW + 200, SH + 200), pygame.SRCALPHA)
            n_shapes = int(40 * (1.2 - depth))
            for i in range(n_shapes):
                px = random.randint(0, SW + 180)
                py = random.randint(0, SH + 180)
                base_a = int(18 + 20 * depth)
                if random.random() < 0.5:
                    w = random.randint(15, 60)
                    h = random.randint(20, 80)
                    c = (30 + int(15 * depth), 25 + int(12 * depth), 40 + int(18 * depth), base_a)
                    pygame.draw.rect(s, c, (px, py, w, h), border_radius=3)
                    hi = (c[0]+8, c[1]+6, c[2]+10, base_a//2)
                    pygame.draw.line(s, hi, (px, py), (px+w, py), 1)
                else:
                    r = random.randint(4, 20)
                    c = (28 + int(12*depth), 22 + int(10*depth), 38 + int(15*depth), base_a)
                    pygame.draw.circle(s, c, (px, py), r)
            for i in range(int(15 * depth)):
                sx2 = random.randint(0, SW + 180)
                sy2 = random.randint(0, SH + 180)
                length = random.randint(30, 120)
                c = (22 + int(10*depth), 18 + int(8*depth), 32 + int(12*depth), int(12 + 10*depth))
                pygame.draw.line(s, c, (sx2, sy2), (sx2 + random.randint(-20, 20), sy2 + length), 1)
            layers.append((s, depth))
        return layers

    def _spawn_wall_edge_particles(self, ox, oy):
        if len(self.wall_edge_particles) > 30:
            return
        sx_s = max(0, ox // TILE)
        sy_s = max(0, oy // TILE)
        sx_e = min(self.dungeon.W, (ox + SW) // TILE + 2)
        sy_e = min(self.dungeon.H, (oy + SH) // TILE + 2)
        for _ in range(2):
            gx = random.randint(sx_s, max(sx_s, sx_e - 1))
            gy = random.randint(sy_s, max(sy_s, sy_e - 1))
            if gx >= self.dungeon.W or gy >= self.dungeon.H:
                continue
            tile = self.dungeon.tiles[gy][gx]
            if tile not in WALL_TYPES:
                continue
            for dx2, dy2 in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
                nx2, ny2 = gx + dx2, gy + dy2
                if 0 <= nx2 < self.dungeon.W and 0 <= ny2 < self.dungeon.H:
                    if self.dungeon.tiles[ny2][nx2] not in WALL_TYPES:
                        px = gx * TILE + random.randint(2, TILE - 2)
                        py = gy * TILE + (TILE if dy2 == 1 else (0 if dy2 == -1 else random.randint(2, TILE - 2)))
                        if dx2 == 1:
                            px = gx * TILE + TILE
                        elif dx2 == -1:
                            px = gx * TILE
                        vx = random.uniform(-4, 4)
                        vy = random.uniform(5, 18)
                        life = random.uniform(0.8, 2.0)
                        sz = random.uniform(0.8, 2.0)
                        c = (random.randint(55, 80), random.randint(48, 70), random.randint(65, 90))
                        self.wall_edge_particles.append([px, py, vx, vy, life, life, sz, c])
                        break

    def _make_torch_light(self, radius, color=(255, 200, 100)):
        s = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        for r in range(radius, 0, -2):
            a = clamp(80 * (1 - r / radius) ** 0.5)
            c = (clamp(color[0]), clamp(color[1]), clamp(color[2]), a)
            pygame.draw.circle(s, c, (radius, radius), r)
        return s

    def new_floor(self):
        self.dungeon = Dungeon(self.floor)
        sx, sy = self.dungeon.room_center_px(0)
        if self.player is None:
            self.player = Player(sx, sy)
        else:
            self.player.x, self.player.y = sx, sy
        self.entities = []
        self.projectiles = []
        self.particles = []
        self.dmg_texts = []

        enemy_types = ["enemy", "ranged"]
        if self.floor >= 2:
            enemy_types.extend(["bat", "skeleton"])
        if self.floor >= 3:
            enemy_types.extend(["spider", "ghost"])
        if self.floor >= 4:
            enemy_types.extend(["necromancer", "golem"])
        if self.floor >= 5:
            enemy_types.extend(["demon", "demon"])

        item_pool = ["potion", "coin", "key", "armor"]
        item_weights = [0.3, 0.4, 0.15, 0.15]
        if self.floor >= 3:
            item_pool.extend(["speed_boots", "fire_scroll"])
            item_weights.extend([0.08, 0.08])
        if self.floor >= 4:
            item_pool.extend(["bomb", "mana_crystal"])
            item_weights.extend([0.1, 0.1])
        if self.floor >= 5:
            item_pool.extend(["life_ring", "ice_scroll"])
            item_weights.extend([0.05, 0.07])

        for i, room in enumerate(self.dungeon.rooms):
            cx, cy = (room[0] + room[2] // 2) * TILE, (room[1] + room[3] // 2) * TILE
            if i == 0:
                continue
            if i == len(self.dungeon.rooms) - 1:
                if self.floor < 5:
                    self.entities.append(Entity(cx, cy, "stairs", CYAN, 0))
                else:
                    boss = Entity(cx, cy - TILE, "demon_king", DEMON_RED, 120 + self.floor * 15, 1.2)
                    self.entities.append(boss)
                    self.entities.append(Entity(cx, cy + TILE * 3, "princess", PINK, 0))
                continue
            if i == len(self.dungeon.rooms) - 2:
                if self.floor == 3:
                    boss = Entity(cx, cy, "boss", DARK_PURPLE, 35 + self.floor * 8, 1.0)
                    self.entities.append(boss)
                    continue
                elif self.floor == 4:
                    boss = Entity(cx, cy, "frost_lich", ICE_BLUE, 65 + self.floor * 10, 0.9)
                    self.entities.append(boss)
                    continue
                elif self.floor == 5:
                    boss = Entity(cx, cy, "boss", DEMON_DARK, 80 + self.floor * 12, 1.1)
                    self.entities.append(boss)
                    continue

            if i == len(self.dungeon.rooms) // 2 and self.floor >= 3:
                self.entities.append(Entity(cx, cy, "merchant", GOLD, 0))
                continue

            n_enemies = random.randint(1, 2 + self.floor)
            for _ in range(n_enemies):
                ex = cx + random.randint(-room[2] * TILE // 3, room[2] * TILE // 3)
                ey = cy + random.randint(-room[3] * TILE // 3, room[3] * TILE // 3)
                kind = random.choice(enemy_types)
                ehp = random.randint(6, 10) + self.floor * 3
                espd = random.uniform(0.7, 1.3)
                if kind == "enemy":
                    col = RED
                elif kind == "ranged":
                    col = ORANGE
                elif kind == "bat":
                    col = DARK_PURPLE
                    ehp = random.randint(3, 6) + self.floor
                    espd = random.uniform(1.0, 1.8)
                elif kind == "skeleton":
                    col = BONE
                    ehp = random.randint(8, 14) + self.floor * 2
                    espd = random.uniform(0.5, 0.9)
                elif kind == "ghost":
                    col = GHOST_WHITE
                    ehp = random.randint(5, 10) + self.floor * 2
                    espd = random.uniform(0.8, 1.4)
                elif kind == "spider":
                    col = SPIDER_BROWN
                    ehp = random.randint(4, 8) + self.floor
                    espd = random.uniform(1.3, 2.2)
                elif kind == "necromancer":
                    col = NECRO_GREEN
                    ehp = random.randint(10, 16) + self.floor * 2
                    espd = random.uniform(0.5, 0.8)
                elif kind == "golem":
                    col = GOLEM_GRAY
                    ehp = random.randint(18, 28) + self.floor * 3
                    espd = random.uniform(0.3, 0.5)
                elif kind == "demon":
                    col = DEMON_RED
                    ehp = random.randint(12, 18) + self.floor * 3
                    espd = random.uniform(0.9, 1.5)
                else:
                    col = RED
                self.entities.append(Entity(ex, ey, kind, col, ehp, espd))

            if random.random() < 0.55:
                ix = cx + random.randint(-30, 30)
                iy = cy + random.randint(-30, 30)
                item = random.choices(item_pool, item_weights)[0]
                if item == "potion":
                    col = GREEN
                elif item == "coin":
                    col = GOLD
                elif item == "key":
                    col = SILVER
                elif item == "armor":
                    col = LIGHT_BLUE
                elif item == "speed_boots":
                    col = YELLOW
                elif item == "fire_scroll":
                    col = FIRE_RED
                elif item == "bomb":
                    col = DARK_GRAY
                elif item == "mana_crystal":
                    col = CRYSTAL_BLUE
                elif item == "life_ring":
                    col = EMERALD
                elif item == "ice_scroll":
                    col = FROST
                else:
                    col = WHITE
                self.entities.append(Entity(ix, iy, item, col))

    def start_game(self):
        self.floor = 1
        self.player = None
        self.kills_total = 0
        self.game_time = 0
        self.shop_items = []
        self.new_floor()
        self.state = INTRO
        self.story_scene = 0
        self.story_timer = 0

    def shop_buy(self, index):
        if index >= len(self.shop_items):
            return
        item = self.shop_items[index]
        p = self.player
        if p.coins < item["cost"]:
            return
        p.coins -= item["cost"]
        play_snd(snd_shop)
        if item["type"] == "potion":
            p.potions += 2
            self.dmg_texts.append([p.x, p.y - 30, "+2 Potions!", GREEN, 1.5, 14])
        elif item["type"] == "max_hp":
            p.max_hp += 10
            p.hp = min(p.hp + 10, p.max_hp)
            self.dmg_texts.append([p.x, p.y - 30, "+10 Max HP!", RED, 1.5, 14])
        elif item["type"] == "atk_up":
            p.atk_dmg += 3
            self.dmg_texts.append([p.x, p.y - 30, "+3 ATK!", ORANGE, 1.5, 14])
        elif item["type"] == "bombs":
            p.bombs += 3
            self.dmg_texts.append([p.x, p.y - 30, "+3 Bombs!", DARK_GRAY, 1.5, 14])
        elif item["type"] == "mana_up":
            p.max_mana += 20
            p.mana = min(p.mana + 20, p.max_mana)
            self.dmg_texts.append([p.x, p.y - 30, "+20 Max Mana!", CRYSTAL_BLUE, 1.5, 14])
        elif item["type"] == "armor":
            p.armor += 2
            self.dmg_texts.append([p.x, p.y - 30, "+2 Armor!", SILVER, 1.5, 14])
        elif item["type"] == "speed":
            p.speed += TILE * 0.5
            self.dmg_texts.append([p.x, p.y - 30, "Speed Up!", YELLOW, 1.5, 14])
        elif item["type"] == "life_ring":
            p.has_life_ring = True
            self.dmg_texts.append([p.x, p.y - 30, "Life Ring!", EMERALD, 1.5, 14])
        self.spawn_particles(p.x, p.y, GOLD, 10, glow=True)
        self.shop_items.pop(index)

    def run(self):
        running = True
        while running:
            dt = self.clock.tick(FPS) / 1000.0
            dt = min(dt, 0.05)
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    running = False
                if ev.type == pygame.KEYDOWN:
                    self.handle_key(ev.key)
                if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                    pass
            self.update(dt)
            self.draw()
            pygame.display.flip()
        pygame.quit()
        sys.exit()

    def handle_key(self, key):
        if self.state == MENU:
            if key == pygame.K_RETURN:
                self.start_game()
            elif key == pygame.K_h:
                self.state = HOW_TO_PLAY
                self.htp_page = 0
            elif key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()
        elif self.state == HOW_TO_PLAY:
            if key == pygame.K_ESCAPE:
                self.state = MENU
            elif key == pygame.K_RIGHT:
                self.htp_page = min(2, self.htp_page + 1)
            elif key == pygame.K_LEFT:
                self.htp_page = max(0, self.htp_page - 1)
        elif self.state == INTRO:
            if key == pygame.K_RETURN or key == pygame.K_SPACE:
                if self.story_scene >= 4:
                    self.state = MAP_OVERVIEW
                    self.story_timer = 0
                else:
                    self.story_scene += 1
                    self.story_timer = 0
        elif self.state == MAP_OVERVIEW:
            if key == pygame.K_RETURN or key == pygame.K_SPACE:
                self.state = PLAYING
        elif self.state == WIN:
            if key == pygame.K_RETURN or key == pygame.K_SPACE:
                if self.ending_scene >= 4:
                    self.state = MENU
                else:
                    self.ending_scene += 1
                    self.ending_timer = 0
        elif self.state == DEAD:
            if key == pygame.K_RETURN:
                self.state = MENU
        elif self.state == PAUSED:
            if key == pygame.K_ESCAPE or key == pygame.K_p:
                self.state = PLAYING
        elif self.state == BOSS_INTRO:
            if key == pygame.K_RETURN or key == pygame.K_SPACE:
                self.state = PLAYING
        elif self.state == SHOP:
            if key == pygame.K_ESCAPE:
                self.state = PLAYING
            elif key == pygame.K_1:
                self.shop_buy(0)
            elif key == pygame.K_2:
                self.shop_buy(1)
            elif key == pygame.K_3:
                self.shop_buy(2)
            elif key == pygame.K_4:
                self.shop_buy(3)
        elif self.state == PLAYING:
            if key == pygame.K_ESCAPE or key == pygame.K_p:
                self.state = PAUSED
            elif key == pygame.K_SPACE:
                self.player_attack()
            elif key == pygame.K_e:
                if self.player.potions > 0 and self.player.hp < self.player.max_hp:
                    self.player.potions -= 1
                    heal = 20
                    self.player.hp = min(self.player.hp + heal, self.player.max_hp)
                    self.spawn_particles(self.player.x, self.player.y, GREEN, 12, glow=True)
                    play_snd(snd_pickup)
            elif key == pygame.K_f:
                self.cast_fireball()
            elif key == pygame.K_q:
                self.activate_shield()
            elif key == pygame.K_r:
                self.shoot_arrow()
            elif key == pygame.K_c:
                self.charge_attack()
            elif key == pygame.K_x:
                self.cast_ice_blast()
            elif key == pygame.K_b:
                self.throw_bomb()
            elif key == pygame.K_LSHIFT or key == pygame.K_RSHIFT:
                if self.player.dash_cd <= 0 and not self.player.dashing:
                    keys = pygame.key.get_pressed()
                    ddx = (1 if keys[pygame.K_RIGHT] else 0) - (1 if keys[pygame.K_LEFT] else 0)
                    ddy = (1 if keys[pygame.K_DOWN] else 0) - (1 if keys[pygame.K_UP] else 0)
                    if ddx == 0 and ddy == 0:
                        ddx, ddy = self.player.facing_x, self.player.facing_y
                    ln = math.hypot(ddx, ddy) or 1
                    self.player.dash_dir = (ddx / ln, ddy / ln)
                    self.player.dashing = True
                    self.player.dash_timer = 0.18
                    self.player.dash_cd = 2.0
                    play_snd(snd_dash)

    def _get_facing_angle(self):
        p = self.player
        fx, fy = p.facing_x, p.facing_y
        if fx == 0 and fy == 0:
            fx = 1
        return math.atan2(fy, fx)

    def player_attack(self):
        p = self.player
        if p.atk_cd > 0:
            return
        p.atk_cd = 0.3
        p.swing_timer = 0.25
        ang = self._get_facing_angle()
        p.swing_angle = ang
        play_snd(snd_swing)

        enemy_kinds = ("enemy", "ranged", "boss", "bat", "skeleton", "ghost", "spider", "necromancer", "golem", "demon", "frost_lich", "demon_king")
        hit_any = False
        for e in self.entities:
            if not e.alive or e.kind not in enemy_kinds:
                continue
            dist = math.hypot(e.x - p.x, e.y - p.y)
            e_ang = math.atan2(e.y - p.y, e.x - p.x)
            ang_diff = abs(math.atan2(math.sin(e_ang - ang), math.cos(e_ang - ang)))
            if dist < p.atk_range and ang_diff < 1.2:
                crit = random.random() < 0.15
                dmg = p.atk_dmg * (2 if crit else 1)
                combo_mult = 1 + p.combo * 0.12
                dmg = int(dmg * combo_mult)
                armor_red = max(0, dmg)
                if e.kind == "ghost" and random.random() < 0.3:
                    self.dmg_texts.append([e.x, e.y - 20, "MISS!", GHOST_WHITE, 1.0, 12])
                    continue
                if e.kind == "golem":
                    armor_red = max(1, armor_red - 3)
                e.hp -= armor_red
                e.hit_timer = 0.25
                hit_any = True
                p.total_dmg += armor_red
                col = YELLOW if crit else WHITE
                self.dmg_texts.append([e.x, e.y - 20, f"{armor_red}{'!!' if crit else ''}", col, 1.2, 16 if crit else 12])
                self.spawn_particles(e.x, e.y, RED, 6, gravity=True)
                if crit:
                    self.spawn_particles(e.x, e.y, YELLOW, 4, glow=True)
                self.shake_amt = 5 if not crit else 10
                play_snd(snd_hit)
                if e.hp <= 0:
                    e.alive = False
                    p.kills += 1
                    self.kills_total += 1
                    xp = random.randint(4, 10) + self.floor * 2
                    if e.kind in ("golem", "necromancer", "demon"):
                        xp += self.floor * 2
                    p.xp += xp
                    self.dmg_texts.append([e.x, e.y - 35, f"+{xp} XP", PURPLE, 1.5, 14])
                    self.spawn_particles(e.x, e.y, e.color, 15, gravity=True)
                    self.spawn_particles(e.x, e.y, (255, 255, 255), 5, glow=True)
                    play_snd(snd_kill)
                    if random.random() < 0.35:
                        drop_pool = ["potion", "coin", "coin", "key"]
                        drop_weights = [0.2, 0.5, 0.2, 0.1]
                        if self.floor >= 3:
                            drop_pool.append("mana_crystal")
                            drop_weights.append(0.1)
                        if self.floor >= 4:
                            drop_pool.append("bomb")
                            drop_weights.append(0.08)
                        drop = random.choices(drop_pool, drop_weights)[0]
                        if drop == "potion":
                            col2 = GREEN
                        elif drop == "coin":
                            col2 = GOLD
                        elif drop == "key":
                            col2 = SILVER
                        elif drop == "mana_crystal":
                            col2 = CRYSTAL_BLUE
                        elif drop == "bomb":
                            col2 = DARK_GRAY
                        else:
                            col2 = WHITE
                        self.entities.append(Entity(e.x, e.y, drop, col2))
                    self._check_levelup()
                    if e.kind in ("boss", "frost_lich", "demon_king"):
                        self._check_boss_kill(e)
                    if e.kind == "necromancer":
                        for ne in self.entities:
                            if ne.alive and ne.kind == "skeleton":
                                dist2 = math.hypot(ne.x - e.x, ne.y - e.y)
                                if dist2 < TILE * 8:
                                    ne.hp -= 5
                                    if ne.hp <= 0:
                                        ne.alive = False
                                        self.spawn_particles(ne.x, ne.y, NECRO_GREEN, 8)
        if hit_any:
            p.combo += 1
            p.combo_timer = 2.5
        else:
            p.combo = 0

    def _check_levelup(self):
        p = self.player
        if p.xp >= p.xp_to_next:
            p.xp -= p.xp_to_next
            p.level += 1
            p.max_hp += 6
            p.hp = p.max_hp
            p.atk_dmg += 2
            p.xp_to_next = int(p.xp_to_next * 1.5)
            self.dmg_texts.append([p.x, p.y - 50, f"LEVEL {p.level}!", GOLD, 2.5, 20])
            self.screen_flash = 0.4
            self.screen_flash_color = (255, 255, 200)
            self.spawn_particles(p.x, p.y, GOLD, 20, glow=True)
            play_snd(snd_levelup)
            if p.level % 2 == 0:
                p.max_mana += 10
                p.mana = p.max_mana

    def cast_fireball(self):
        p = self.player
        if p.fireball_cd > 0 or p.mana < 15:
            return
        p.fireball_cd = p.fireball_max_cd
        p.mana -= 15
        ang = self._get_facing_angle()
        spd = 280
        proj = Projectile(p.x, p.y, math.cos(ang) * spd, math.sin(ang) * spd, True, FIRE_RED, 8, True)
        proj.life = 2.5
        self.projectiles.append(proj)
        self.spawn_particles(p.x, p.y, FIRE_ORANGE, 8, glow=True)
        play_snd(snd_fireball)

    def cast_ice_blast(self):
        p = self.player
        if p.ice_cd > 0 or p.mana < 20:
            return
        p.ice_cd = p.ice_max_cd
        p.mana -= 20
        for i in range(8):
            ang = i * TAU / 8
            spd = 200
            proj = Projectile(p.x, p.y, math.cos(ang) * spd, math.sin(ang) * spd, True, ICE_BLUE, 6, True)
            proj.life = 1.5
            self.projectiles.append(proj)
        self.spawn_particles(p.x, p.y, FROST, 15, glow=True)
        play_snd(snd_ice)
        for e in self.entities:
            if e.alive and e.kind in ("enemy", "ranged", "bat", "skeleton", "ghost", "spider", "necromancer", "golem", "demon", "boss", "frost_lich", "demon_king"):
                dist = math.hypot(e.x - p.x, e.y - p.y)
                if dist < TILE * 5:
                    e.speed *= 0.3
                    e.hit_timer = 1.0

    def shoot_arrow(self):
        p = self.player
        if p.arrow_cd > 0 or p.mana < 5:
            return
        p.arrow_cd = p.arrow_max_cd
        p.mana -= 5
        ang = self._get_facing_angle()
        spd = 400
        proj = Projectile(p.x, p.y, math.cos(ang) * spd, math.sin(ang) * spd, True, SILVER, 4, True)
        proj.life = 2.0
        self.projectiles.append(proj)
        play_snd(snd_arrow)

    def activate_shield(self):
        p = self.player
        if p.block_cd > 0 or p.mana < 10:
            return
        p.block_cd = p.block_max_cd
        p.mana -= 10
        p.blocking = True
        p.block_timer = 2.0
        p.shield_timer = max(p.shield_timer, 3.0)
        self.spawn_particles(p.x, p.y, LIGHT_BLUE, 12, glow=True)
        play_snd(snd_shield)

    def charge_attack(self):
        p = self.player
        if p.charge_atk_cd > 0 or p.mana < 25:
            return
        p.charge_atk_cd = p.charge_atk_max_cd
        p.mana -= 25
        p.swing_timer = 0.4
        ang = self._get_facing_angle()
        p.swing_angle = ang
        play_snd(snd_charge)
        self.shake_amt = 12
        self.screen_flash = 0.15
        self.screen_flash_color = ORANGE
        for e in self.entities:
            if not e.alive:
                continue
            if e.kind not in ("enemy", "ranged", "boss", "bat", "skeleton", "ghost", "spider", "necromancer", "golem", "demon", "frost_lich", "demon_king"):
                continue
            dist = math.hypot(e.x - p.x, e.y - p.y)
            e_ang = math.atan2(e.y - p.y, e.x - p.x)
            ang_diff = abs(math.atan2(math.sin(e_ang - ang), math.cos(e_ang - ang)))
            if dist < p.atk_range * 1.8 and ang_diff < 1.5:
                dmg = int(p.atk_dmg * 3)
                e.hp -= dmg
                e.hit_timer = 0.4
                p.total_dmg += dmg
                self.dmg_texts.append([e.x, e.y - 20, f"{dmg}!!!", ORANGE, 1.5, 18])
                self.spawn_particles(e.x, e.y, FIRE_ORANGE, 10, gravity=True)
                self.spawn_particles(e.x, e.y, YELLOW, 6, glow=True)
                play_snd(snd_hit)
                if e.hp <= 0:
                    e.alive = False
                    p.kills += 1
                    self.kills_total += 1
                    xp = random.randint(6, 14) + self.floor * 3
                    p.xp += xp
                    self.dmg_texts.append([e.x, e.y - 35, f"+{xp} XP", PURPLE, 1.5, 14])
                    self.spawn_particles(e.x, e.y, e.color, 18, gravity=True)
                    play_snd(snd_kill)
                    self._check_levelup()
                    if e.kind in ("boss", "frost_lich", "demon_king"):
                        self._check_boss_kill(e)

    def throw_bomb(self):
        p = self.player
        if p.bombs <= 0:
            return
        p.bombs -= 1
        mx, my = pygame.mouse.get_pos()
        wx, wy = mx + self.cam_x, my + self.cam_y
        ang = math.atan2(wy - p.y, wx - p.x)
        dist_to_target = min(math.hypot(wx - p.x, wy - p.y), TILE * 8)
        bx = p.x + math.cos(ang) * dist_to_target
        by = p.y + math.sin(ang) * dist_to_target
        self.spawn_particles(bx, by, FIRE_ORANGE, 20, glow=True)
        self.spawn_particles(bx, by, DARK_GRAY, 15, gravity=True)
        self.shake_amt = 15
        self.screen_flash = 0.2
        self.screen_flash_color = ORANGE
        play_snd(snd_bomb)
        for e in self.entities:
            if not e.alive:
                continue
            if e.kind not in ("enemy", "ranged", "boss", "bat", "skeleton", "ghost", "spider", "necromancer", "golem", "demon", "frost_lich", "demon_king"):
                continue
            edist = math.hypot(e.x - bx, e.y - by)
            if edist < TILE * 3.5:
                dmg = random.randint(15, 25) + self.floor * 2
                falloff = max(0.3, 1 - edist / (TILE * 3.5))
                dmg = int(dmg * falloff)
                e.hp -= dmg
                e.hit_timer = 0.4
                p.total_dmg += dmg
                self.dmg_texts.append([e.x, e.y - 20, f"{dmg} BOOM!", FIRE_ORANGE, 1.5, 16])
                self.spawn_particles(e.x, e.y, RED, 8, gravity=True)
                if e.hp <= 0:
                    e.alive = False
                    p.kills += 1
                    self.kills_total += 1
                    xp = random.randint(5, 12) + self.floor * 2
                    p.xp += xp
                    self.spawn_particles(e.x, e.y, e.color, 15, gravity=True)
                    play_snd(snd_kill)
                    self._check_levelup()
                    if e.kind in ("boss", "frost_lich", "demon_king"):
                        self._check_boss_kill(e)

    def _check_boss_kill(self, boss_entity):
        p = self.player
        princess_near = [en for en in self.entities if en.kind == "princess" and en.alive]
        if princess_near and self.floor >= 5:
            self.state = WIN
            self.ending_scene = 0
            self.ending_timer = 0
            self.screen_flash = 0.5
            self.screen_flash_color = GOLD

    def spawn_particles(self, x, y, color, count, glow=False, gravity=False):
        for _ in range(count):
            ang = random.uniform(0, TAU)
            spd = random.uniform(30, 150)
            life = random.uniform(0.3, 1.0)
            sz = random.uniform(1.5, 4)
            self.particles.append(Particle(x, y, math.cos(ang) * spd, math.sin(ang) * spd, color, life, sz, glow, gravity))

    def update(self, dt):
        self.menu_anim += dt
        self.water_anim += dt
        updated_wp = []
        for wp in self.wall_edge_particles:
            wp[0] += wp[2] * dt
            wp[1] += wp[3] * dt
            wp[3] += 12 * dt
            wp[4] -= dt
            if wp[4] > 0:
                updated_wp.append(wp)
        self.wall_edge_particles = updated_wp
        if self.state == INTRO or self.state == MAP_OVERVIEW:
            self.story_timer += dt
        elif self.state == WIN:
            self.ending_timer += dt
        elif self.state == BOSS_INTRO:
            self.boss_intro_timer += dt
            return
        elif self.state != PLAYING:
            return

        if self.state != PLAYING:
            return

        self.game_time += dt
        p = self.player
        p.atk_cd = max(0, p.atk_cd - dt)
        p.hit_timer = max(0, p.hit_timer - dt)
        p.combo_timer = max(0, p.combo_timer - dt)
        p.dash_cd = max(0, p.dash_cd - dt)
        p.swing_timer = max(0, p.swing_timer - dt)
        p.shield_timer = max(0, p.shield_timer - dt)
        p.fireball_cd = max(0, p.fireball_cd - dt)
        p.ice_cd = max(0, p.ice_cd - dt)
        p.arrow_cd = max(0, p.arrow_cd - dt)
        p.block_cd = max(0, p.block_cd - dt)
        p.charge_atk_cd = max(0, p.charge_atk_cd - dt)
        p.speed_boost = max(0, p.speed_boost - dt)
        p.fire_ring_timer = max(0, p.fire_ring_timer - dt)
        self.screen_flash = max(0, self.screen_flash - dt)
        if p.combo_timer <= 0:
            p.combo = 0
        if p.blocking:
            p.block_timer -= dt
            if p.block_timer <= 0:
                p.blocking = False
        p.mana = min(p.max_mana, p.mana + p.mana_regen * dt)
        if p.has_life_ring:
            p.life_regen_timer += dt
            if p.life_regen_timer > 3.0:
                p.life_regen_timer = 0
                if p.hp < p.max_hp:
                    p.hp = min(p.hp + 1, p.max_hp)
        if p.poison_timer > 0:
            p.poison_timer -= dt
            if random.random() < dt * 2:
                p.hp -= 1
                self.spawn_particles(p.x, p.y, POISON_GREEN, 2)
                if p.hp <= 0:
                    self.state = DEAD
        if p.freeze_timer > 0:
            p.freeze_timer -= dt

        p.blink_timer -= dt
        if p.blink_timer <= 0 and not p.blinking:
            p.blinking = True
            p.blink_dur = 0.12
        if p.blinking:
            p.blink_dur -= dt
            if p.blink_dur <= 0:
                p.blinking = False
                p.blink_timer = random.uniform(2, 5)

        gx_p, gy_p = int(p.x // TILE), int(p.y // TILE)
        if self.dungeon.is_lava(gx_p, gy_p):
            p.lava_timer += dt
            if p.lava_timer > 0.5:
                p.hp -= 1
                p.lava_timer = 0
                self.spawn_particles(p.x, p.y, ORANGE, 3)
                if p.hp <= 0:
                    self.state = DEAD
        if 0 <= gx_p < self.dungeon.W and 0 <= gy_p < self.dungeon.H:
            tile_here = self.dungeon.tiles[gy_p][gx_p]
            if tile_here == FLOOR_ICE:
                if not p.dashing:
                    p.x += p.facing_x * TILE * 1.5 * dt
                    p.y += p.facing_y * TILE * 1.0 * dt
            if tile_here == FLOOR_POISON:
                if p.poison_timer <= 0:
                    p.poison_timer = 2.0
                    self.dmg_texts.append([p.x, p.y - 15, "POISONED!", POISON_GREEN, 1.0, 12])
                    self.spawn_particles(p.x, p.y, POISON_GREEN, 5)
                    play_snd(snd_poison)
        if p.fire_ring_timer > 0:
            for e in self.entities:
                if e.alive and e.kind in ("enemy", "ranged", "bat", "skeleton", "ghost", "spider", "necromancer", "golem", "demon", "boss", "frost_lich", "demon_king"):
                    dist = math.hypot(e.x - p.x, e.y - p.y)
                    if dist < TILE * 3:
                        if random.random() < dt * 3:
                            e.hp -= 2
                            e.hit_timer = 0.1
                            self.spawn_particles(e.x, e.y, FIRE_ORANGE, 2)
                            if e.hp <= 0:
                                e.alive = False
                                p.kills += 1
                                self.kills_total += 1
                                self.spawn_particles(e.x, e.y, e.color, 10)
                                play_snd(snd_kill)

        for trap in self.dungeon.traps:
            trap["anim"] += dt
            trap["cooldown"] = max(0, trap["cooldown"] - dt)
            if trap["active"] and trap["cooldown"] <= 0:
                dist = math.hypot(trap["x"] - p.x, trap["y"] - p.y)
                if dist < TILE * 0.8:
                    dmg = random.randint(3, 6)
                    p.hp -= max(0, dmg - p.armor)
                    p.hit_timer = 0.3
                    trap["cooldown"] = 3.0
                    self.dmg_texts.append([p.x, p.y - 15, f"-{dmg} TRAP!", ORANGE, 1.0, 14])
                    self.shake_amt = 4
                    self.spawn_particles(trap["x"], trap["y"], ORANGE, 8)
                    play_snd(snd_hurt)
                    if p.hp <= 0:
                        self.state = DEAD

        for chest in self.dungeon.chests:
            if not chest["opened"]:
                dist = math.hypot(chest["x"] - p.x, chest["y"] - p.y)
                if dist < TILE * 1.2:
                    chest["opened"] = True
                    chest["anim"] = 0
                    tier = chest["tier"]
                    if tier == 1:
                        p.coins += random.randint(2, 5)
                        self.dmg_texts.append([chest["x"], chest["y"] - 20, f"+Coins!", GOLD, 1.5, 14])
                    elif tier == 2:
                        p.potions += 1
                        p.coins += random.randint(1, 3)
                        self.dmg_texts.append([chest["x"], chest["y"] - 20, f"+Potion +Coins!", GREEN, 1.5, 14])
                    else:
                        p.potions += 2
                        p.coins += random.randint(3, 8)
                        p.max_hp += 2
                        p.hp = min(p.hp + 10, p.max_hp)
                        self.dmg_texts.append([chest["x"], chest["y"] - 20, f"RARE LOOT!", GOLD, 2.0, 16])
                        self.screen_flash = 0.2
                        self.screen_flash_color = GOLD
                    self.spawn_particles(chest["x"], chest["y"], GOLD, 10, glow=True)
                    play_snd(snd_pickup)
            else:
                chest["anim"] += dt

        if p.dashing:
            p.dash_timer -= dt
            dash_spd = p.speed * 3.5
            nx = p.x + p.dash_dir[0] * dash_spd * dt
            ny = p.y + p.dash_dir[1] * dash_spd * dt
            gx, gy = int(nx // TILE), int(ny // TILE)
            if not self.dungeon.is_wall(gx, int(p.y // TILE)):
                p.x = nx
            if not self.dungeon.is_wall(int(p.x // TILE), int(ny // TILE)):
                p.y = ny
            if p.dash_timer <= 0:
                p.dashing = False
            self.spawn_particles(p.x, p.y, LIGHT_BLUE, 2, glow=True)
        else:
            keys = pygame.key.get_pressed()
            dx = (1 if keys[pygame.K_RIGHT] else 0) - (1 if keys[pygame.K_LEFT] else 0)
            dy = (1 if keys[pygame.K_DOWN] else 0) - (1 if keys[pygame.K_UP] else 0)
            if dx != 0 or dy != 0:
                ln = math.hypot(dx, dy)
                dx, dy = dx / ln, dy / ln
                if dx != 0:
                    p.facing_x = 1 if dx > 0 else -1
                elif dy != 0:
                    p.facing_x = 0
                p.facing_y = 1 if dy > 0 else (-1 if dy < 0 else 0)
                p.walk_cycle += dt * 10
            nx = p.x + dx * p.speed * dt
            ny = p.y + dy * p.speed * dt
            if not self.dungeon.is_wall(int(nx // TILE), int(p.y // TILE)):
                p.x = nx
            if not self.dungeon.is_wall(int(p.x // TILE), int(ny // TILE)):
                p.y = ny

        for e in self.entities:
            if not e.alive and e.death_anim < 2:
                e.update(dt, p.x, p.y, self.dungeon)
                continue
            if not e.alive:
                continue
            e.update(dt, p.x, p.y, self.dungeon)
            dist = math.hypot(e.x - p.x, e.y - p.y)

            melee_bosses = ("enemy", "boss", "skeleton", "golem", "frost_lich", "demon_king")
            if e.kind in melee_bosses and dist < TILE * 1.3 and e.atk_cd <= 0:
                dmg = random.randint(3, 5) + self.floor
                if e.kind in ("boss", "frost_lich", "demon_king"):
                    dmg += 4 + self.floor
                if e.kind == "skeleton":
                    dmg += 2
                if e.kind == "golem":
                    dmg += 5 + self.floor
                if e.kind == "demon_king":
                    dmg += 6
                actual_dmg = max(1, dmg - p.armor)
                if p.shield_timer > 0:
                    actual_dmg = actual_dmg // 2
                if p.blocking:
                    actual_dmg = actual_dmg // 3
                    self.dmg_texts.append([p.x, p.y - 30, "BLOCKED!", LIGHT_BLUE, 1.0, 14])
                p.hp -= actual_dmg
                p.hit_timer = 0.3
                e.atk_cd = 0.8 if e.kind not in ("boss", "frost_lich", "demon_king") else 0.6
                self.dmg_texts.append([p.x, p.y - 15, f"-{actual_dmg}", RED, 1.0, 14])
                self.shake_amt = 6
                self.spawn_particles(p.x, p.y, RED, 5, gravity=True)
                if e.kind == "frost_lich":
                    p.freeze_timer = 0.5
                    self.spawn_particles(p.x, p.y, FROST, 4, glow=True)
                play_snd(snd_hurt)
                if p.hp <= 0:
                    self.state = DEAD

            elif e.kind == "bat" and dist < TILE * 1.0 and e.atk_cd <= 0:
                dmg = random.randint(1, 3) + self.floor
                actual_dmg = max(1, dmg - p.armor)
                if p.blocking:
                    actual_dmg = actual_dmg // 3
                p.hp -= actual_dmg
                p.hit_timer = 0.2
                e.atk_cd = 0.5
                self.dmg_texts.append([p.x, p.y - 15, f"-{actual_dmg}", PURPLE, 1.0, 12])
                self.shake_amt = 3
                play_snd(snd_hurt)
                if p.hp <= 0:
                    self.state = DEAD

            elif e.kind == "ghost" and dist < TILE * 1.2 and e.atk_cd <= 0:
                dmg = random.randint(2, 5) + self.floor
                actual_dmg = max(1, dmg)
                if p.blocking:
                    actual_dmg = actual_dmg // 2
                p.hp -= actual_dmg
                p.hit_timer = 0.3
                e.atk_cd = 1.0
                p.mana = max(0, p.mana - 5)
                self.dmg_texts.append([p.x, p.y - 15, f"-{actual_dmg} DRAINED!", GHOST_BLUE, 1.0, 13])
                self.shake_amt = 4
                self.spawn_particles(p.x, p.y, GHOST_WHITE, 5, glow=True)
                play_snd(snd_hurt)
                if p.hp <= 0:
                    self.state = DEAD

            elif e.kind == "spider" and dist < TILE * 1.0 and e.atk_cd <= 0:
                dmg = random.randint(2, 4) + self.floor
                actual_dmg = max(1, dmg - p.armor)
                p.hp -= actual_dmg
                p.poison_timer = max(p.poison_timer, 3.0)
                p.hit_timer = 0.2
                e.atk_cd = 0.6
                self.dmg_texts.append([p.x, p.y - 15, f"-{actual_dmg} POISON!", POISON_GREEN, 1.0, 13])
                self.shake_amt = 3
                self.spawn_particles(p.x, p.y, POISON_GREEN, 4)
                play_snd(snd_poison)
                if p.hp <= 0:
                    self.state = DEAD

            elif e.kind == "ranged" and dist < 220 and e.atk_cd <= 0:
                ang = math.atan2(p.y - e.y, p.x - e.x)
                spd = 200
                self.projectiles.append(Projectile(e.x, e.y, math.cos(ang) * spd, math.sin(ang) * spd, False, ORANGE, 5, True))
                e.atk_cd = 1.2

            elif e.kind == "necromancer" and dist < 280 and e.atk_cd <= 0:
                if e.summon_cd <= 0 and random.random() < 0.02:
                    for _ in range(2):
                        sx2 = e.x + random.randint(-40, 40)
                        sy2 = e.y + random.randint(-40, 40)
                        skel = Entity(sx2, sy2, "skeleton", BONE, 6 + self.floor, 0.7)
                        skel.aggro = True
                        self.entities.append(skel)
                    self.spawn_particles(e.x, e.y, NECRO_GREEN, 12, glow=True)
                    play_snd(snd_summon)
                    e.summon_cd = 8.0
                elif random.random() < 0.01:
                    ang = math.atan2(p.y - e.y, p.x - e.x)
                    spd = 180
                    proj = Projectile(e.x, e.y, math.cos(ang) * spd, math.sin(ang) * spd, False, NECRO_GREEN, 6, True)
                    self.projectiles.append(proj)
                    e.atk_cd = 1.5

            elif e.kind == "demon" and dist < 260 and e.atk_cd <= 0:
                if random.random() < 0.02:
                    for i2 in range(3):
                        a2 = math.atan2(p.y - e.y, p.x - e.x) + (i2 - 1) * 0.3
                        spd2 = 220
                        proj = Projectile(e.x, e.y, math.cos(a2) * spd2, math.sin(a2) * spd2, False, FIRE_RED, 5, True)
                        self.projectiles.append(proj)
                    e.atk_cd = 1.8

            elif e.kind in ("boss", "frost_lich", "demon_king") and e.boss_phase >= 2 and dist < 300 and e.atk_cd <= 0 and e.summon_cd <= 0:
                if random.random() < 0.03:
                    n_proj = 2 + e.boss_phase
                    if e.kind == "demon_king":
                        n_proj += 3
                    for _ in range(n_proj):
                        a2 = random.uniform(0, TAU)
                        spd2 = 160 + e.boss_phase * 20
                        proj_col = PURPLE if e.kind == "boss" else ICE_BLUE if e.kind == "frost_lich" else FIRE_RED
                        self.projectiles.append(Projectile(e.x, e.y, math.cos(a2) * spd2, math.sin(a2) * spd2, False, proj_col, 6, True))
                    e.summon_cd = 3.0
                    if e.kind == "frost_lich" and e.boss_phase >= 3 and random.random() < 0.02:
                        for i2 in range(16):
                            a2 = i2 * TAU / 16
                            spd2 = 140
                            self.projectiles.append(Projectile(e.x, e.y, math.cos(a2) * spd2, math.sin(a2) * spd2, False, FROST, 4, True))
                    if e.kind == "demon_king" and e.boss_phase >= 2 and e.summon_cd <= 0 and random.random() < 0.01:
                        for _ in range(2):
                            sx2 = e.x + random.randint(-60, 60)
                            sy2 = e.y + random.randint(-60, 60)
                            minion = Entity(sx2, sy2, "demon", DEMON_RED, 10 + self.floor * 2, 1.2)
                            minion.aggro = True
                            self.entities.append(minion)
                        self.spawn_particles(e.x, e.y, FIRE_RED, 15, glow=True)
                        play_snd(snd_summon)
                        e.summon_cd = 10.0

            elif e.kind == "merchant" and dist < TILE * 1.5:
                if self.state == PLAYING:
                    self.shop_items = [
                        {"type": "potion", "name": "Health Potions x2", "cost": 5, "color": GREEN},
                        {"type": "max_hp", "name": "+10 Max HP", "cost": 10, "color": RED},
                        {"type": "atk_up", "name": "+3 Attack", "cost": 12, "color": ORANGE},
                        {"type": "bombs", "name": "Bombs x3", "cost": 8, "color": DARK_GRAY},
                    ]
                    if self.floor >= 4:
                        self.shop_items.extend([
                            {"type": "mana_up", "name": "+20 Max Mana", "cost": 10, "color": CRYSTAL_BLUE},
                            {"type": "armor", "name": "+2 Armor", "cost": 15, "color": SILVER},
                            {"type": "speed", "name": "Speed Up", "cost": 8, "color": YELLOW},
                            {"type": "life_ring", "name": "Life Ring", "cost": 25, "color": EMERALD},
                        ])
                    self.state = SHOP

            elif e.kind == "potion" and dist < TILE * 1.2:
                e.alive = False
                p.potions += 1
                self.dmg_texts.append([e.x, e.y - 10, "+Potion", GREEN, 1.0, 12])
                play_snd(snd_pickup)
            elif e.kind == "coin" and dist < TILE * 1.2:
                e.alive = False
                p.coins += 1
                self.dmg_texts.append([e.x, e.y - 10, "+Coin", GOLD, 1.0, 12])
                play_snd(snd_pickup)
            elif e.kind == "key" and dist < TILE * 1.2:
                e.alive = False
                p.keys += 1
                self.dmg_texts.append([e.x, e.y - 10, "+Key", SILVER, 1.0, 12])
                play_snd(snd_pickup)
            elif e.kind == "armor" and dist < TILE * 1.2:
                e.alive = False
                p.armor += 1
                p.shield_timer = 30.0
                self.dmg_texts.append([e.x, e.y - 10, "+Shield!", LIGHT_BLUE, 1.5, 14])
                self.spawn_particles(e.x, e.y, LIGHT_BLUE, 10, glow=True)
                play_snd(snd_pickup)
            elif e.kind == "speed_boots" and dist < TILE * 1.2:
                e.alive = False
                p.speed_boost = 8.0
                p.speed += TILE * 2.0
                self.dmg_texts.append([e.x, e.y - 10, "SPEED UP!", YELLOW, 1.5, 14])
                self.spawn_particles(e.x, e.y, YELLOW, 12, glow=True)
                play_snd(snd_pickup)
            elif e.kind == "fire_scroll" and dist < TILE * 1.2:
                e.alive = False
                p.fire_ring_timer = 10.0
                self.dmg_texts.append([e.x, e.y - 10, "FIRE RING!", FIRE_RED, 1.5, 14])
                self.spawn_particles(e.x, e.y, FIRE_ORANGE, 15, glow=True)
                play_snd(snd_fireball)
            elif e.kind == "bomb" and dist < TILE * 1.2:
                e.alive = False
                p.bombs += 1
                self.dmg_texts.append([e.x, e.y - 10, "+Bomb", DARK_GRAY, 1.0, 12])
                play_snd(snd_pickup)
            elif e.kind == "mana_crystal" and dist < TILE * 1.2:
                e.alive = False
                p.mana = min(p.max_mana, p.mana + 25)
                self.dmg_texts.append([e.x, e.y - 10, "+25 Mana", CRYSTAL_BLUE, 1.0, 12])
                self.spawn_particles(e.x, e.y, CRYSTAL_BLUE, 8, glow=True)
                play_snd(snd_pickup)
            elif e.kind == "life_ring" and dist < TILE * 1.2:
                e.alive = False
                p.has_life_ring = True
                self.dmg_texts.append([e.x, e.y - 10, "LIFE RING!", EMERALD, 1.5, 14])
                self.spawn_particles(e.x, e.y, EMERALD, 12, glow=True)
                play_snd(snd_pickup)
            elif e.kind == "ice_scroll" and dist < TILE * 1.2:
                e.alive = False
                p.mana = min(p.max_mana, p.mana + 30)
                p.ice_cd = 0
                self.dmg_texts.append([e.x, e.y - 10, "ICE POWER!", FROST, 1.5, 14])
                self.spawn_particles(e.x, e.y, FROST, 12, glow=True)
                play_snd(snd_freeze)
            elif e.kind == "stairs" and dist < TILE * 1.5:
                self.floor += 1
                self.new_floor()
                self.state = MAP_OVERVIEW
                self.story_timer = 0
                return

        all_enemy_kinds = ("enemy", "ranged", "boss", "bat", "skeleton", "ghost", "spider", "necromancer", "golem", "demon", "frost_lich", "demon_king")
        for proj in self.projectiles:
            proj.update(dt, self.dungeon)
            if not proj.alive:
                continue
            if proj.friendly:
                for e in self.entities:
                    if e.alive and e.kind in all_enemy_kinds:
                        if math.hypot(proj.x - e.x, proj.y - e.y) < TILE:
                            proj_dmg = 6 + self.floor
                            if proj.color == FIRE_RED:
                                proj_dmg = 10 + self.floor * 2
                            elif proj.color == ICE_BLUE:
                                proj_dmg = 8 + self.floor
                                e.speed *= 0.5
                            e.hp -= proj_dmg
                            e.hit_timer = 0.2
                            proj.alive = False
                            self.spawn_particles(e.x, e.y, proj.color, 4)
                            p.total_dmg += proj_dmg
                            if e.hp <= 0:
                                e.alive = False
                                p.kills += 1
                                self.kills_total += 1
                                xp = random.randint(3, 7) + self.floor
                                p.xp += xp
                                self.spawn_particles(e.x, e.y, e.color, 12)
                                play_snd(snd_kill)
                                self._check_levelup()
                                if e.kind in ("boss", "frost_lich", "demon_king"):
                                    self._check_boss_kill(e)
            else:
                if math.hypot(proj.x - p.x, proj.y - p.y) < TILE * 0.8:
                    dmg = random.randint(3, 5)
                    if proj.color == FIRE_RED:
                        dmg += 3
                    actual = max(1, dmg - p.armor)
                    if p.blocking:
                        actual = actual // 3
                    p.hp -= actual
                    p.hit_timer = 0.3
                    proj.alive = False
                    self.dmg_texts.append([p.x, p.y - 15, f"-{actual}", RED, 1.0, 13])
                    self.spawn_particles(p.x, p.y, RED, 4)
                    play_snd(snd_hurt)
                    if p.hp <= 0:
                        self.state = DEAD

        self.projectiles = [pr for pr in self.projectiles if pr.alive]
        self.particles = [pp for pp in self.particles if pp.update(dt)]

        for txt in self.dmg_texts:
            txt[1] -= 35 * dt
            txt[4] -= dt
        self.dmg_texts = [t for t in self.dmg_texts if t[4] > 0]

        if self.shake_amt > 0:
            self.shake_x = random.randint(-int(self.shake_amt), int(self.shake_amt))
            self.shake_y = random.randint(-int(self.shake_amt), int(self.shake_amt))
        else:
            self.shake_x = self.shake_y = 0
        self.shake_amt = max(0, self.shake_amt - dt * 25)

        self.target_cam_x = p.x - SW // 2
        self.target_cam_y = p.y - SH // 2
        lerp = min(1, dt * 8)
        self.cam_x += (self.target_cam_x - self.cam_x) * lerp
        self.cam_y += (self.target_cam_y - self.cam_y) * lerp

    def draw(self):
        self.screen.fill(BG)
        if self.state == MENU:
            self.draw_menu()
        elif self.state == HOW_TO_PLAY:
            self.draw_how_to_play()
        elif self.state == INTRO:
            self.draw_intro_cutscene()
        elif self.state == MAP_OVERVIEW:
            self.draw_map_overview()
        elif self.state == PLAYING:
            self.draw_game()
        elif self.state == PAUSED:
            self.draw_game()
            self.draw_pause()
        elif self.state == DEAD:
            self.draw_dead()
        elif self.state == WIN:
            self.draw_ending_cutscene()
        elif self.state == BOSS_INTRO:
            self.draw_boss_intro()
        elif self.state == SHOP:
            self.draw_game()
            self.draw_shop_overlay()    
    
    # ========== DETAILED CHARACTER DRAWING ==========

    def draw_player_character(self, sx, sy, facing, swing_timer, swing_angle, walk_cycle, blinking, hit, dashing):
        fx = facing if facing != 0 else 1
        bob = int(2 * math.sin(walk_cycle)) if not dashing else 0
        sc = self.screen

        shadow_s = pygame.Surface((34, 12), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow_s, (0, 0, 0, 45), (2, 2, 30, 8))
        pygame.draw.ellipse(shadow_s, (0, 0, 0, 70), (5, 3, 24, 6))
        sc.blit(shadow_s, (sx - 17, sy + 12))

        leg_spread = int(5 * math.sin(walk_cycle))
        if dashing:
            leg_col = (70, 120, 190)
            leg_hi = (90, 150, 220)
        else:
            leg_col = (55, 55, 75)
            leg_hi = (72, 72, 95)
        for lx, ls in [(sx - 5 + leg_spread, 1), (sx + 1 - leg_spread, -1)]:
            pygame.draw.rect(sc, (max(0, leg_col[0] - 12), max(0, leg_col[1] - 12), max(0, leg_col[2] - 10)),
                             (lx + 1, sy + 6, 4, 10))
            pygame.draw.rect(sc, leg_col, (lx, sy + 5, 4, 10))
            pygame.draw.line(sc, leg_hi, (lx, sy + 5), (lx, sy + 14))
        boot_d = DARK_BROWN if not dashing else (25, 40, 100)
        boot_c = (min(255, DARK_BROWN[0] + 20), min(255, DARK_BROWN[1] + 15), min(255, DARK_BROWN[2] + 10)) if not dashing else (50, 70, 140)
        for bx_off in [sx - 6 + leg_spread, sx - leg_spread]:
            pygame.draw.rect(sc, boot_d, (bx_off, sy + 14, 6, 4))
            pygame.draw.rect(sc, boot_c, (bx_off, sy + 13, 6, 2))
            pygame.draw.line(sc, (min(255, boot_c[0] + 20), min(255, boot_c[1] + 15), min(255, boot_c[2] + 10)),
                             (bx_off, sy + 13), (bx_off + 5, sy + 13))

        if hit:
            body_col = (240, 180, 180)
            body_hi = (255, 210, 210)
            body_sh = (200, 140, 140)
        elif dashing:
            body_col = (90, 150, 230)
            body_hi = (120, 180, 255)
            body_sh = (60, 110, 180)
        else:
            body_col = (65, 75, 115)
            body_hi = (85, 95, 140)
            body_sh = (48, 55, 88)
        by = sy - 4 + bob
        pygame.draw.rect(sc, body_sh, (sx - 6, by + 1, 14, 12))
        pygame.draw.rect(sc, body_col, (sx - 7, by, 14, 12))
        pygame.draw.rect(sc, body_hi, (sx - 7, by, 14, 4))
        pygame.draw.line(sc, (min(255, body_hi[0] + 15), min(255, body_hi[1] + 12), min(255, body_hi[2] + 18)),
                         (sx - 7, by), (sx + 6, by))
        armor_col = (95, 105, 148) if not dashing else (130, 180, 255)
        armor_hi = (min(255, armor_col[0] + 25), min(255, armor_col[1] + 20), min(255, armor_col[2] + 18))
        pygame.draw.rect(sc, armor_col, (sx - 6, by + 1, 12, 3))
        pygame.draw.line(sc, armor_hi, (sx - 6, by + 1), (sx + 5, by + 1))
        pygame.draw.line(sc, (min(255, body_col[0] + 12), min(255, body_col[1] + 10), min(255, body_col[2] + 16)),
                         (sx, by), (sx, by + 10), 1)
        pygame.draw.line(sc, body_sh, (sx - 7, by + 11), (sx + 6, by + 11))

        arm_bob = int(3 * math.sin(walk_cycle + 1.5))
        arm_sh = (max(0, DARK_SKIN[0] - 20), max(0, DARK_SKIN[1] - 15), max(0, DARK_SKIN[2] - 12))
        arm_hi = (min(255, DARK_SKIN[0] + 15), min(255, DARK_SKIN[1] + 12), min(255, DARK_SKIN[2] + 10))
        pygame.draw.rect(sc, arm_sh, (sx + 7 * (-fx) + 1, sy - 1 + bob + arm_bob, 3, 8))
        pygame.draw.rect(sc, DARK_SKIN, (sx + 7 * (-fx), sy - 2 + bob + arm_bob, 3, 8))
        pygame.draw.line(sc, arm_hi, (sx + 7 * (-fx), sy - 2 + bob + arm_bob),
                         (sx + 7 * (-fx), sy + 5 + bob + arm_bob))

        if swing_timer > 0:
            sw_phase = swing_timer / 0.25
            sw_a = swing_angle + math.sin(sw_phase * PI * 3) * 1.5
            swx = int(sx + math.cos(sw_a) * 26)
            swy = int(sy + bob + math.sin(sw_a) * 26)
            blade_s = pygame.Surface((SW, SH), pygame.SRCALPHA)
            pygame.draw.line(blade_s, (160, 160, 180, 200), (sx + 5 * fx, sy + bob), (swx, swy), 4)
            pygame.draw.line(blade_s, (210, 215, 230, 240), (sx + 5 * fx, sy + bob), (swx, swy), 2)
            pygame.draw.line(blade_s, (240, 245, 255, 255), (sx + 5 * fx, sy + bob), (swx, swy), 1)
            sc.blit(blade_s, (0, 0))
            gs = pygame.Surface((14, 14), pygame.SRCALPHA)
            pygame.draw.circle(gs, (255, 200, 50, 100), (7, 7), 7)
            pygame.draw.circle(gs, (255, 230, 100, 180), (7, 7), 4)
            pygame.draw.circle(gs, (255, 255, 200, 255), (7, 7), 2)
            sc.blit(gs, (swx - 7, swy - 7))
            for j in range(5):
                arc_a = sw_a - 0.2 * j
                arc_r = 22 - j * 2
                arc_x = int(sx + math.cos(arc_a) * arc_r)
                arc_y = int(sy + bob + math.sin(arc_a) * arc_r)
                trail_s = pygame.Surface((8, 8), pygame.SRCALPHA)
                a = clamp(200 - j * 45)
                pygame.draw.circle(trail_s, (255, 255, 255, a), (4, 4), 3 - j // 2)
                sc.blit(trail_s, (arc_x - 4, arc_y - 4))
        else:
            sword_x = sx + 8 * fx
            pygame.draw.line(sc, (140, 140, 155), (sword_x, sy - 2 + bob), (sword_x + 4 * fx, sy - 14 + bob), 3)
            pygame.draw.line(sc, (195, 200, 215), (sword_x, sy - 2 + bob), (sword_x + 4 * fx, sy - 14 + bob), 2)
            pygame.draw.line(sc, (230, 235, 245), (sword_x, sy - 2 + bob), (sword_x + 4 * fx, sy - 14 + bob), 1)
            pygame.draw.circle(sc, GOLD, (sword_x + 4 * fx, sy - 14 + bob), 2)
            pygame.draw.circle(sc, YELLOW, (sword_x + 4 * fx, sy - 14 + bob), 1)
            pygame.draw.circle(sc, (min(255, GOLD[0] + 20), GOLD[1], GOLD[2]), (sword_x, sy - 1 + bob), 2)
        pygame.draw.rect(sc, arm_sh, (sx + 6 * fx + 1, sy + bob - arm_bob, 3, 7))
        pygame.draw.rect(sc, DARK_SKIN, (sx + 6 * fx, sy - 1 + bob - arm_bob, 3, 7))
        pygame.draw.line(sc, arm_hi, (sx + 6 * fx, sy - 1 + bob - arm_bob),
                         (sx + 6 * fx, sy + 5 + bob - arm_bob))

        head_y = sy - 12 + bob
        skin_sh = (max(0, SKIN[0] - 30), max(0, SKIN[1] - 25), max(0, SKIN[2] - 20))
        skin_hi = (min(255, SKIN[0] + 15), min(255, SKIN[1] + 10), min(255, SKIN[2] + 8))
        pygame.draw.circle(sc, skin_sh, (sx + 1, head_y + 1), 8)
        pygame.draw.circle(sc, SKIN, (sx, head_y), 8)
        pygame.draw.circle(sc, skin_hi, (sx - 2, head_y - 3), 4)
        pygame.draw.circle(sc, (min(255, skin_hi[0] + 10), min(255, skin_hi[1] + 8), min(255, skin_hi[2] + 5)),
                           (sx - 2, head_y - 4), 2)

        hair_col = HAIR_BROWN
        hair_hi = (min(255, hair_col[0] + 25), min(255, hair_col[1] + 18), min(255, hair_col[2] + 12))
        hair_sh = (max(0, hair_col[0] - 20), max(0, hair_col[1] - 15), max(0, hair_col[2] - 10))
        pygame.draw.arc(sc, hair_sh, pygame.Rect(sx - 9, head_y - 9, 18, 14), 0, PI, 4)
        pygame.draw.arc(sc, hair_col, pygame.Rect(sx - 9, head_y - 10, 18, 14), 0, PI, 3)
        pygame.draw.line(sc, hair_hi, (sx - 6, head_y - 9), (sx + 4, head_y - 9))
        pygame.draw.rect(sc, hair_col, (sx - 8, head_y - 6, 3, 8))
        pygame.draw.line(sc, hair_hi, (sx - 8, head_y - 6), (sx - 8, head_y + 1))
        if fx < 0:
            pygame.draw.rect(sc, hair_col, (sx + 5, head_y - 6, 3, 8))

        eye_x_offset = 3 * fx
        if not blinking:
            for ex_off in [-2, 3]:
                ey_x = sx + eye_x_offset + ex_off
                pygame.draw.circle(sc, (240, 240, 245), (ey_x, head_y - 1), 3)
                pygame.draw.circle(sc, (35, 70, 155), (ey_x + fx, head_y - 1), 2)
                pygame.draw.circle(sc, (15, 30, 80), (ey_x + fx, head_y - 1), 1)
                pygame.draw.circle(sc, WHITE, (ey_x + fx - 1, head_y - 2), 1)
        else:
            pygame.draw.line(sc, DARK_SKIN, (sx + eye_x_offset - 4, head_y - 1),
                             (sx + eye_x_offset, head_y - 1), 1)
            pygame.draw.line(sc, DARK_SKIN, (sx + eye_x_offset + 2, head_y - 1),
                             (sx + eye_x_offset + 5, head_y - 1), 1)

        if hit:
            pygame.draw.ellipse(sc, (180, 70, 70), (sx + eye_x_offset - 2, head_y + 3, 5, 4))
        else:
            pygame.draw.line(sc, (max(0, SKIN[0] - 40), max(0, SKIN[1] - 35), max(0, SKIN[2] - 30)),
                             (sx + eye_x_offset - 1, head_y + 3), (sx + eye_x_offset + 2, head_y + 3), 1)

        helm_sh = (80, 88, 125)
        helm_c = (105, 115, 158)
        helm_hi = (135, 145, 185)
        pygame.draw.rect(sc, helm_sh, (sx - 8, head_y - 5, 16, 3))
        pygame.draw.rect(sc, helm_c, (sx - 8, head_y - 6, 16, 3))
        pygame.draw.line(sc, helm_hi, (sx - 8, head_y - 6), (sx + 7, head_y - 6))
        gem_s = pygame.Surface((8, 8), pygame.SRCALPHA)
        pygame.draw.circle(gem_s, (255, 200, 50, 150), (4, 4), 4)
        pygame.draw.circle(gem_s, GOLD, (4, 4), 2)
        pygame.draw.circle(gem_s, YELLOW, (3, 3), 1)
        sc.blit(gem_s, (sx + 3 * fx - 4, head_y - 10))

        if dashing:
            trail_s = pygame.Surface((40, 40), pygame.SRCALPHA)
            pygame.draw.circle(trail_s, (80, 160, 255, 50), (20, 20), 18)
            pygame.draw.circle(trail_s, (120, 200, 255, 80), (20, 20), 14, 2)
            sc.blit(trail_s, (sx - 20, sy + bob - 20))

    def draw_enemy_character(self, sx, sy, entity):
        e = entity
        bob = int(2 * math.sin(e.anim))
        fx = e.facing_x
        flash = e.hit_timer > 0
        sc = self.screen

        if not e.alive:
            alpha = max(0, min(255, int(255 * (1 - e.death_anim / 1.5))))
            if alpha <= 0:
                return
            death_s = pygame.Surface((50, 50), pygame.SRCALPHA)
            frac = e.death_anim / 1.5
            for di in range(8):
                da = di * TAU / 8 + e.death_anim * 3
                dd = int(frac * 18)
                dx2 = 25 + int(dd * math.cos(da))
                dy2 = 25 + int(dd * math.sin(da))
                a = clamp(alpha * 0.7)
                pygame.draw.circle(death_s, (*e.color, a), (dx2, dy2), max(1, int(4 * (1 - frac))))
            center_a = clamp(alpha * 0.5)
            pygame.draw.circle(death_s, (*e.color, center_a), (25, 25), max(1, int(8 * (1 - frac))))
            sc.blit(death_s, (sx - 25, sy - 25))
            return

        shadow_s = pygame.Surface((28, 10), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow_s, (0, 0, 0, 40), (2, 2, 24, 6))
        pygame.draw.ellipse(shadow_s, (0, 0, 0, 65), (5, 3, 18, 4))
        sc.blit(shadow_s, (sx - 14, sy + 13))

        if e.kind == "enemy":
            body_col = (175, 55, 55) if not flash else WHITE
            body_hi = (min(255, body_col[0] + 45), min(255, body_col[1] + 25), min(255, body_col[2] + 25))
            body_sh = (max(0, body_col[0] - 35), max(0, body_col[1] - 20), max(0, body_col[2] - 15))
            leg_col = (115, 35, 35)
            leg_hi = (140, 50, 45)
            leg_off = int(4 * math.sin(e.walk_cycle))
            for lx2 in [sx - 4 + leg_off, sx + 1 - leg_off]:
                pygame.draw.rect(sc, (max(0, leg_col[0] - 15), max(0, leg_col[1] - 10), leg_col[2]),
                                 (lx2 + 1, sy + 6 + bob, 3, 8))
                pygame.draw.rect(sc, leg_col, (lx2, sy + 5 + bob, 3, 8))
                pygame.draw.line(sc, leg_hi, (lx2, sy + 5 + bob), (lx2, sy + 12 + bob))
            pygame.draw.ellipse(sc, body_sh, (sx - 7, sy - 4 + bob, 16, 14))
            pygame.draw.ellipse(sc, body_col, (sx - 8, sy - 5 + bob, 16, 14))
            pygame.draw.ellipse(sc, body_hi, (sx - 5, sy - 3 + bob, 10, 7))
            pygame.draw.ellipse(sc, (min(255, body_hi[0] + 15), min(255, body_hi[1] + 10), min(255, body_hi[2] + 8)),
                                (sx - 3, sy - 1 + bob, 6, 4))
            arm_off = int(3 * math.sin(e.walk_cycle + 1))
            for ax2, ao in [(sx - 10, arm_off), (sx + 7, -arm_off)]:
                pygame.draw.rect(sc, body_sh, (ax2 + 1, sy - 1 + bob + ao, 3, 8))
                pygame.draw.rect(sc, body_col, (ax2, sy - 2 + bob + ao, 3, 8))
                pygame.draw.line(sc, body_hi, (ax2, sy - 2 + bob + ao), (ax2, sy + 4 + bob + ao))
            club_sh = (max(0, BROWN[0] - 15), max(0, BROWN[1] - 10), max(0, BROWN[2] - 8))
            pygame.draw.line(sc, club_sh, (sx + 8 * fx + 1, sy + bob + 1), (sx + 14 * fx + 1, sy - 10 + bob + 1), 3)
            pygame.draw.line(sc, BROWN, (sx + 8 * fx, sy + bob), (sx + 14 * fx, sy - 10 + bob), 2)
            pygame.draw.circle(sc, DARK_BROWN, (sx + 14 * fx, sy - 10 + bob), 4)
            pygame.draw.circle(sc, (min(255, DARK_BROWN[0] + 20), min(255, DARK_BROWN[1] + 15), min(255, DARK_BROWN[2] + 10)),
                               (sx + 14 * fx - 1, sy - 11 + bob), 2)
            head_y = sy - 11 + bob
            pygame.draw.circle(sc, body_sh, (sx + 1, head_y + 1), 7)
            pygame.draw.circle(sc, body_col, (sx, head_y), 7)
            pygame.draw.circle(sc, body_hi, (sx - 2, head_y - 3), 4)
            pygame.draw.circle(sc, (min(255, body_hi[0] + 10), min(255, body_hi[1] + 8), min(255, body_hi[2] + 5)),
                               (sx - 2, head_y - 4), 2)
            ear_hi = (min(255, body_col[0] + 15), min(255, body_col[1] + 10), min(255, body_col[2] + 8))
            pygame.draw.polygon(sc, body_col, [(sx - 7, head_y - 2), (sx - 12, head_y - 8), (sx - 5, head_y - 6)])
            pygame.draw.polygon(sc, ear_hi, [(sx - 7, head_y - 3), (sx - 11, head_y - 7), (sx - 6, head_y - 6)])
            pygame.draw.polygon(sc, body_col, [(sx + 7, head_y - 2), (sx + 12, head_y - 8), (sx + 5, head_y - 6)])
            pygame.draw.polygon(sc, ear_hi, [(sx + 7, head_y - 3), (sx + 11, head_y - 7), (sx + 6, head_y - 6)])
            if not e.blinking:
                for ey_off in [-3, 3]:
                    ex2 = sx + ey_off * fx + fx
                    pygame.draw.circle(sc, (240, 230, 60), (ex2, head_y - 1), 3)
                    pygame.draw.circle(sc, (200, 190, 40), (ex2 + fx, head_y), 2)
                    pygame.draw.circle(sc, BLACK, (ex2 + fx, head_y - 1), 1)
                    pygame.draw.circle(sc, (255, 255, 120), (ex2 - 1, head_y - 2), 1)
            else:
                pygame.draw.line(sc, (100, 30, 30), (sx - 4, head_y - 1), (sx - 1, head_y - 1), 1)
                pygame.draw.line(sc, (100, 30, 30), (sx + 1, head_y - 1), (sx + 4, head_y - 1), 1)
            pygame.draw.line(sc, (90, 15, 15), (sx - 3 + fx, head_y + 3), (sx + 3 + fx, head_y + 2), 2)
            pygame.draw.line(sc, (120, 30, 25), (sx - 2 + fx, head_y + 3), (sx + 2 + fx, head_y + 2), 1)

        elif e.kind == "bat":
            body_col = (100, 50, 130) if not flash else WHITE
            body_hi = (min(255, body_col[0]+40), min(255, body_col[1]+30), min(255, body_col[2]+40))
            body_sh = (max(0, body_col[0]-30), max(0, body_col[1]-20), max(0, body_col[2]-30))
            wing_phase = math.sin(e.anim * 8) * 0.8
            wing_y = sy - 4 + bob
            lw = int(14 * (0.5 + 0.5 * math.cos(wing_phase)))
            for side in [-1, 1]:
                w_x = sx + side * 3
                w_lw = side * lw
                pygame.draw.polygon(sc, body_sh,
                    [(w_x, wing_y+1), (w_x + w_lw, wing_y - 7), (w_x + w_lw - side*4, wing_y + 3)])
                pygame.draw.polygon(sc, body_col,
                    [(w_x, wing_y), (w_x + w_lw, wing_y - 8), (w_x + w_lw - side*4, wing_y + 2)])
                membrane = (max(0, body_col[0]-10), max(0, body_col[1]-5), max(0, body_col[2]-10))
                pygame.draw.polygon(sc, membrane,
                    [(w_x, wing_y), (w_x + w_lw*7//10, wing_y - 5), (w_x + w_lw*6//10, wing_y + 1)])
                pygame.draw.line(sc, body_hi, (w_x, wing_y), (w_x + w_lw, wing_y - 8), 1)
            pygame.draw.ellipse(sc, body_sh, (sx - 4, sy - 5 + bob, 10, 12))
            pygame.draw.ellipse(sc, body_col, (sx - 5, sy - 6 + bob, 10, 12))
            pygame.draw.ellipse(sc, body_hi, (sx - 3, sy - 4 + bob, 6, 6))
            pygame.draw.ellipse(sc, (min(255, body_hi[0]+15), min(255, body_hi[1]+10), min(255, body_hi[2]+15)),
                                (sx - 2, sy - 3 + bob, 4, 3))
            eg = clamp(200 + 55 * math.sin(e.anim * 3))
            for ex_off in [-2, 2]:
                pygame.draw.circle(sc, (eg, eg, 0), (sx + ex_off, sy - 3 + bob), 2)
                pygame.draw.circle(sc, (min(255, eg+30), min(255, eg+20), 0), (sx + ex_off - 1, sy - 4 + bob), 1)
                pygame.draw.circle(sc, RED, (sx + ex_off, sy - 3 + bob), 1)
            pygame.draw.line(sc, (220, 220, 230), (sx - 1, sy + 2 + bob), (sx - 2, sy + 5 + bob), 1)
            pygame.draw.line(sc, WHITE, (sx - 1, sy + 2 + bob), (sx - 2, sy + 4 + bob), 1)
            pygame.draw.line(sc, (220, 220, 230), (sx + 1, sy + 2 + bob), (sx + 2, sy + 5 + bob), 1)
            pygame.draw.line(sc, WHITE, (sx + 1, sy + 2 + bob), (sx + 2, sy + 4 + bob), 1)

        elif e.kind == "skeleton":
            body_col = BONE if not flash else WHITE
            bone_hi = (min(255, body_col[0]+25), min(255, body_col[1]+20), min(255, body_col[2]+15))
            bone_sh = (max(0, body_col[0]-40), max(0, body_col[1]-35), max(0, body_col[2]-30))
            leg_off = int(4 * math.sin(e.walk_cycle))
            for lx_off, l_off in [(-3, leg_off), (3, -leg_off)]:
                pygame.draw.line(sc, bone_sh, (sx+lx_off+1, sy+6+bob), (sx+lx_off+l_off+1, sy+16+bob), 3)
                pygame.draw.line(sc, body_col, (sx+lx_off, sy+5+bob), (sx+lx_off+l_off, sy+15+bob), 2)
                pygame.draw.line(sc, bone_hi, (sx+lx_off-1, sy+5+bob), (sx+lx_off+l_off-1, sy+14+bob), 1)
                pygame.draw.circle(sc, body_col, (sx+lx_off+l_off, sy+15+bob), 2)
            pygame.draw.ellipse(sc, bone_sh, (sx-6, sy-5+bob, 14, 14))
            pygame.draw.ellipse(sc, body_col, (sx-7, sy-6+bob, 14, 14))
            pygame.draw.ellipse(sc, bone_hi, (sx-4, sy-4+bob, 8, 7))
            cavity = (40, 35, 30)
            pygame.draw.ellipse(sc, cavity, (sx-5, sy-4+bob, 10, 10))
            for rib_y in range(-3, 4, 3):
                pygame.draw.line(sc, bone_sh, (sx-5+1, sy+rib_y+bob+1), (sx+5+1, sy+rib_y+bob+1), 1)
                pygame.draw.line(sc, body_col, (sx-5, sy+rib_y+bob), (sx+5, sy+rib_y+bob), 1)
            spine_col = (max(0, body_col[0]-15), max(0, body_col[1]-10), max(0, body_col[2]-8))
            pygame.draw.line(sc, spine_col, (sx, sy-4+bob), (sx, sy+5+bob), 1)
            arm_off = int(3 * math.sin(e.walk_cycle))
            for ax, a_off, a_side in [(-7, arm_off, -1), (7, -arm_off, 1)]:
                pygame.draw.line(sc, bone_sh, (sx+ax+1, sy-2+bob), (sx+a_side*12+1, sy+6+bob+a_off), 3)
                pygame.draw.line(sc, body_col, (sx+ax, sy-3+bob), (sx+a_side*12, sy+5+bob+a_off), 2)
                pygame.draw.line(sc, bone_hi, (sx+ax-1, sy-3+bob), (sx+a_side*12-1, sy+4+bob+a_off), 1)
            sw_x = sx + 12 * fx
            pygame.draw.line(sc, (80, 80, 95), (sw_x+1, sy+4+bob), (sw_x+6*fx+1, sy-9+bob), 3)
            pygame.draw.line(sc, LIGHT_GRAY, (sw_x, sy+3+bob), (sw_x+6*fx, sy-10+bob), 2)
            pygame.draw.line(sc, (200, 200, 215), (sw_x-1, sy+3+bob), (sw_x+6*fx-1, sy-10+bob), 1)
            pygame.draw.circle(sc, (100, 90, 80), (sw_x, sy+3+bob), 3)
            pygame.draw.circle(sc, GRAY, (sw_x, sy+3+bob), 2)
            head_y = sy - 13 + bob
            pygame.draw.circle(sc, bone_sh, (sx+1, head_y+1), 7)
            pygame.draw.circle(sc, body_col, (sx, head_y), 7)
            pygame.draw.circle(sc, bone_hi, (sx-2, head_y-3), 4)
            pygame.draw.circle(sc, (min(255, bone_hi[0]+10), min(255, bone_hi[1]+8), min(255, bone_hi[2]+5)),
                               (sx-2, head_y-4), 2)
            pygame.draw.circle(sc, (20, 15, 12), (sx-3, head_y-1), 3)
            pygame.draw.circle(sc, (20, 15, 12), (sx+3, head_y-1), 3)
            eg2 = clamp(150 + 100 * math.sin(e.anim * 2))
            pygame.draw.circle(sc, (eg2, 0, 0), (sx-3, head_y-1), 2)
            pygame.draw.circle(sc, (eg2, 0, 0), (sx+3, head_y-1), 2)
            pygame.draw.circle(sc, (min(255, eg2+50), 20, 10), (sx-3, head_y-2), 1)
            pygame.draw.circle(sc, (min(255, eg2+50), 20, 10), (sx+3, head_y-2), 1)
            pygame.draw.polygon(sc, (20, 15, 12), [(sx-1, head_y+2), (sx+1, head_y+2), (sx, head_y+4)])
            pygame.draw.line(sc, bone_sh, (sx-4, head_y+5), (sx+4, head_y+5), 2)
            pygame.draw.line(sc, body_col, (sx-4, head_y+4), (sx+4, head_y+4), 1)
            for jx in range(-3, 4, 2):
                pygame.draw.line(sc, body_col, (sx+jx, head_y+4), (sx+jx, head_y+6), 1)

        elif e.kind == "ranged":
            body_col = (200, 120, 50) if not flash else WHITE
            robe_sh = (max(0, body_col[0]-40), max(0, body_col[1]-30), max(0, body_col[2]-20))
            robe_hi = (min(255, body_col[0]+35), min(255, body_col[1]+25), min(255, body_col[2]+15))
            pygame.draw.polygon(sc, robe_sh,
                [(sx-7, sy-2+bob), (sx+9, sy-2+bob), (sx+13, sy+16+bob), (sx-11, sy+16+bob)])
            pygame.draw.polygon(sc, body_col,
                [(sx-8, sy-3+bob), (sx+8, sy-3+bob), (sx+12, sy+15+bob), (sx-12, sy+15+bob)])
            pygame.draw.polygon(sc, robe_hi,
                [(sx-5, sy-1+bob), (sx+2, sy-1+bob), (sx+4, sy+10+bob), (sx-4, sy+10+bob)])
            inner = (min(255, body_col[0]+30), min(255, body_col[1]+20), min(255, body_col[2]+10))
            pygame.draw.polygon(sc, inner,
                [(sx-3, sy+bob), (sx+3, sy+bob), (sx+5, sy+15+bob), (sx-5, sy+15+bob)])
            trim_col = (min(255, body_col[0]+50), min(255, body_col[1]+35), min(255, body_col[2]+20))
            pygame.draw.line(sc, trim_col, (sx-12, sy+15+bob), (sx+12, sy+15+bob), 1)
            arm_off = int(2 * math.sin(e.walk_cycle))
            for ax, a_side in [(-8, -1), (8, 1)]:
                pygame.draw.line(sc, robe_sh, (sx+ax+1, sy+1+bob+arm_off*a_side), (sx+a_side*14+1, sy+6+bob+arm_off*a_side), 4)
                pygame.draw.line(sc, body_col, (sx+ax, sy+bob+arm_off*a_side), (sx+a_side*14, sy+5+bob+arm_off*a_side), 3)
                pygame.draw.line(sc, robe_hi, (sx+ax-1, sy+bob+arm_off*a_side), (sx+a_side*14-1, sy+4+bob+arm_off*a_side), 1)
            staff_x = sx + 14 * fx
            st_sh = (max(0, BROWN[0]-20), max(0, BROWN[1]-15), max(0, BROWN[2]-10))
            pygame.draw.line(sc, st_sh, (staff_x+1, sy+11+bob), (staff_x+1, sy-19+bob), 3)
            pygame.draw.line(sc, BROWN, (staff_x, sy+10+bob), (staff_x, sy-20+bob), 2)
            pygame.draw.line(sc, (min(255, BROWN[0]+30), min(255, BROWN[1]+20), min(255, BROWN[2]+15)),
                             (staff_x-1, sy+10+bob), (staff_x-1, sy-20+bob), 1)
            orb_glow = clamp(180 + 75 * math.sin(e.anim * 3))
            orb_s = pygame.Surface((18, 18), pygame.SRCALPHA)
            for r in range(8, 0, -1):
                a = clamp(60 * (1 - r / 8))
                pygame.draw.circle(orb_s, (orb_glow, clamp(orb_glow*0.5), 0, a), (9, 9), r)
            sc.blit(orb_s, (staff_x-9, sy-31+bob))
            pygame.draw.circle(sc, (orb_glow, clamp(orb_glow*0.5), 0), (staff_x, sy-22+bob), 5)
            pygame.draw.circle(sc, (255, clamp(orb_glow*0.7), 0), (staff_x, sy-22+bob), 3)
            pygame.draw.circle(sc, (255, 255, clamp(orb_glow*0.8)), (staff_x-1, sy-23+bob), 1)
            head_y = sy - 10 + bob
            hood_sh = (max(0, body_col[0]-50), max(0, body_col[1]-40), max(0, body_col[2]-20))
            hood_col = (max(0, body_col[0]-30), max(0, body_col[1]-20), max(0, body_col[2]-10))
            pygame.draw.polygon(sc, hood_sh, [(sx-7, head_y+5), (sx+9, head_y+5), (sx+1, head_y-9)])
            pygame.draw.polygon(sc, hood_col, [(sx-8, head_y+4), (sx+8, head_y+4), (sx, head_y-10)])
            pygame.draw.polygon(sc, (min(255, hood_col[0]+15), min(255, hood_col[1]+10), min(255, hood_col[2]+5)),
                [(sx-4, head_y+2), (sx+2, head_y+2), (sx-1, head_y-6)])
            if not e.blinking:
                for ey_x in [-2 + fx, 3 + fx]:
                    pygame.draw.circle(sc, YELLOW, (sx+ey_x, head_y), 2)
                    pygame.draw.circle(sc, (255, 255, 180), (sx+ey_x-1, head_y-1), 1)
            else:
                pygame.draw.line(sc, DARK_ORANGE, (sx-3, head_y), (sx, head_y), 1)
                pygame.draw.line(sc, DARK_ORANGE, (sx+1, head_y), (sx+4, head_y), 1)

        elif e.kind == "ghost":
            ghost_alpha = clamp(140 + 60 * math.sin(e.anim * 2))
            gs = pygame.Surface((50, 60), pygame.SRCALPHA)
            body_col = (*GHOST_WHITE, ghost_alpha) if not flash else (255, 255, 255, 200)
            wobble = int(3 * math.sin(e.anim * 3))
            inner_glow = clamp(ghost_alpha * 0.3)
            glow_s = pygame.Surface((44, 48), pygame.SRCALPHA)
            for r in range(20, 0, -2):
                a = clamp(inner_glow * (1 - r / 20) * 0.5)
                pygame.draw.circle(glow_s, (180, 200, 255, a), (22, 20), r)
            gs.blit(glow_s, (3, 2 + bob))
            sh_a = clamp(ghost_alpha * 0.4)
            pygame.draw.ellipse(gs, (GHOST_WHITE[0]//2, GHOST_WHITE[1]//2, GHOST_WHITE[2]//2, sh_a),
                                (9, 5 + bob, 32, 36))
            pygame.draw.ellipse(gs, body_col, (7, 3 + bob, 32, 36))
            hi_a = clamp(ghost_alpha * 0.6)
            pygame.draw.ellipse(gs, (min(255, GHOST_WHITE[0]+30), min(255, GHOST_WHITE[1]+25),
                                     min(255, GHOST_WHITE[2]+20), hi_a), (12, 6 + bob, 18, 18))
            spec_a = clamp(ghost_alpha * 0.35)
            pygame.draw.ellipse(gs, (255, 255, 255, spec_a), (15, 8 + bob, 10, 10))
            for wx2 in range(10, 38, 5):
                wave_y = 37 + bob + int(4 * math.sin(e.anim * 4 + wx2 * 0.5))
                w_a = clamp(ghost_alpha * (0.7 + 0.3 * math.sin(e.anim * 3 + wx2)))
                pygame.draw.circle(gs, (*GHOST_WHITE, w_a), (wx2, wave_y), 6)
                pygame.draw.circle(gs, (min(255, GHOST_WHITE[0]+20), min(255, GHOST_WHITE[1]+15),
                                        min(255, GHOST_WHITE[2]+10), clamp(w_a * 0.5)),
                                   (wx2 - 1, wave_y - 2), 3)
            eye_col = (100, 120, 200, 220)
            for ex_x in [16, 30]:
                pygame.draw.circle(gs, (60, 80, 160, 180), (ex_x + fx*2 + 1, 16 + bob + 1), 5)
                pygame.draw.circle(gs, eye_col, (ex_x + fx*2, 16 + bob), 4)
                pygame.draw.circle(gs, (140, 160, 230, 240), (ex_x + fx*2 - 1, 15 + bob), 2)
                pygame.draw.circle(gs, (40, 50, 100, 255), (ex_x + fx*3, 16 + bob), 2)
                pygame.draw.circle(gs, (180, 200, 255, 255), (ex_x + fx*3 - 1, 15 + bob), 1)
            pygame.draw.ellipse(gs, (80, 90, 140, 180), (19, 24 + bob, 10, 5))
            trail_s = pygame.Surface((30, 30), pygame.SRCALPHA)
            trail_a = clamp(ghost_alpha * 0.3)
            for r in range(12, 0, -2):
                ta = clamp(trail_a * (1 - r / 12))
                pygame.draw.circle(trail_s, (*GHOST_BLUE, ta), (15, 15), r)
            sc.blit(trail_s, (sx - 15 + wobble, sy + 8))
            sc.blit(gs, (sx - 25 + wobble, sy - 25))

        elif e.kind == "spider":
            body_col = SPIDER_BROWN if not flash else WHITE
            sp_hi = (min(255, body_col[0]+35), min(255, body_col[1]+25), min(255, body_col[2]+15))
            sp_sh = (max(0, body_col[0]-30), max(0, body_col[1]-20), max(0, body_col[2]-15))
            sp_spec = (min(255, sp_hi[0]+20), min(255, sp_hi[1]+15), min(255, sp_hi[2]+10))
            leg_phase = e.walk_cycle
            for side in [-1, 1]:
                for i2 in range(4):
                    base_ang = (i2 - 1.5) * 0.4 + side * 0.8
                    leg_anim = math.sin(leg_phase + i2 * 1.2 + side * 0.5) * 0.3
                    ang = base_ang + leg_anim
                    knee_x = sx + side * int(9 * math.cos(ang))
                    knee_y = sy - 2 + bob + int(6 * math.sin(ang))
                    foot_x = knee_x + side * int(7 * math.cos(ang + 0.5))
                    foot_y = knee_y + int(8 * abs(math.sin(ang)))
                    pygame.draw.line(sc, sp_sh, (sx+side*3+1, sy-2+bob), (knee_x+1, knee_y+1), 2)
                    pygame.draw.line(sc, body_col, (sx+side*3, sy-3+bob), (knee_x, knee_y), 1)
                    pygame.draw.line(sc, sp_hi, (sx+side*3-1, sy-3+bob), (knee_x-1, knee_y), 1)
                    pygame.draw.line(sc, sp_sh, (knee_x+1, knee_y+1), (foot_x+1, foot_y+1), 2)
                    pygame.draw.line(sc, body_col, (knee_x, knee_y), (foot_x, foot_y), 1)
                    pygame.draw.circle(sc, sp_sh, (foot_x, foot_y), 1)
            pygame.draw.ellipse(sc, sp_sh, (sx-3, sy-1+bob, 8, 7))
            pygame.draw.ellipse(sc, body_col, (sx-4, sy-2+bob, 8, 6))
            pygame.draw.ellipse(sc, sp_hi, (sx-2, sy-1+bob, 4, 3))
            head_col = (min(255, body_col[0]+20), min(255, body_col[1]+10), min(255, body_col[2]+5))
            pygame.draw.ellipse(sc, sp_sh, (sx-5, sy-5+bob, 12, 8))
            pygame.draw.ellipse(sc, head_col, (sx-6, sy-6+bob, 12, 8))
            pygame.draw.ellipse(sc, sp_hi, (sx-3, sy-4+bob, 6, 4))
            pygame.draw.ellipse(sc, sp_spec, (sx-2, sy-4+bob, 3, 2))
            mark_col = (min(255, body_col[0]+50), max(0, body_col[1]-10), max(0, body_col[2]-10))
            pygame.draw.circle(sc, mark_col, (sx, sy-1+bob), 1)
            pygame.draw.line(sc, mark_col, (sx-2, sy-2+bob), (sx+2, sy+bob), 1)
            eye_col = RED if not flash else YELLOW
            eye_hi = (min(255, eye_col[0]+60), min(255, eye_col[1]+40), min(255, eye_col[2]+30))
            for ex2 in [-3, -1, 1, 3]:
                pygame.draw.circle(sc, eye_col, (sx+ex2+fx, sy-7+bob), 1)
                if ex2 in [-3, 3]:
                    pygame.draw.circle(sc, eye_hi, (sx+ex2+fx, sy-8+bob), 1)
            fang_col = (220, 215, 200)
            pygame.draw.line(sc, sp_sh, (sx-1, sy+2+bob), (sx-2, sy+5+bob), 2)
            pygame.draw.line(sc, fang_col, (sx-1, sy+2+bob), (sx-2, sy+5+bob), 1)
            pygame.draw.line(sc, sp_sh, (sx+1, sy+2+bob), (sx+2, sy+5+bob), 2)
            pygame.draw.line(sc, fang_col, (sx+1, sy+2+bob), (sx+2, sy+5+bob), 1)

        elif e.kind == "necromancer":
            body_col = (50, 100, 40) if not flash else WHITE
            robe_sh = (max(0, body_col[0]-25), max(0, body_col[1]-30), max(0, body_col[2]-20))
            robe_hi = (min(255, body_col[0]+25), min(255, body_col[1]+35), min(255, body_col[2]+20))
            pygame.draw.polygon(sc, robe_sh,
                [(sx-9, sy-4+bob), (sx+11, sy-4+bob), (sx+16, sy+19+bob), (sx-14, sy+19+bob)])
            pygame.draw.polygon(sc, body_col,
                [(sx-10, sy-5+bob), (sx+10, sy-5+bob), (sx+15, sy+18+bob), (sx-15, sy+18+bob)])
            pygame.draw.polygon(sc, robe_hi,
                [(sx-6, sy-3+bob), (sx+1, sy-3+bob), (sx+4, sy+12+bob), (sx-5, sy+12+bob)])
            inner = (min(255, body_col[0]+20), min(255, body_col[1]+30), min(255, body_col[2]+15))
            pygame.draw.polygon(sc, inner,
                [(sx-4, sy-2+bob), (sx+4, sy-2+bob), (sx+7, sy+18+bob), (sx-7, sy+18+bob)])
            trim = (min(255, body_col[0]+40), min(255, body_col[1]+50), min(255, body_col[2]+30))
            pygame.draw.line(sc, trim, (sx-15, sy+18+bob), (sx+15, sy+18+bob), 1)
            staff_x = sx + 16 * fx
            st_sh = (40, 25, 18)
            pygame.draw.line(sc, st_sh, (staff_x+1, sy+15+bob), (staff_x+1, sy-24+bob), 3)
            pygame.draw.line(sc, (60, 40, 30), (staff_x, sy+14+bob), (staff_x, sy-25+bob), 2)
            pygame.draw.line(sc, (80, 55, 40), (staff_x-1, sy+14+bob), (staff_x-1, sy-25+bob), 1)
            skull_glow = clamp(150 + 80 * math.sin(e.anim * 3))
            skull_s = pygame.Surface((20, 20), pygame.SRCALPHA)
            for r in range(9, 0, -1):
                a = clamp(80 * (1 - r / 9))
                pygame.draw.circle(skull_s, (skull_glow, max(0, skull_glow-50), skull_glow//4, a), (10, 10), r)
            sc.blit(skull_s, (staff_x-10, sy-37+bob))
            pygame.draw.circle(sc, (skull_glow, max(0, skull_glow-50), skull_glow//4), (staff_x, sy-27+bob), 6)
            pygame.draw.circle(sc, BONE, (staff_x, sy-27+bob), 4)
            bone_hi = (min(255, BONE[0]+20), min(255, BONE[1]+15), min(255, BONE[2]+10))
            pygame.draw.circle(sc, bone_hi, (staff_x-1, sy-28+bob), 2)
            pygame.draw.circle(sc, BLACK, (staff_x-1, sy-28+bob), 1)
            pygame.draw.circle(sc, BLACK, (staff_x+1, sy-28+bob), 1)
            head_y = sy - 12 + bob
            hood_sh = (max(0, body_col[0]-35), max(0, body_col[1]-45), max(0, body_col[2]-25))
            hood_col = (max(0, body_col[0]-20), max(0, body_col[1]-30), max(0, body_col[2]-15))
            pygame.draw.polygon(sc, hood_sh, [(sx-8, head_y+5), (sx+10, head_y+5), (sx+1, head_y-11)])
            pygame.draw.polygon(sc, hood_col, [(sx-9, head_y+4), (sx+9, head_y+4), (sx, head_y-12)])
            pygame.draw.polygon(sc, (min(255, hood_col[0]+12), min(255, hood_col[1]+15), min(255, hood_col[2]+8)),
                [(sx-4, head_y+2), (sx+2, head_y+2), (sx-1, head_y-7)])
            eg = clamp(200 + 55 * math.sin(e.anim * 4))
            for ey_x in [-3 + fx, 3 + fx]:
                pygame.draw.circle(sc, (0, max(0, eg-40), 0), (sx+ey_x+1, head_y+1), 4)
                pygame.draw.circle(sc, (0, eg, 0), (sx+ey_x, head_y), 3)
                pygame.draw.circle(sc, (0, min(255, eg+50), 0), (sx+ey_x, head_y), 1)
                pygame.draw.circle(sc, (40, min(255, eg+80), 40), (sx+ey_x-1, head_y-1), 1)
            for i2 in range(3):
                orb_a = e.anim * 2 + i2 * TAU / 3
                ox2 = sx + int(18 * math.cos(orb_a))
                oy2 = sy - 5 + bob + int(10 * math.sin(orb_a))
                orb_s = pygame.Surface((14, 14), pygame.SRCALPHA)
                for r in range(6, 0, -1):
                    oa = clamp(100 * (1 - r / 6))
                    pygame.draw.circle(orb_s, (*NECRO_GREEN, oa), (7, 7), r)
                sc.blit(orb_s, (ox2-7, oy2-7))
                pygame.draw.circle(sc, NECRO_GREEN, (ox2, oy2), 3)
                n_hi = (min(255, NECRO_GREEN[0]+50), min(255, NECRO_GREEN[1]+50), NECRO_GREEN[2])
                pygame.draw.circle(sc, n_hi, (ox2-1, oy2-1), 1)

        elif e.kind == "golem":
            body_col = GOLEM_GRAY if not flash else WHITE
            g_hi = (min(255, body_col[0]+30), min(255, body_col[1]+30), min(255, body_col[2]+30))
            g_sh = (max(0, body_col[0]-25), max(0, body_col[1]-25), max(0, body_col[2]-25))
            g_spec = (min(255, g_hi[0]+15), min(255, g_hi[1]+15), min(255, g_hi[2]+15))
            leg_off = int(3 * math.sin(e.walk_cycle * 0.5))
            for lx, lo in [(-7, leg_off), (0, -leg_off)]:
                pygame.draw.rect(sc, (max(0, GOLEM_DARK[0]-15), max(0, GOLEM_DARK[1]-15), max(0, GOLEM_DARK[2]-15)),
                                 (sx+lx+1+lo, sy+9+bob, 8, 14))
                pygame.draw.rect(sc, GOLEM_DARK, (sx+lx+lo, sy+8+bob, 8, 14))
                pygame.draw.rect(sc, (min(255, GOLEM_DARK[0]+20), min(255, GOLEM_DARK[1]+20), min(255, GOLEM_DARK[2]+20)),
                                 (sx+lx+lo, sy+8+bob, 2, 12))
            pygame.draw.rect(sc, g_sh, (sx-13, sy-9+bob, 28, 22))
            pygame.draw.rect(sc, body_col, (sx-14, sy-10+bob, 28, 22))
            pygame.draw.rect(sc, g_hi, (sx-14, sy-10+bob, 28, 3))
            pygame.draw.rect(sc, g_hi, (sx-14, sy-10+bob, 3, 22))
            pygame.draw.rect(sc, g_spec, (sx-12, sy-8+bob, 10, 6))
            crack_col = (max(0, body_col[0]-20), max(0, body_col[1]-20), max(0, body_col[2]-20))
            crack_hi = (min(255, body_col[0]+10), min(255, body_col[1]+10), min(255, body_col[2]+10))
            for cy2 in range(-8, 10, 4):
                pygame.draw.line(sc, crack_col, (sx-10, sy+cy2+bob), (sx-4, sy+cy2+2+bob), 1)
                pygame.draw.line(sc, crack_hi, (sx-10, sy+cy2-1+bob), (sx-4, sy+cy2+1+bob), 1)
                pygame.draw.line(sc, crack_col, (sx+4, sy+cy2+bob), (sx+10, sy+cy2-1+bob), 1)
            rune_glow = clamp(100 + 80 * math.sin(e.anim * 2))
            rune_s = pygame.Surface((14, 14), pygame.SRCALPHA)
            for r in range(6, 0, -1):
                ra = clamp(80 * (1 - r / 6))
                pygame.draw.circle(rune_s, (rune_glow, rune_glow//2, 0, ra), (7, 7), r)
            sc.blit(rune_s, (sx-7, sy-9+bob))
            pygame.draw.circle(sc, (rune_glow, rune_glow//2, 0), (sx, sy-2+bob), 3)
            pygame.draw.circle(sc, (min(255, rune_glow+40), min(255, rune_glow//2+20), 0), (sx-1, sy-3+bob), 1)
            arm_off = int(2 * math.sin(e.walk_cycle * 0.5))
            for ax, aw, ao in [(-20, 8, arm_off), (12, 8, -arm_off)]:
                pygame.draw.rect(sc, g_sh, (sx+ax+1, sy-7+bob+ao, aw, 16))
                pygame.draw.rect(sc, body_col, (sx+ax, sy-8+bob+ao, aw, 16))
                pygame.draw.rect(sc, g_hi, (sx+ax, sy-8+bob+ao, aw, 2))
                pygame.draw.rect(sc, g_hi, (sx+ax, sy-8+bob+ao, 2, 14))
            for fx2, fo in [(-22, arm_off), (12, -arm_off)]:
                fist_sh = (max(0, GOLEM_DARK[0]-12), max(0, GOLEM_DARK[1]-12), max(0, GOLEM_DARK[2]-12))
                pygame.draw.rect(sc, fist_sh, (sx+fx2+1, sy+7+bob+fo, 10, 8))
                pygame.draw.rect(sc, GOLEM_DARK, (sx+fx2, sy+6+bob+fo, 10, 8))
                pygame.draw.rect(sc, (min(255, GOLEM_DARK[0]+15), min(255, GOLEM_DARK[1]+15), min(255, GOLEM_DARK[2]+15)),
                                 (sx+fx2, sy+6+bob+fo, 10, 2))
            head_y = sy - 16 + bob
            pygame.draw.rect(sc, g_sh, (sx-7, head_y-3, 16, 12))
            pygame.draw.rect(sc, body_col, (sx-8, head_y-4, 16, 12))
            pygame.draw.rect(sc, g_hi, (sx-8, head_y-4, 16, 2))
            pygame.draw.rect(sc, g_hi, (sx-8, head_y-4, 2, 10))
            pygame.draw.rect(sc, g_spec, (sx-6, head_y-2, 6, 4))
            eg = clamp(180 + 60 * math.sin(e.anim * 1.5))
            for ex, ew in [(-5, 4), (1, 4)]:
                pygame.draw.rect(sc, (max(0, eg-30), max(0, eg//2-15), 0), (sx+ex+1, head_y+1, ew, 3))
                pygame.draw.rect(sc, (eg, eg//2, 0), (sx+ex, head_y, ew, 3))
                pygame.draw.rect(sc, (min(255, eg+30), min(255, eg//2+15), 0), (sx+ex, head_y, ew, 1))
            pygame.draw.line(sc, g_sh, (sx-4, head_y+6), (sx+4, head_y+6), 3)
            pygame.draw.line(sc, GOLEM_DARK, (sx-4, head_y+5), (sx+4, head_y+5), 2)

        elif e.kind == "demon":
            body_col = DEMON_RED if not flash else WHITE
            d_hi = (min(255, body_col[0]+40), min(255, body_col[1]+20), min(255, body_col[2]+10))
            d_sh = (max(0, body_col[0]-40), max(0, body_col[1]-15), max(0, body_col[2]-10))
            d_spec = (min(255, d_hi[0]+20), min(255, d_hi[1]+15), min(255, d_hi[2]+10))
            wing_phase = math.sin(e.anim * 5) * 0.6
            wing_y = sy - 6 + bob
            lw = int(16 * (0.5 + 0.5 * math.cos(wing_phase)))
            wing_col = (max(0, body_col[0]-30), max(0, body_col[1]-10), max(0, body_col[2]-10))
            wing_hi = (min(255, wing_col[0]+20), min(255, wing_col[1]+10), min(255, wing_col[2]+5))
            wing_sh = (max(0, wing_col[0]-20), max(0, wing_col[1]-8), max(0, wing_col[2]-5))
            for side in [-1, 1]:
                wx = sx + side * 4
                wl = side * lw
                pygame.draw.polygon(sc, wing_sh,
                    [(wx, wing_y+1), (wx+wl, wing_y-11), (wx+wl-side*6, wing_y+5)])
                pygame.draw.polygon(sc, wing_col,
                    [(wx, wing_y), (wx+wl, wing_y-12), (wx+wl-side*6, wing_y+4)])
                membrane = (max(0, wing_col[0]-10), max(0, wing_col[1]-5), max(0, wing_col[2]-3))
                pygame.draw.polygon(sc, membrane,
                    [(wx, wing_y), (wx+wl*7//10, wing_y-8), (wx+wl*5//10, wing_y+2)])
                pygame.draw.line(sc, wing_hi, (wx, wing_y), (wx+wl, wing_y-12), 1)
                pygame.draw.line(sc, wing_hi, (wx, wing_y), (wx+wl//2, wing_y-6), 1)
            leg_off = int(3 * math.sin(e.walk_cycle))
            leg_col = (max(0, body_col[0]-40), 0, 0)
            leg_hi = (max(0, body_col[0]-20), 10, 5)
            for lx, lo in [(-4, leg_off), (1, -leg_off)]:
                pygame.draw.rect(sc, (max(0, leg_col[0]-10), 0, 0), (sx+lx+lo+1, sy+7+bob, 3, 10))
                pygame.draw.rect(sc, leg_col, (sx+lx+lo, sy+6+bob, 3, 10))
                pygame.draw.line(sc, leg_hi, (sx+lx+lo, sy+6+bob), (sx+lx+lo, sy+15+bob), 1)
            pygame.draw.ellipse(sc, d_sh, (sx-7, sy-7+bob, 16, 16))
            pygame.draw.ellipse(sc, body_col, (sx-8, sy-8+bob, 16, 16))
            pygame.draw.ellipse(sc, d_hi, (sx-5, sy-5+bob, 10, 8))
            pygame.draw.ellipse(sc, d_spec, (sx-3, sy-4+bob, 6, 4))
            head_y = sy - 14 + bob
            pygame.draw.circle(sc, d_sh, (sx+1, head_y+1), 8)
            pygame.draw.circle(sc, body_col, (sx, head_y), 8)
            pygame.draw.circle(sc, d_hi, (sx-2, head_y-3), 5)
            pygame.draw.circle(sc, d_spec, (sx-2, head_y-4), 2)
            horn_col = (min(255, body_col[0]+40), body_col[1], body_col[2])
            horn_hi = (min(255, horn_col[0]+25), min(255, horn_col[1]+10), min(255, horn_col[2]+5))
            for side in [-1, 1]:
                hx = sx + side * 7
                pygame.draw.polygon(sc, horn_col,
                    [(hx, head_y-4), (hx+side*3, head_y-16), (hx-side*3, head_y-6)])
                pygame.draw.polygon(sc, horn_hi,
                    [(hx, head_y-5), (hx+side*2, head_y-14), (hx-side*2, head_y-6)])
            eg = clamp(200 + 55 * math.sin(e.anim * 4))
            for ey_x in [-3 + fx, 3 + fx]:
                pygame.draw.circle(sc, (max(0, eg-30), max(0, eg//3-10), 0), (sx+ey_x+1, head_y+1), 4)
                pygame.draw.circle(sc, (eg, eg//3, 0), (sx+ey_x, head_y), 3)
                pygame.draw.circle(sc, YELLOW, (sx+ey_x, head_y), 1)
                pygame.draw.circle(sc, (255, 255, 150), (sx+ey_x-1, head_y-1), 1)
            mouth_open = int(2 + 2 * abs(math.sin(e.anim * 3)))
            pygame.draw.ellipse(sc, (60, 0, 0), (sx-3+fx, head_y+3, 6, mouth_open+1))
            pygame.draw.ellipse(sc, (80, 0, 0), (sx-3+fx, head_y+3, 6, mouth_open))
            pygame.draw.ellipse(sc, (120, 20, 0), (sx-2+fx, head_y+3, 4, max(1, mouth_open-1)))
            fire_glow = clamp(120 + 60 * math.sin(e.anim * 5))
            hand_x = sx + 10 * fx
            hand_y = sy + bob
            fire_s = pygame.Surface((16, 16), pygame.SRCALPHA)
            for r in range(7, 0, -1):
                fa = clamp(80 * (1 - r / 7))
                pygame.draw.circle(fire_s, (fire_glow, fire_glow//3, 0, fa), (8, 8), r)
            sc.blit(fire_s, (hand_x-8, hand_y-8))
            pygame.draw.circle(sc, (fire_glow, fire_glow//3, 0), (hand_x, hand_y), 4)
            pygame.draw.circle(sc, (255, fire_glow//2, 0), (hand_x, hand_y), 2)
            pygame.draw.circle(sc, (255, 255, fire_glow//2), (hand_x-1, hand_y-1), 1)
            tail_sway = int(5 * math.sin(e.anim * 2))
            tail_end_x = sx - 8*fx + tail_sway
            tail_end_y = sy + 16 + bob
            pygame.draw.line(sc, d_sh, (sx+1, sy+9+bob), (tail_end_x+1, tail_end_y+1), 3)
            pygame.draw.line(sc, body_col, (sx, sy+8+bob), (tail_end_x, tail_end_y), 2)
            pygame.draw.line(sc, d_hi, (sx-1, sy+8+bob), (tail_end_x-1, tail_end_y-1), 1)
            tail_tip = (min(255, body_col[0]+30), body_col[1], body_col[2])
            pygame.draw.circle(sc, d_sh, (tail_end_x+1, tail_end_y+1), 4)
            pygame.draw.circle(sc, tail_tip, (tail_end_x, tail_end_y), 3)
            pygame.draw.circle(sc, d_hi, (tail_end_x-1, tail_end_y-1), 1)

        all_enemy_kinds = ("enemy", "ranged", "boss", "bat", "skeleton", "ghost", "spider", "necromancer", "golem", "demon", "frost_lich", "demon_king")
        if e.alive and e.hp < e.max_hp and e.kind in all_enemy_kinds:
            bw = 24 if e.kind not in ("boss", "frost_lich", "demon_king") else 50
            bx2 = sx - bw // 2
            by2 = sy - 22 if e.kind != "golem" else sy - 28
            pygame.draw.rect(self.screen, (30, 10, 10), (bx2 - 1, by2 - 1, bw + 2, 6), border_radius=2)
            pygame.draw.rect(self.screen, DARK_RED, (bx2, by2, bw, 4), border_radius=2)
            fill = max(0, int(bw * e.hp / e.max_hp))
            bar_col = GREEN if e.hp > e.max_hp * 0.5 else YELLOW if e.hp > e.max_hp * 0.25 else RED
            pygame.draw.rect(self.screen, bar_col, (bx2, by2, fill, 4), border_radius=2)

    def draw_boss_character(self, sx, sy, entity):
        e = entity
        bob = int(3 * math.sin(e.anim * 0.8))
        fx = e.facing_x
        flash = e.hit_timer > 0
        phase = e.boss_phase
        sc = self.screen

        for trail_x, trail_y, trail_life in e.shadow_trail:
            tx, ty = trail_x - self.cam_x + self.shake_x, trail_y - self.cam_y + self.shake_y
            alpha = clamp(trail_life * 200)
            ts = pygame.Surface((36, 36), pygame.SRCALPHA)
            for r in range(16, 0, -2):
                a = clamp(alpha * (1 - r / 16) * 0.6)
                pygame.draw.circle(ts, (80, 30, 100, a), (18, 18), r)
            sc.blit(ts, (int(tx) - 18, int(ty) - 18))

        shadow = pygame.Surface((54, 16), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 45), (2, 2, 50, 12))
        pygame.draw.ellipse(shadow, (0, 0, 0, 75), (8, 4, 38, 8))
        sc.blit(shadow, (sx - 27, sy + 20))

        if phase >= 2:
            aura_r = 30 + int(8 * math.sin(e.anim * 2))
            aura_col = (120, 40, 160) if phase == 2 else (200, 50, 50)
            aura_s = pygame.Surface((aura_r*2+10, aura_r*2+10), pygame.SRCALPHA)
            for r in range(aura_r, 0, -3):
                a = clamp(40 * (1 - r / aura_r))
                pygame.draw.circle(aura_s, (*aura_col, a), (aura_r+5, aura_r+5), r)
            sc.blit(aura_s, (sx-aura_r-5, sy-aura_r-5+bob))

        body_col = DARK_PURPLE if not flash else WHITE
        b_hi = (min(255, body_col[0]+35), min(255, body_col[1]+25), min(255, body_col[2]+40))
        b_sh = (max(0, body_col[0]-25), max(0, body_col[1]-18), max(0, body_col[2]-25))
        b_spec = (min(255, b_hi[0]+20), min(255, b_hi[1]+15), min(255, b_hi[2]+20))

        leg_col = (50, 25, 60)
        leg_hi = (70, 40, 80)
        leg_sh = (35, 15, 45)
        leg_off = int(5 * math.sin(e.walk_cycle * 0.7))
        for lx, lo in [(-8, leg_off), (2, -leg_off)]:
            pygame.draw.rect(sc, leg_sh, (sx+lx+lo+1, sy+11+bob, 6, 14))
            pygame.draw.rect(sc, leg_col, (sx+lx+lo, sy+10+bob, 6, 14))
            pygame.draw.rect(sc, leg_hi, (sx+lx+lo, sy+10+bob, 2, 12))
        boot_col = (40, 20, 50)
        boot_hi = (55, 35, 65)
        for bx, bo in [(-9, leg_off), (1, -leg_off)]:
            pygame.draw.rect(sc, (30, 12, 38), (bx+sx+bo+1, sy+23+bob, 8, 5))
            pygame.draw.rect(sc, boot_col, (bx+sx+bo, sy+22+bob, 8, 5))
            pygame.draw.rect(sc, boot_hi, (bx+sx+bo, sy+22+bob, 8, 1))

        cape_sway = int(5 * math.sin(e.anim * 1.5))
        cape_col = (60, 10, 20) if phase < 3 else (120, 20, 20)
        cape_sh = (max(0, cape_col[0]-20), max(0, cape_col[1]-5), max(0, cape_col[2]-8))
        cape_hi = (min(255, cape_col[0]+25), min(255, cape_col[1]+10), min(255, cape_col[2]+12))
        pygame.draw.polygon(sc, cape_sh,
            [(sx-13, sy-5+bob), (sx+15, sy-5+bob), (sx+11+cape_sway, sy+26+bob), (sx-9+cape_sway, sy+26+bob)])
        pygame.draw.polygon(sc, cape_col,
            [(sx-14, sy-6+bob), (sx+14, sy-6+bob), (sx+10+cape_sway, sy+25+bob), (sx-10+cape_sway, sy+25+bob)])
        pygame.draw.polygon(sc, cape_hi,
            [(sx-10, sy-4+bob), (sx+4, sy-4+bob), (sx+2+cape_sway, sy+20+bob), (sx-8+cape_sway, sy+20+bob)])

        pygame.draw.rect(sc, b_sh, (sx-15, sy-9+bob, 32, 24))
        pygame.draw.rect(sc, body_col, (sx-16, sy-10+bob, 32, 24))
        pygame.draw.rect(sc, b_hi, (sx-16, sy-10+bob, 32, 3))
        pygame.draw.rect(sc, b_hi, (sx-16, sy-10+bob, 3, 22))
        pygame.draw.rect(sc, b_spec, (sx-13, sy-7+bob, 12, 6))
        for ay in range(-8, 12, 4):
            plate_col = (min(255, body_col[0]+20), min(255, body_col[1]+15), min(255, body_col[2]+25))
            plate_hi = (min(255, plate_col[0]+15), min(255, plate_col[1]+10), min(255, plate_col[2]+15))
            pygame.draw.line(sc, plate_col, (sx-14, sy+ay+bob), (sx+14, sy+ay+bob), 1)
            pygame.draw.line(sc, plate_hi, (sx-14, sy+ay-1+bob), (sx+6, sy+ay-1+bob), 1)

        arm_off = int(4 * math.sin(e.walk_cycle + 1))
        for ax, aw, ao in [(-20, 6, arm_off), (14, 6, -arm_off)]:
            pygame.draw.rect(sc, b_sh, (sx+ax+1, sy-5+bob+ao, aw, 14))
            pygame.draw.rect(sc, body_col, (sx+ax, sy-6+bob+ao, aw, 14))
            pygame.draw.rect(sc, b_hi, (sx+ax, sy-6+bob+ao, aw, 2))
            pygame.draw.rect(sc, b_hi, (sx+ax, sy-6+bob+ao, 2, 12))
        gaunt = (40, 40, 50)
        gaunt_hi = (60, 58, 72)
        gaunt_sh = (28, 28, 36)
        for gx, go in [(-21, arm_off), (13, -arm_off)]:
            pygame.draw.rect(sc, gaunt_sh, (sx+gx+1, sy+7+bob+go, 8, 6))
            pygame.draw.rect(sc, gaunt, (sx+gx, sy+6+bob+go, 8, 6))
            pygame.draw.rect(sc, gaunt_hi, (sx+gx, sy+6+bob+go, 8, 1))

        sword_x = sx + 18 * fx
        sw_bob = bob - arm_off if fx > 0 else bob + arm_off
        pygame.draw.line(sc, (40, 40, 55), (sword_x+1, sy+7+sw_bob), (sword_x+6*fx+1, sy-21+sw_bob), 4)
        pygame.draw.line(sc, (60, 60, 80), (sword_x, sy+6+sw_bob), (sword_x+6*fx, sy-22+sw_bob), 3)
        pygame.draw.line(sc, (120, 80, 160), (sword_x, sy+6+sw_bob), (sword_x+6*fx, sy-22+sw_bob), 1)
        pygame.draw.line(sc, (160, 120, 200), (sword_x-1, sy+5+sw_bob), (sword_x+6*fx-1, sy-22+sw_bob), 1)
        gold_sh = (max(0, GOLD[0]-30), max(0, GOLD[1]-25), max(0, GOLD[2]-15))
        pygame.draw.line(sc, gold_sh, (sword_x-5, sy+5+sw_bob), (sword_x+5, sy+5+sw_bob), 3)
        pygame.draw.line(sc, GOLD, (sword_x-5, sy+4+sw_bob), (sword_x+5, sy+4+sw_bob), 2)
        pygame.draw.line(sc, (min(255, GOLD[0]+30), min(255, GOLD[1]+20), min(255, GOLD[2]+15)),
                         (sword_x-4, sy+3+sw_bob), (sword_x+4, sy+3+sw_bob), 1)

        head_y = sy - 18 + bob
        pygame.draw.circle(sc, b_sh, (sx+1, head_y+1), 10)
        pygame.draw.circle(sc, body_col, (sx, head_y), 10)
        pygame.draw.circle(sc, b_hi, (sx-3, head_y-4), 6)
        pygame.draw.circle(sc, b_spec, (sx-3, head_y-5), 3)
        helm = (50, 50, 60)
        helm_hi = (70, 68, 82)
        helm_sh = (35, 35, 42)
        pygame.draw.arc(sc, helm_sh, pygame.Rect(sx-10, head_y-11, 22, 16), 0, PI, 4)
        pygame.draw.arc(sc, helm, pygame.Rect(sx-11, head_y-12, 22, 16), 0, PI, 3)
        pygame.draw.arc(sc, helm_hi, pygame.Rect(sx-11, head_y-12, 18, 12), 0.2, PI-0.2, 1)
        pygame.draw.rect(sc, helm_sh, (sx-1, head_y-12, 4, 6))
        pygame.draw.rect(sc, helm, (sx-2, head_y-12, 4, 6))
        pygame.draw.rect(sc, helm_hi, (sx-2, head_y-12, 1, 5))

        horn_col = GOLD if phase < 3 else RED
        horn_hi = (min(255, horn_col[0]+40), min(255, horn_col[1]+30), min(255, horn_col[2]+20))
        horn_sh = (max(0, horn_col[0]-30), max(0, horn_col[1]-25), max(0, horn_col[2]-15))
        for side in [-1, 1]:
            hx = sx + side * 10
            pygame.draw.polygon(sc, horn_sh, [(hx, head_y-7), (hx+side*4+1, head_y-21), (hx-side*4, head_y-7)])
            pygame.draw.polygon(sc, horn_col, [(hx, head_y-8), (hx+side*4, head_y-22), (hx-side*4, head_y-8)])
            pygame.draw.polygon(sc, horn_hi, [(hx-side*1, head_y-9), (hx+side*3, head_y-20), (hx-side*3, head_y-9)])
        if phase >= 2:
            pygame.draw.polygon(sc, horn_sh, [(sx-2, head_y-9), (sx+1, head_y-25), (sx+4, head_y-9)])
            pygame.draw.polygon(sc, horn_col, [(sx-3, head_y-10), (sx, head_y-26), (sx+3, head_y-10)])
            pygame.draw.polygon(sc, horn_hi, [(sx-2, head_y-11), (sx-1, head_y-24), (sx+1, head_y-11)])

        eg = clamp(200 + 55 * math.sin(e.anim * 3))
        eye_col = (eg, 30, 30) if phase < 3 else (eg, eg//2, 0)
        eye_sh = (max(0, eye_col[0]-40), max(0, eye_col[1]-15), max(0, eye_col[2]-10))
        for ey_x in [-4+fx, 4+fx]:
            pygame.draw.circle(sc, eye_sh, (sx+ey_x+1, head_y+1), 5)
            pygame.draw.circle(sc, eye_col, (sx+ey_x, head_y), 4)
            pygame.draw.circle(sc, YELLOW, (sx+ey_x, head_y), 2)
            pygame.draw.circle(sc, (255, 255, 180), (sx+ey_x-1, head_y-1), 1)

        mouth_open = int(2 + 2 * abs(math.sin(e.anim * 2)))
        pygame.draw.ellipse(sc, (30, 0, 0), (sx-4+fx, head_y+4, 8, mouth_open+1))
        pygame.draw.ellipse(sc, (40, 0, 0), (sx-4+fx, head_y+5, 8, mouth_open))
        for tx2 in range(-3, 4, 2):
            pygame.draw.line(sc, (220, 220, 230), (sx+tx2+fx, head_y+5), (sx+tx2+fx, head_y+6), 1)

        if e.hp < e.max_hp:
            bw = 60
            bx2 = sx - bw // 2
            by2 = sy - 35
            pygame.draw.rect(sc, (20, 5, 5), (bx2-1, by2-1, bw+2, 8), border_radius=3)
            pygame.draw.rect(sc, DARK_RED, (bx2, by2, bw, 6), border_radius=3)
            fill = max(0, int(bw * e.hp / e.max_hp))
            bar_col = PURPLE if e.hp > e.max_hp*0.5 else ORANGE if e.hp > e.max_hp*0.2 else RED
            for px in range(fill):
                frac = px / bw
                r2 = min(255, bar_col[0] + int(40 * frac))
                g2 = min(255, bar_col[1] + int(20 * frac))
                b2 = min(255, bar_col[2] + int(15 * frac))
                pygame.draw.line(sc, (r2, g2, b2), (bx2+px, by2), (bx2+px, by2+5))
            pygame.draw.rect(sc, (120, 80, 160), (bx2, by2, bw, 6), 1, border_radius=3)
            pygame.draw.line(sc, (min(255, bar_col[0]+60), min(255, bar_col[1]+40), min(255, bar_col[2]+30)),
                             (bx2+1, by2+1), (bx2+fill-1, by2+1), 1)
            phase_txt = self.font_tiny.render(f"Phase {phase}", True, GOLD if phase > 1 else GRAY)
            sc.blit(phase_txt, (bx2, by2-12))

    def draw_frost_lich(self, sx, sy, entity):
        e = entity
        bob = int(4 * math.sin(e.anim * 0.7))
        fx = e.facing_x
        flash = e.hit_timer > 0
        phase = e.boss_phase
        sc = self.screen

        for trail_x, trail_y, trail_life in e.shadow_trail:
            tx, ty = trail_x - self.cam_x + self.shake_x, trail_y - self.cam_y + self.shake_y
            alpha = clamp(trail_life * 180)
            ts = pygame.Surface((36, 36), pygame.SRCALPHA)
            for r in range(16, 0, -2):
                a = clamp(alpha * (1 - r/16) * 0.6)
                pygame.draw.circle(ts, (100, 180, 255, a), (18, 18), r)
            sc.blit(ts, (int(tx)-18, int(ty)-18))

        shadow = pygame.Surface((54, 16), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 40), (2, 2, 50, 12))
        pygame.draw.ellipse(shadow, (0, 0, 0, 70), (8, 4, 38, 8))
        sc.blit(shadow, (sx-27, sy+22))

        if phase >= 2:
            aura_r = 35 + int(10 * math.sin(e.anim * 1.5))
            aura_col = ICE_BLUE if phase == 2 else FROST
            aura_s = pygame.Surface((aura_r*2+10, aura_r*2+10), pygame.SRCALPHA)
            for r in range(aura_r, 0, -3):
                a = clamp(35 * (1 - r / aura_r))
                pygame.draw.circle(aura_s, (*aura_col, a), (aura_r+5, aura_r+5), r)
            sc.blit(aura_s, (sx-aura_r-5, sy-aura_r-5+bob))

        body_col = DARK_ICE if not flash else WHITE
        robe_sh = (max(0, body_col[0]-25), max(0, body_col[1]-30), max(0, body_col[2]-20))
        robe_hi = (min(255, body_col[0]+30), min(255, body_col[1]+35), min(255, body_col[2]+25))

        pygame.draw.polygon(sc, robe_sh,
            [(sx-13, sy-7+bob), (sx+15, sy-7+bob), (sx+21, sy+26+bob), (sx-19, sy+26+bob)])
        pygame.draw.polygon(sc, body_col,
            [(sx-14, sy-8+bob), (sx+14, sy-8+bob), (sx+20, sy+25+bob), (sx-20, sy+25+bob)])
        pygame.draw.polygon(sc, robe_hi,
            [(sx-8, sy-5+bob), (sx+3, sy-5+bob), (sx+8, sy+18+bob), (sx-6, sy+18+bob)])
        inner_col = (min(255, body_col[0]+20), min(255, body_col[1]+30), min(255, body_col[2]+20))
        pygame.draw.polygon(sc, inner_col,
            [(sx-6, sy-4+bob), (sx+6, sy-4+bob), (sx+10, sy+25+bob), (sx-10, sy+25+bob)])
        trim = (min(255, body_col[0]+45), min(255, body_col[1]+50), min(255, body_col[2]+35))
        pygame.draw.line(sc, trim, (sx-20, sy+25+bob), (sx+20, sy+25+bob), 1)

        staff_x = sx + 20 * fx
        st_sh = (150, 170, 190)
        pygame.draw.line(sc, st_sh, (staff_x+1, sy+21+bob), (staff_x+1, sy-29+bob), 4)
        pygame.draw.line(sc, (180, 200, 220), (staff_x, sy+20+bob), (staff_x, sy-30+bob), 3)
        pygame.draw.line(sc, (200, 220, 240), (staff_x-1, sy+20+bob), (staff_x-1, sy-30+bob), 1)
        crystal_glow = clamp(200 + 55 * math.sin(e.anim * 3))
        cryst_s = pygame.Surface((22, 22), pygame.SRCALPHA)
        for r in range(10, 0, -1):
            ca = clamp(80 * (1 - r/10))
            pygame.draw.circle(cryst_s, (crystal_glow, min(255, crystal_glow+30), 255, ca), (11, 11), r)
        sc.blit(cryst_s, (staff_x-11, sy-47+bob))
        pygame.draw.polygon(sc, (max(0, crystal_glow-30), max(0, min(255, crystal_glow)), 220),
            [(staff_x-5+1, sy-29+bob), (staff_x+1, sy-41+bob), (staff_x+5+1, sy-29+bob)])
        pygame.draw.polygon(sc, (crystal_glow, min(255, crystal_glow+30), 255),
            [(staff_x-5, sy-30+bob), (staff_x, sy-42+bob), (staff_x+5, sy-30+bob)])
        pygame.draw.polygon(sc, (255, 255, 255),
            [(staff_x-3, sy-32+bob), (staff_x, sy-40+bob), (staff_x+3, sy-32+bob)])
        pygame.draw.polygon(sc, (255, 255, min(255, crystal_glow+50)),
            [(staff_x-1, sy-34+bob), (staff_x, sy-38+bob), (staff_x+1, sy-34+bob)])

        for i2 in range(6):
            snow_a = e.anim * 1.5 + i2 * TAU / 6
            snow_r = 25 + int(8 * math.sin(e.anim + i2))
            snow_x = sx + int(snow_r * math.cos(snow_a))
            snow_y = sy + bob + int(snow_r * 0.6 * math.sin(snow_a))
            snow_s = pygame.Surface((8, 8), pygame.SRCALPHA)
            pygame.draw.circle(snow_s, (*FROST, 100), (4, 4), 3)
            pygame.draw.circle(snow_s, (*FROST, 200), (4, 4), 2)
            sc.blit(snow_s, (snow_x-4, snow_y-4))

        head_y = sy - 16 + bob
        pygame.draw.circle(sc, robe_sh, (sx+1, head_y+1), 12)
        pygame.draw.circle(sc, body_col, (sx, head_y), 12)
        pygame.draw.circle(sc, robe_hi, (sx-3, head_y-4), 8)
        pygame.draw.circle(sc, (min(255, robe_hi[0]+15), min(255, robe_hi[1]+12), min(255, robe_hi[2]+10)),
                           (sx-3, head_y-5), 4)
        crown_col = (180, 220, 255) if phase < 3 else (255, 200, 200)
        crown_hi = (min(255, crown_col[0]+30), min(255, crown_col[1]+20), min(255, crown_col[2]+10))
        crown_sh = (max(0, crown_col[0]-30), max(0, crown_col[1]-25), max(0, crown_col[2]-15))
        for cx, w in [(-10, -6), (-2, 0), (2, 6)]:
            ht = -20 if cx != -2 else -24
            pygame.draw.polygon(sc, crown_sh, [(sx+cx, head_y-7), (sx+(cx+w)//2+1, head_y+ht-1), (sx+w, head_y-7)])
            pygame.draw.polygon(sc, crown_col, [(sx+cx, head_y-8), (sx+(cx+w)//2, head_y+ht), (sx+w, head_y-8)])
            pygame.draw.polygon(sc, crown_hi, [(sx+cx+1, head_y-9), (sx+(cx+w)//2-1, head_y+ht+2), (sx+w-1, head_y-9)])

        eg = clamp(200 + 55 * math.sin(e.anim * 3))
        eye_col = (0, eg, 255)
        eye_sh = (0, max(0, eg-40), 200)
        for ey_x in [-4+fx, 4+fx]:
            pygame.draw.circle(sc, eye_sh, (sx+ey_x+1, head_y+1), 5)
            pygame.draw.circle(sc, eye_col, (sx+ey_x, head_y), 4)
            pygame.draw.circle(sc, (200, 240, 255), (sx+ey_x, head_y), 2)
            pygame.draw.circle(sc, (240, 255, 255), (sx+ey_x-1, head_y-1), 1)

        if e.hp < e.max_hp:
            bw = 60
            bx2 = sx - bw // 2
            by2 = sy - 40
            pygame.draw.rect(sc, (10, 15, 25), (bx2-1, by2-1, bw+2, 8), border_radius=3)
            pygame.draw.rect(sc, DARK_ICE, (bx2, by2, bw, 6), border_radius=3)
            fill = max(0, int(bw * e.hp / e.max_hp))
            bar_col = ICE_BLUE if e.hp > e.max_hp*0.5 else YELLOW if e.hp > e.max_hp*0.2 else RED
            for px in range(fill):
                frac = px / bw
                r2 = min(255, bar_col[0] + int(30 * frac))
                g2 = min(255, bar_col[1] + int(25 * frac))
                b2 = min(255, bar_col[2] + int(20 * frac))
                pygame.draw.line(sc, (r2, g2, b2), (bx2+px, by2), (bx2+px, by2+5))
            pygame.draw.rect(sc, FROST, (bx2, by2, bw, 6), 1, border_radius=3)
            pygame.draw.line(sc, (min(255, bar_col[0]+50), min(255, bar_col[1]+40), min(255, bar_col[2]+30)),
                             (bx2+1, by2+1), (bx2+fill-1, by2+1), 1)
            name = self.font_tiny.render(f"Frost Lich - Phase {phase}", True, FROST)
            sc.blit(name, (bx2, by2-14))

    def draw_demon_king(self, sx, sy, entity):
        e = entity
        bob = int(4 * math.sin(e.anim * 0.6))
        fx = e.facing_x
        flash = e.hit_timer > 0
        phase = e.boss_phase
        sc = self.screen

        for trail_x, trail_y, trail_life in e.shadow_trail:
            tx, ty = trail_x - self.cam_x + self.shake_x, trail_y - self.cam_y + self.shake_y
            alpha = clamp(trail_life * 200)
            ts = pygame.Surface((40, 40), pygame.SRCALPHA)
            for r in range(18, 0, -2):
                a = clamp(alpha * (1 - r/18) * 0.6)
                pygame.draw.circle(ts, (200, 50, 20, a), (20, 20), r)
            sc.blit(ts, (int(tx)-20, int(ty)-20))

        shadow = pygame.Surface((64, 18), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 50), (2, 2, 60, 14))
        pygame.draw.ellipse(shadow, (0, 0, 0, 85), (10, 5, 44, 8))
        sc.blit(shadow, (sx-32, sy+25))

        if phase >= 2:
            aura_r = 40 + int(12 * math.sin(e.anim * 2))
            aura_col = FIRE_RED if phase == 2 else (255, 50, 50)
            aura_s = pygame.Surface((aura_r*2+10, aura_r*2+10), pygame.SRCALPHA)
            for r in range(aura_r, 0, -3):
                a = clamp(45 * (1 - r / aura_r))
                pygame.draw.circle(aura_s, (*aura_col, a), (aura_r+5, aura_r+5), r)
            sc.blit(aura_s, (sx-aura_r-5, sy-aura_r-5+bob))

        body_col = DEMON_RED if not flash else WHITE
        dk_hi = (min(255, body_col[0]+40), min(255, body_col[1]+20), min(255, body_col[2]+10))
        dk_sh = (max(0, body_col[0]-40), max(0, body_col[1]-15), max(0, body_col[2]-10))
        dk_spec = (min(255, dk_hi[0]+20), min(255, dk_hi[1]+15), min(255, dk_hi[2]+10))

        wing_phase = math.sin(e.anim * 3) * 0.5
        lw = int(30 * (0.6 + 0.4 * math.cos(wing_phase)))
        wing_col = (max(0, body_col[0]-50), 0, 0)
        wing_hi = (min(255, wing_col[0]+40), 10, 5)
        wing_sh = (max(0, wing_col[0]-20), 0, 0)
        for side in [-1, 1]:
            wx = sx + side * 10
            wl = side * lw
            pygame.draw.polygon(sc, wing_sh,
                [(wx, sy-14+bob), (wx+wl, sy-34+bob), (wx+wl-side*10, sy+6+bob)])
            pygame.draw.polygon(sc, wing_col,
                [(wx, sy-15+bob), (wx+wl, sy-35+bob), (wx+wl-side*10, sy+5+bob)])
            membrane = (max(0, wing_col[0]-15), 0, 0)
            pygame.draw.polygon(sc, membrane,
                [(wx, sy-15+bob), (wx+wl*7//10, sy-28+bob), (wx+wl*5//10, sy+2+bob)])
            for i2 in range(3):
                seg = lw * (i2+1) // 4
                pygame.draw.line(sc, wing_hi, (wx, sy-15+bob), (wx+side*seg, sy-35+bob+i2*8), 1)

        leg_col = (max(0, body_col[0]-40), 0, 0)
        leg_hi = (max(0, body_col[0]-20), 12, 5)
        leg_off = int(4 * math.sin(e.walk_cycle * 0.6))
        for lx, lo in [(-8, leg_off), (1, -leg_off)]:
            pygame.draw.rect(sc, (max(0, leg_col[0]-12), 0, 0), (sx+lx+lo+1, sy+13+bob, 7, 16))
            pygame.draw.rect(sc, leg_col, (sx+lx+lo, sy+12+bob, 7, 16))
            pygame.draw.line(sc, leg_hi, (sx+lx+lo, sy+12+bob), (sx+lx+lo, sy+27+bob), 1)
        boot_col = (50, 10, 10)
        boot_hi = (70, 25, 20)
        for bx, bo in [(-9, leg_off), (0, -leg_off)]:
            pygame.draw.rect(sc, (35, 5, 5), (sx+bx+bo+1, sy+27+bob, 9, 5))
            pygame.draw.rect(sc, boot_col, (sx+bx+bo, sy+26+bob, 9, 5))
            pygame.draw.rect(sc, boot_hi, (sx+bx+bo, sy+26+bob, 9, 1))

        pygame.draw.rect(sc, dk_sh, (sx-17, sy-11+bob, 36, 28))
        pygame.draw.rect(sc, body_col, (sx-18, sy-12+bob, 36, 28))
        pygame.draw.rect(sc, dk_hi, (sx-18, sy-12+bob, 36, 3))
        pygame.draw.rect(sc, dk_hi, (sx-18, sy-12+bob, 3, 26))
        pygame.draw.rect(sc, dk_spec, (sx-15, sy-9+bob, 14, 8))
        for ay in range(-10, 14, 5):
            plate = (min(255, body_col[0]+30), min(255, body_col[1]+10), min(255, body_col[2]+10))
            plate_hi = (min(255, plate[0]+15), min(255, plate[1]+8), min(255, plate[2]+5))
            pygame.draw.line(sc, plate, (sx-16, sy+ay+bob), (sx+16, sy+ay+bob), 1)
            pygame.draw.line(sc, plate_hi, (sx-16, sy+ay-1+bob), (sx+8, sy+ay-1+bob), 1)
        rune_glow = clamp(180 + 75 * math.sin(e.anim * 2))
        rune_s = pygame.Surface((18, 18), pygame.SRCALPHA)
        for r in range(8, 0, -1):
            ra = clamp(90 * (1 - r / 8))
            pygame.draw.circle(rune_s, (rune_glow, rune_glow//4, 0, ra), (9, 9), r)
        sc.blit(rune_s, (sx-9, sy-11+bob))
        pygame.draw.circle(sc, (rune_glow, rune_glow//4, 0), (sx, sy-2+bob), 5)
        pygame.draw.circle(sc, (255, rune_glow//3, 0), (sx, sy-2+bob), 3)
        pygame.draw.circle(sc, (255, 255, rune_glow//3), (sx-1, sy-3+bob), 1)

        arm_off = int(5 * math.sin(e.walk_cycle + 1))
        for ax, aw, ao in [(-24, 8, arm_off), (16, 8, -arm_off)]:
            pygame.draw.rect(sc, dk_sh, (sx+ax+1, sy-7+bob+ao, aw, 16))
            pygame.draw.rect(sc, body_col, (sx+ax, sy-8+bob+ao, aw, 16))
            pygame.draw.rect(sc, dk_hi, (sx+ax, sy-8+bob+ao, aw, 2))
            pygame.draw.rect(sc, dk_hi, (sx+ax, sy-8+bob+ao, 2, 14))

        sword_x = sx + 22 * fx
        sw_bob = bob - arm_off if fx > 0 else bob + arm_off
        pygame.draw.line(sc, (70, 18, 18), (sword_x+1, sy+9+sw_bob), (sword_x+8*fx+1, sy-27+sw_bob), 5)
        pygame.draw.line(sc, (100, 30, 30), (sword_x, sy+8+sw_bob), (sword_x+8*fx, sy-28+sw_bob), 4)
        pygame.draw.line(sc, (200, 60, 30), (sword_x, sy+8+sw_bob), (sword_x+8*fx, sy-28+sw_bob), 2)
        pygame.draw.line(sc, (240, 100, 50), (sword_x-1, sy+7+sw_bob), (sword_x+8*fx-1, sy-28+sw_bob), 1)
        fire_tip = clamp(200 + 55 * math.sin(e.anim * 5))
        tip_x = sword_x + 8 * fx
        tip_y = sy - 30 + sw_bob
        tip_s = pygame.Surface((18, 18), pygame.SRCALPHA)
        for r in range(8, 0, -1):
            ta = clamp(80 * (1 - r / 8))
            pygame.draw.circle(tip_s, (fire_tip, fire_tip//3, 0, ta), (9, 9), r)
        sc.blit(tip_s, (tip_x-9, tip_y-9))
        pygame.draw.circle(sc, (fire_tip, fire_tip//3, 0), (tip_x, tip_y), 5)
        pygame.draw.circle(sc, (255, fire_tip//2, 0), (tip_x, tip_y), 3)
        pygame.draw.circle(sc, (255, 255, fire_tip//2), (tip_x-1, tip_y-1), 1)

        head_y = sy - 22 + bob
        pygame.draw.circle(sc, dk_sh, (sx+1, head_y+1), 12)
        pygame.draw.circle(sc, body_col, (sx, head_y), 12)
        pygame.draw.circle(sc, dk_hi, (sx-3, head_y-4), 8)
        pygame.draw.circle(sc, dk_spec, (sx-3, head_y-5), 4)
        horn_col = (255, 100, 30) if phase < 3 else (255, 50, 50)
        horn_hi = (min(255, horn_col[0]+30), min(255, horn_col[1]+30), min(255, horn_col[2]+20))
        horn_sh = (max(0, horn_col[0]-40), max(0, horn_col[1]-25), max(0, horn_col[2]-15))
        for side in [-1, 1]:
            hx = sx + side * 10
            pygame.draw.polygon(sc, horn_sh, [(hx, head_y-5), (hx+side*6+1, head_y-27), (hx-side*4, head_y-7)])
            pygame.draw.polygon(sc, horn_col, [(hx, head_y-6), (hx+side*6, head_y-28), (hx-side*4, head_y-8)])
            pygame.draw.polygon(sc, horn_hi, [(hx-side*1, head_y-7), (hx+side*5, head_y-26), (hx-side*3, head_y-8)])
        if phase >= 2:
            pygame.draw.polygon(sc, horn_sh, [(sx-3, head_y-9), (sx+1, head_y-31), (sx+5, head_y-9)])
            pygame.draw.polygon(sc, horn_col, [(sx-4, head_y-10), (sx, head_y-32), (sx+4, head_y-10)])
            pygame.draw.polygon(sc, horn_hi, [(sx-2, head_y-11), (sx-1, head_y-30), (sx+2, head_y-11)])

        eg = clamp(220 + 35 * math.sin(e.anim * 4))
        for ey_x in [-5+fx, 5+fx]:
            pygame.draw.circle(sc, (max(0, eg-40), 0, 0), (sx+ey_x+1, head_y-1), 6)
            pygame.draw.circle(sc, (eg, 0, 0), (sx+ey_x, head_y-2), 5)
            pygame.draw.circle(sc, (255, eg//3, 0), (sx+ey_x, head_y-2), 3)
            pygame.draw.circle(sc, (255, 255, eg//3), (sx+ey_x-1, head_y-3), 1)
        mouth = int(3 + 3 * abs(math.sin(e.anim * 2.5)))
        pygame.draw.ellipse(sc, (40, 0, 0), (sx-5+fx, head_y+3, 10, mouth+1))
        pygame.draw.ellipse(sc, (60, 0, 0), (sx-5+fx, head_y+4, 10, mouth))
        pygame.draw.ellipse(sc, (100, 15, 0), (sx-3+fx, head_y+5, 6, max(1, mouth-2)))
        for tx2 in range(-4, 5, 2):
            pygame.draw.line(sc, (220, 220, 230), (sx+tx2+fx, head_y+4), (sx+tx2+fx, head_y+5), 1)
            pygame.draw.line(sc, (220, 220, 230), (sx+tx2+fx, head_y+4+mouth-1), (sx+tx2+fx, head_y+3+mouth), 1)

        if e.hp < e.max_hp:
            bw = 70
            bx2 = sx - bw // 2
            by2 = sy - 48
            pygame.draw.rect(sc, (20, 5, 5), (bx2-1, by2-1, bw+2, 10), border_radius=3)
            pygame.draw.rect(sc, DEMON_DARK, (bx2, by2, bw, 8), border_radius=3)
            fill = max(0, int(bw * e.hp / e.max_hp))
            bar_col = FIRE_RED if e.hp > e.max_hp*0.5 else ORANGE if e.hp > e.max_hp*0.2 else RED
            for px in range(fill):
                frac = px / bw
                r2 = min(255, bar_col[0] + int(40 * frac))
                g2 = min(255, bar_col[1] + int(20 * frac))
                b2 = min(255, bar_col[2] + int(15 * frac))
                pygame.draw.line(sc, (r2, g2, b2), (bx2+px, by2), (bx2+px, by2+7))
            pygame.draw.rect(sc, FIRE_ORANGE, (bx2, by2, bw, 8), 1, border_radius=3)
            pygame.draw.line(sc, (min(255, bar_col[0]+50), min(255, bar_col[1]+30), min(255, bar_col[2]+20)),
                             (bx2+1, by2+1), (bx2+fill-1, by2+1), 1)
            name = self.font_tiny.render(f"DEMON KING - Phase {phase}", True, FIRE_RED)
            sc.blit(name, (bx2, by2-14))

    def draw_merchant(self, sx, sy, entity):
        e = entity
        bob = int(2 * math.sin(e.anim * 1.2))
        sc = self.screen
        shadow_s = pygame.Surface((28, 10), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow_s, (0, 0, 0, 40), (2, 2, 24, 6))
        pygame.draw.ellipse(shadow_s, (0, 0, 0, 65), (5, 3, 18, 4))
        sc.blit(shadow_s, (sx-14, sy+19))
        robe = (80, 60, 40)
        robe_hi = (105, 82, 55)
        robe_sh = (58, 42, 28)
        pygame.draw.polygon(sc, robe_sh,
            [(sx-9, sy-1+bob), (sx+11, sy-1+bob), (sx+15, sy+19+bob), (sx-13, sy+19+bob)])
        pygame.draw.polygon(sc, robe,
            [(sx-10, sy-2+bob), (sx+10, sy-2+bob), (sx+14, sy+18+bob), (sx-14, sy+18+bob)])
        pygame.draw.polygon(sc, robe_hi,
            [(sx-6, sy+bob), (sx+2, sy+bob), (sx+5, sy+12+bob), (sx-4, sy+12+bob)])
        inner = (100, 80, 50)
        inner_hi = (120, 100, 65)
        pygame.draw.polygon(sc, inner,
            [(sx-5, sy+bob), (sx+5, sy+bob), (sx+8, sy+18+bob), (sx-8, sy+18+bob)])
        pygame.draw.polygon(sc, inner_hi,
            [(sx-3, sy+1+bob), (sx+2, sy+1+bob), (sx+4, sy+12+bob), (sx-3, sy+12+bob)])
        trim = (min(255, robe[0]+40), min(255, robe[1]+30), min(255, robe[2]+20))
        pygame.draw.line(sc, trim, (sx-14, sy+18+bob), (sx+14, sy+18+bob), 1)
        head_y = sy - 10 + bob
        skin = SKIN
        skin_hi = (min(255, skin[0]+25), min(255, skin[1]+20), min(255, skin[2]+15))
        skin_sh = (max(0, skin[0]-25), max(0, skin[1]-20), max(0, skin[2]-15))
        pygame.draw.circle(sc, skin_sh, (sx+1, head_y+1), 8)
        pygame.draw.circle(sc, skin, (sx, head_y), 8)
        pygame.draw.circle(sc, skin_hi, (sx-2, head_y-3), 5)
        pygame.draw.circle(sc, (min(255, skin_hi[0]+10), min(255, skin_hi[1]+8), min(255, skin_hi[2]+5)),
                           (sx-2, head_y-4), 2)
        hat = BROWN
        hat_hi = (min(255, hat[0]+25), min(255, hat[1]+18), min(255, hat[2]+12))
        hat_sh = (max(0, hat[0]-20), max(0, hat[1]-15), max(0, hat[2]-10))
        pygame.draw.polygon(sc, hat_sh, [(sx-9, head_y+3), (sx+11, head_y+3), (sx+1, head_y-13)])
        pygame.draw.polygon(sc, hat, [(sx-10, head_y+2), (sx+10, head_y+2), (sx, head_y-14)])
        pygame.draw.polygon(sc, hat_hi, [(sx-5, head_y+1), (sx+3, head_y+1), (sx-1, head_y-10)])
        for ey_x in [-3, 3]:
            pygame.draw.circle(sc, (230, 230, 240), (sx+ey_x, head_y-1), 2)
            pygame.draw.circle(sc, (200, 200, 210), (sx+ey_x+1, head_y), 2)
            pygame.draw.circle(sc, BLACK, (sx+ey_x, head_y-1), 1)
            pygame.draw.circle(sc, (255, 255, 255), (sx+ey_x-1, head_y-2), 1)
        pygame.draw.arc(self.screen, DARK_SKIN, pygame.Rect(sx - 3, head_y + 2, 6, 4), PI, TAU, 1)
        coin_bob = int(3 * math.sin(e.anim * 3))
        pygame.draw.circle(self.screen, GOLD, (sx, sy - 22 + coin_bob), 6)
        pygame.draw.circle(self.screen, YELLOW, (sx, sy - 22 + coin_bob), 4)
        prompt_glow = clamp(150 + 105 * abs(math.sin(e.anim * 2)))
        txt = self.font_tiny.render("SHOP", True, (prompt_glow, prompt_glow, min(255, prompt_glow + 20)))
        self.screen.blit(txt, (sx - txt.get_width() // 2, sy - 35 + bob))

    def draw_princess_character(self, sx, sy, entity):
        e = entity
        bob = int(3 * math.sin(e.anim * 1.5))

        # Glow aura
        glow_r = 28 + int(5 * math.sin(e.anim * 2))
        glow_s = pygame.Surface((glow_r * 2 + 10, glow_r * 2 + 10), pygame.SRCALPHA)
        for r in range(glow_r, 0, -2):
            a = clamp(30 * (1 - r / glow_r))
            pygame.draw.circle(glow_s, (255, 200, 255, a), (glow_r + 5, glow_r + 5), r)
        self.screen.blit(glow_s, (sx - glow_r - 5, sy - glow_r - 5 + bob))

        # Shadow
        shadow = pygame.Surface((30, 10), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 40), (0, 0, 30, 10))
        self.screen.blit(shadow, (sx - 15, sy + 18))

        # Dress
        pygame.draw.polygon(self.screen, PINK,
                            [(sx - 8, sy + bob), (sx + 8, sy + bob),
                             (sx + 16, sy + 20 + bob), (sx - 16, sy + 20 + bob)])
        pygame.draw.polygon(self.screen, LIGHT_PINK,
                            [(sx - 4, sy + bob), (sx + 4, sy + bob),
                             (sx + 8, sy + 20 + bob), (sx - 8, sy + 20 + bob)])
        # Dress bottom trim
        for dx2 in range(-14, 15, 4):
            pygame.draw.circle(self.screen, (255, 150, 180), (sx + dx2, sy + 19 + bob), 2)

        # Arms
        pygame.draw.rect(self.screen, SKIN, (sx - 10, sy - 2 + bob, 3, 8))
        pygame.draw.rect(self.screen, SKIN, (sx + 7, sy - 2 + bob, 3, 8))

        # Head
        head_y = sy - 12 + bob
        pygame.draw.circle(self.screen, SKIN, (sx, head_y), 9)

        # Hair (blonde, long)
        pygame.draw.arc(self.screen, HAIR_BLONDE, pygame.Rect(sx - 10, head_y - 11, 20, 16), 0, PI, 4)
        pygame.draw.rect(self.screen, HAIR_BLONDE, (sx - 10, head_y - 3, 3, 16))
        pygame.draw.rect(self.screen, HAIR_BLONDE, (sx + 7, head_y - 3, 3, 16))
        # Hair back
        pygame.draw.polygon(self.screen, (210, 180, 60),
                            [(sx - 8, head_y), (sx + 8, head_y), (sx + 6, head_y + 18), (sx - 6, head_y + 18)])

        # Crown
        pygame.draw.rect(self.screen, GOLD, (sx - 7, head_y - 9, 14, 5))
        for cx2 in [-5, 0, 5]:
            pygame.draw.polygon(self.screen, GOLD,
                                [(sx + cx2 - 2, head_y - 9), (sx + cx2, head_y - 14), (sx + cx2 + 2, head_y - 9)])
        for cx2 in [-4, 1, 6]:
            gem_col = random.choice([RED, BLUE, GREEN]) if random.random() < 0.01 else RED
            pygame.draw.circle(self.screen, gem_col, (sx + cx2, head_y - 7), 1)

        # Face
        if not e.blinking:
            pygame.draw.circle(self.screen, WHITE, (sx - 3, head_y - 1), 3)
            pygame.draw.circle(self.screen, WHITE, (sx + 3, head_y - 1), 3)
            pygame.draw.circle(self.screen, (80, 140, 200), (sx - 3, head_y - 1), 2)
            pygame.draw.circle(self.screen, (80, 140, 200), (sx + 3, head_y - 1), 2)
            pygame.draw.circle(self.screen, BLACK, (sx - 3, head_y - 1), 1)
            pygame.draw.circle(self.screen, BLACK, (sx + 3, head_y - 1), 1)
            # Eyelashes
            pygame.draw.line(self.screen, BLACK, (sx - 5, head_y - 3), (sx - 3, head_y - 3), 1)
            pygame.draw.line(self.screen, BLACK, (sx + 3, head_y - 3), (sx + 5, head_y - 3), 1)
            # Shine
            pygame.draw.circle(self.screen, WHITE, (sx - 2, head_y - 2), 1)
            pygame.draw.circle(self.screen, WHITE, (sx + 4, head_y - 2), 1)
        else:
            pygame.draw.arc(self.screen, DARK_SKIN, pygame.Rect(sx - 5, head_y - 3, 5, 4), PI, TAU, 1)
            pygame.draw.arc(self.screen, DARK_SKIN, pygame.Rect(sx + 1, head_y - 3, 5, 4), PI, TAU, 1)

        # Smile
        pygame.draw.arc(self.screen, (220, 120, 140), pygame.Rect(sx - 3, head_y + 1, 6, 5), PI, TAU, 1)
        # Blush
        pygame.draw.circle(self.screen, (255, 180, 170), (sx - 6, head_y + 2), 2)
        pygame.draw.circle(self.screen, (255, 180, 170), (sx + 6, head_y + 2), 2)

    # ========== TILE RENDERING ==========

    def draw_tile(self, gx, gy, rx, ry, tile_type):
        t = self.water_anim
        floor_palettes = [
            [(50, 44, 62), (56, 50, 68), (42, 38, 54)],
            [(46, 52, 60), (52, 58, 66), (40, 44, 52)],
            [(58, 40, 48), (64, 46, 54), (50, 34, 40)],
        ]
        wall_palettes = [
            [(74, 68, 86), (80, 74, 92), (62, 56, 72)],
            [(70, 74, 86), (76, 80, 92), (58, 62, 72)],
            [(86, 64, 72), (92, 70, 78), (72, 54, 60)],
        ]
        fi = min(self.floor - 1, 2)
        checker = (gx + gy) % 2
        noise = ((gx * 7 + gy * 13) % 5) - 2
        sc = self.screen

        if tile_type == FLOOR_NORMAL:
            c = floor_palettes[fi][checker]
            c = (clamp(c[0] + noise), clamp(c[1] + noise), clamp(c[2] + noise))
            pygame.draw.rect(sc, c, (rx, ry, TILE, TILE))
            hi = (min(255, c[0] + 16), min(255, c[1] + 16), min(255, c[2] + 20))
            sh = (max(0, c[0] - 14), max(0, c[1] - 14), max(0, c[2] - 12))
            pygame.draw.line(sc, hi, (rx, ry), (rx + TILE - 1, ry))
            pygame.draw.line(sc, hi, (rx, ry + 1), (rx, ry + TILE - 2))
            pygame.draw.line(sc, sh, (rx + 1, ry + TILE - 1), (rx + TILE - 1, ry + TILE - 1))
            pygame.draw.line(sc, sh, (rx + TILE - 1, ry + 1), (rx + TILE - 1, ry + TILE - 2))
            if (gx * 3 + gy * 7) % 11 < 2:
                pygame.draw.rect(sc, (max(0, c[0] - 6), max(0, c[1] - 6), max(0, c[2] - 4)),
                                 (rx + 4 + noise, ry + 6, 3, 2))
        elif tile_type == FLOOR_CRACKED:
            c = floor_palettes[fi][checker]
            pygame.draw.rect(sc, c, (rx, ry, TILE, TILE))
            hi = (min(255, c[0] + 14), min(255, c[1] + 14), min(255, c[2] + 18))
            sh = (max(0, c[0] - 12), max(0, c[1] - 12), max(0, c[2] - 10))
            pygame.draw.line(sc, hi, (rx, ry), (rx + TILE - 1, ry))
            pygame.draw.line(sc, sh, (rx + 1, ry + TILE - 1), (rx + TILE - 1, ry + TILE - 1))
            crack_d = (max(0, c[0] - 22), max(0, c[1] - 22), max(0, c[2] - 18))
            crack_l = (max(0, c[0] - 8), max(0, c[1] - 8), max(0, c[2] - 6))
            pygame.draw.line(sc, crack_d, (rx + 3, ry + 4), (rx + 10, ry + 8), 1)
            pygame.draw.line(sc, crack_l, (rx + 4, ry + 4), (rx + 11, ry + 8), 1)
            pygame.draw.line(sc, crack_d, (rx + 10, ry + 8), (rx + 14, ry + 16), 1)
            pygame.draw.line(sc, crack_d, (rx + 8, ry + 10), (rx + 16, ry + 6), 1)
        elif tile_type == FLOOR_MOSSY:
            c = floor_palettes[fi][checker]
            pygame.draw.rect(sc, c, (rx, ry, TILE, TILE))
            hi = (min(255, c[0] + 14), min(255, c[1] + 14), min(255, c[2] + 18))
            pygame.draw.line(sc, hi, (rx, ry), (rx + TILE - 1, ry))
            for mx2 in range(0, TILE, 4):
                for my2 in range(0, TILE, 4):
                    h = (mx2 + my2 + gx * 7 + gy * 13) % 9
                    if h < 3:
                        moss_b = clamp(70 + h * 15)
                        pygame.draw.circle(sc, (max(0, c[0] - 12), moss_b, max(0, c[2] - 12)),
                                           (rx + mx2 + 1, ry + my2 + 1), 1)
        elif tile_type == FLOOR_BLOODY:
            c = floor_palettes[fi][checker]
            pygame.draw.rect(sc, c, (rx, ry, TILE, TILE))
            blood_d = (min(255, c[0] + 30), max(0, c[1] - 15), max(0, c[2] - 15))
            blood_l = (min(255, c[0] + 55), max(0, c[1] - 5), max(0, c[2] - 5))
            pygame.draw.ellipse(sc, blood_d, (rx + 2, ry + 4, 14, 10))
            pygame.draw.ellipse(sc, blood_l, (rx + 5, ry + 6, 8, 5))
            pygame.draw.ellipse(sc, (min(255, blood_l[0] + 20), blood_l[1], blood_l[2]),
                                (rx + 6, ry + 7, 4, 3))
        elif tile_type == FLOOR_WATER:
            ws = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
            for wy2 in range(0, TILE, 2):
                wave1 = math.sin(t * 3 + gx * 0.8 + gy * 0.6 + wy2 * 0.25)
                wave2 = math.sin(t * 2.2 + gx * 1.1 + wy2 * 0.4)
                ripple = int(15 * wave1 + 8 * wave2)
                depth_frac = wy2 / TILE
                dr = clamp(22 + ripple - int(8 * depth_frac))
                dg = clamp(42 + ripple + 10 - int(5 * depth_frac))
                db = clamp(82 + ripple + 15 + int(8 * depth_frac))
                wx_off = int(2 * math.sin(t * 2.5 + wy2 * 0.3 + gx))
                pygame.draw.line(ws, (dr, dg, db), (max(0, wx_off), wy2), (TILE + wx_off, wy2), 2)
            sc.blit(ws, (rx, ry))
            caustic_x = int(5 + 7 * math.sin(t * 2.2 + gx))
            caustic_y = int(4 + 5 * math.cos(t * 2.8 + gy))
            sc.set_at((rx + caustic_x, ry + caustic_y), (120, 140, 180))
            for ci in range(3):
                ca = t * 1.8 + ci * 2.1 + gx * 0.5 + gy * 0.3
                ccx = int(rx + 3 + (TILE-6) * ((math.sin(ca) + 1) * 0.5))
                ccy = int(ry + 3 + (TILE-6) * ((math.cos(ca * 0.7) + 1) * 0.5))
                pygame.draw.circle(sc, (90, 120, 170), (ccx, ccy), 2)
                pygame.draw.circle(sc, (110, 145, 200), (ccx, ccy), 1)
        elif tile_type == FLOOR_LAVA:
            ls = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
            for ly2 in range(0, TILE, 2):
                flow1 = math.sin(t * 2 + gx * 1.2 + gy * 0.9 + ly2 * 0.2)
                flow2 = math.sin(t * 3.5 + gx * 0.7 + ly2 * 0.35)
                flow3 = math.sin(t * 1.5 + gy * 1.3 + ly2 * 0.15)
                lr = clamp(170 + int(50 * flow1) + int(20 * flow3))
                lg = clamp(50 + int(30 * flow2) + int(15 * flow1))
                lb = clamp(5 + int(8 * flow3))
                lx_off = int(1.5 * math.sin(t * 2.8 + ly2 * 0.25 + gx))
                pygame.draw.line(ls, (lr, lg, lb), (max(0, lx_off), ly2), (TILE + lx_off, ly2), 2)
            sc.blit(ls, (rx, ry))
            for bi in range(2):
                bphase = t * (3 + bi) + gx * 2.5 + gy * 1.8 + bi * 4.2
                bfrac = (math.sin(bphase) + 1) * 0.5
                bx = int(rx + 3 + (TILE-6) * bfrac)
                by = int(ry + 3 + (TILE-6) * ((math.cos(bphase * 0.7) + 1) * 0.5))
                bsz = 2 + int(2 * abs(math.sin(bphase * 1.5)))
                pygame.draw.circle(sc, (255, 130, 25), (bx, by), bsz)
                pygame.draw.circle(sc, (255, 200, 60), (bx, by), max(1, bsz - 1))
                pygame.draw.circle(sc, (255, 255, 150), (bx, by), 1)
            glow_a = clamp(35 + 20 * math.sin(t * 2 + gx + gy))
            gs = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
            pygame.draw.rect(gs, (255, 100, 0, glow_a), (0, 0, TILE, TILE))
            sc.blit(gs, (rx, ry))
        elif tile_type == WALL:
            c = wall_palettes[fi][checker]
            top_h = 5
            top_c = (min(255, c[0] + 28), min(255, c[1] + 25), min(255, c[2] + 30))
            mid_c = (min(255, c[0] + 10), min(255, c[1] + 8), min(255, c[2] + 12))
            pygame.draw.rect(sc, c, (rx, ry + top_h, TILE, TILE - top_h))
            pygame.draw.rect(sc, top_c, (rx, ry, TILE, top_h))
            pygame.draw.line(sc, mid_c, (rx, ry + top_h), (rx + TILE - 1, ry + top_h))
            front = (max(0, c[0] - 8), max(0, c[1] - 8), max(0, c[2] - 6))
            pygame.draw.line(sc, front, (rx, ry + TILE - 1), (rx + TILE - 1, ry + TILE - 1))
            mortar = (max(0, c[0] - 12), max(0, c[1] - 14), max(0, c[2] - 10))
            brick_hi = (min(255, c[0] + 6), min(255, c[1] + 4), min(255, c[2] + 8))
            pygame.draw.line(sc, mortar, (rx, ry + top_h + (TILE - top_h) // 2),
                             (rx + TILE, ry + top_h + (TILE - top_h) // 2), 1)
            offset = TILE // 2 if gy % 2 == 0 else 0
            pygame.draw.line(sc, mortar, (rx + offset, ry + top_h),
                             (rx + offset, ry + top_h + (TILE - top_h) // 2), 1)
            pygame.draw.line(sc, mortar, (rx + (TILE - offset) % TILE, ry + top_h + (TILE - top_h) // 2),
                             (rx + (TILE - offset) % TILE, ry + TILE), 1)
            pygame.draw.line(sc, brick_hi, (rx + 2, ry + top_h + 2),
                             (rx + (offset if offset else TILE) - 2, ry + top_h + 2), 1)
        elif tile_type == WALL_TORCH:
            c = wall_palettes[fi][checker]
            top_c = (min(255, c[0] + 25), min(255, c[1] + 22), min(255, c[2] + 28))
            pygame.draw.rect(sc, c, (rx, ry + 5, TILE, TILE - 5))
            pygame.draw.rect(sc, top_c, (rx, ry, TILE, 5))
            pygame.draw.rect(sc, (90, 78, 65), (rx + TILE // 2 - 2, ry + 5, 4, 10))
            pygame.draw.rect(sc, (110, 90, 70), (rx + TILE // 2 - 2, ry + 5, 4, 2))
            pygame.draw.rect(sc, BROWN, (rx + TILE // 2 - 1, ry + 2, 2, 4))
            flame_h = 5 + int(3 * math.sin(t * 8 + gx * 3 + gy * 5))
            fy = ry - flame_h
            pygame.draw.ellipse(sc, (200, 80, 10), (rx + TILE // 2 - 4, fy - 1, 8, flame_h + 5))
            pygame.draw.ellipse(sc, (255, clamp(180 + 40 * math.sin(t * 6)), 30),
                                (rx + TILE // 2 - 3, fy, 6, flame_h + 3))
            pygame.draw.ellipse(sc, (255, 230, clamp(120 + 60 * math.sin(t * 10))),
                                (rx + TILE // 2 - 1, fy + 2, 3, flame_h - 1))
            gs = pygame.Surface((TILE + 8, TILE + 8), pygame.SRCALPHA)
            gl = clamp(35 + 15 * math.sin(t * 6))
            pygame.draw.circle(gs, (255, 180, 60, gl), (TILE // 2 + 4, TILE // 2 + 4), TILE // 2 + 2)
            sc.blit(gs, (rx - 4, ry - 4))
        elif tile_type == WALL_CHAIN:
            c = wall_palettes[fi][checker]
            top_c = (min(255, c[0] + 22), min(255, c[1] + 20), min(255, c[2] + 26))
            pygame.draw.rect(sc, c, (rx, ry + 5, TILE, TILE - 5))
            pygame.draw.rect(sc, top_c, (rx, ry, TILE, 5))
            sway = int(2 * math.sin(t * 1.5 + gx))
            for cy2 in range(2, TILE, 4):
                ch_hi = (130, 130, 145)
                ch_sh = (70, 70, 80)
                cx2 = rx + TILE // 2 + sway
                pygame.draw.circle(sc, ch_sh, (cx2 + 1, ry + cy2 + 1), 2, 1)
                pygame.draw.circle(sc, ch_hi, (cx2, ry + cy2), 2, 1)
        elif tile_type == WALL_SKULL:
            c = wall_palettes[fi][checker]
            top_c = (min(255, c[0] + 22), min(255, c[1] + 20), min(255, c[2] + 26))
            pygame.draw.rect(sc, c, (rx, ry + 5, TILE, TILE - 5))
            pygame.draw.rect(sc, top_c, (rx, ry, TILE, 5))
            skx, sky = rx + TILE // 2, ry + TILE // 2 + 1
            pygame.draw.circle(sc, (max(0, BONE[0] - 25), max(0, BONE[1] - 25), max(0, BONE[2] - 25)),
                               (skx + 1, sky - 1), 6)
            pygame.draw.circle(sc, BONE, (skx, sky - 2), 5)
            pygame.draw.circle(sc, (min(255, BONE[0] + 15), min(255, BONE[1] + 10), BONE[2]),
                               (skx - 1, sky - 4), 2)
            pygame.draw.rect(sc, BONE, (skx - 3, sky + 2, 6, 4))
            pygame.draw.circle(sc, (20, 5, 5), (skx - 2, sky - 2), 2)
            pygame.draw.circle(sc, (20, 5, 5), (skx + 2, sky - 2), 2)
            pygame.draw.circle(sc, (60, 10, 10), (skx - 2, sky - 2), 1)
            pygame.draw.line(sc, (20, 5, 5), (skx - 2, sky + 4), (skx + 2, sky + 4), 1)
        elif tile_type == WALL_BANNER:
            c = wall_palettes[fi][checker]
            top_c = (min(255, c[0] + 22), min(255, c[1] + 20), min(255, c[2] + 26))
            pygame.draw.rect(sc, c, (rx, ry + 5, TILE, TILE - 5))
            pygame.draw.rect(sc, top_c, (rx, ry, TILE, 5))
            banner_col = DARK_RED if self.floor == 1 else DARK_PURPLE if self.floor == 2 else DARK_BLUE
            banner_hi = (min(255, banner_col[0] + 30), min(255, banner_col[1] + 20), min(255, banner_col[2] + 25))
            rod = (min(255, BROWN[0] + 20), min(255, BROWN[1] + 15), min(255, BROWN[2] + 10))
            pygame.draw.line(sc, rod, (rx + 3, ry + 3), (rx + TILE - 3, ry + 3), 2)
            pygame.draw.circle(sc, GOLD, (rx + 3, ry + 3), 2)
            pygame.draw.circle(sc, GOLD, (rx + TILE - 3, ry + 3), 2)
            pts = [(rx + 4, ry + 4), (rx + TILE - 4, ry + 4),
                   (rx + TILE - 4, ry + TILE - 4), (rx + TILE // 2, ry + TILE - 8), (rx + 4, ry + TILE - 4)]
            pygame.draw.polygon(sc, banner_col, pts)
            pygame.draw.polygon(sc, banner_hi,
                                [(rx + 5, ry + 5), (rx + TILE // 2, ry + 5),
                                 (rx + TILE // 2, ry + TILE - 6), (rx + 5, ry + TILE - 5)])
            pygame.draw.circle(sc, GOLD, (rx + TILE // 2, ry + TILE // 2), 2)
            pygame.draw.circle(sc, YELLOW, (rx + TILE // 2, ry + TILE // 2), 1)
        elif tile_type == FLOOR_ICE:
            is2 = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
            for iy2 in range(0, TILE, 2):
                sh = math.sin(t * 2 + gx * 1.2 + gy * 0.8 + iy2 * 0.15)
                sh2 = math.sin(t * 1.5 + gx * 0.7 + iy2 * 0.3)
                shimmer = int(15 * sh + 8 * sh2)
                depth_f = iy2 / TILE
                ir = clamp(150 + shimmer + int(10 * depth_f))
                ig = clamp(195 + shimmer + int(8 * depth_f))
                ib = clamp(235 + shimmer // 2 + int(5 * depth_f))
                pygame.draw.line(is2, (ir, ig, ib), (0, iy2), (TILE, iy2), 2)
            sc.blit(is2, (rx, ry))
            if (gx + gy) % 3 == 0:
                cr = (120, 165, 215)
                pygame.draw.line(sc, cr, (rx+2, ry+3), (rx+10, ry+12), 1)
                pygame.draw.line(sc, cr, (rx+10, ry+12), (rx+18, ry+8), 1)
            for ri in range(2):
                ra = t * (1.5 + ri * 0.7) + gx * (0.8 + ri * 0.3) + gy * (0.5 + ri * 0.2)
                rsx = int(rx + 3 + (TILE-6) * ((math.sin(ra) + 1) * 0.5))
                rsy = int(ry + 3 + (TILE-6) * ((math.cos(ra * 0.8) + 1) * 0.5))
                ref_s = pygame.Surface((6, 6), pygame.SRCALPHA)
                pygame.draw.circle(ref_s, (255, 255, 255, 100), (3, 3), 3)
                pygame.draw.circle(ref_s, (255, 255, 255, 180), (3, 3), 1)
                sc.blit(ref_s, (rsx - 3, rsy - 3))
        elif tile_type == FLOOR_POISON:
            p1 = math.sin(t * 2.5 + gx * 0.9 + gy * 1.1)
            base_g = clamp(75 + 35 * p1)
            c = (clamp(28 + 12 * math.sin(t * 1.5)), base_g, clamp(18 + 12 * math.cos(t * 2)))
            pygame.draw.rect(sc, c, (rx, ry, TILE, TILE))
            top_c = (min(255, c[0] + 12), min(255, c[1] + 18), min(255, c[2] + 8))
            pygame.draw.rect(sc, top_c, (rx, ry, TILE, 3))
            bot_c = (max(0, c[0] - 8), max(0, c[1] - 12), max(0, c[2] - 6))
            pygame.draw.rect(sc, bot_c, (rx, ry + TILE - 3, TILE, 3))
            bx = int(rx + 4 + 8 * math.sin(t * 3 + gx * 2))
            by = int(ry + 4 + 6 * math.cos(t * 2.5 + gy * 2))
            pygame.draw.circle(sc, (min(255, c[0] + 25), min(255, c[1] + 50), min(255, c[2] + 15)), (bx, by), 3)
            pygame.draw.circle(sc, POISON_GREEN, (bx, by), 1)
            gs = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
            pygame.draw.rect(gs, (80, 200, 40, clamp(18 + 10 * p1)), (0, 0, TILE, TILE))
            sc.blit(gs, (rx, ry))
        elif tile_type == WALL_CRYSTAL:
            c = wall_palettes[fi][checker]
            top_c = (min(255, c[0] + 22), min(255, c[1] + 20), min(255, c[2] + 26))
            pygame.draw.rect(sc, c, (rx, ry + 5, TILE, TILE - 5))
            pygame.draw.rect(sc, top_c, (rx, ry, TILE, 5))
            cg = clamp(150 + 80 * math.sin(t * 2.5 + gx * 2 + gy * 3))
            cr_sh = (max(0, cg // 3), max(0, cg - 30), 200)
            cr = (cg // 2, cg, 255)
            cr_hi = (min(255, cg), min(255, cg + 30), 255)
            pygame.draw.polygon(sc, cr_sh, [(rx + TILE // 2 - 4, ry + TILE - 1),
                                            (rx + TILE // 2, ry + 3), (rx + TILE // 2 + 4, ry + TILE - 1)])
            pygame.draw.polygon(sc, cr, [(rx + TILE // 2 - 3, ry + TILE - 2),
                                         (rx + TILE // 2, ry + 4), (rx + TILE // 2 + 3, ry + TILE - 2)])
            pygame.draw.polygon(sc, cr_hi, [(rx + TILE // 2 - 1, ry + TILE - 4),
                                            (rx + TILE // 2, ry + 6), (rx + TILE // 2 + 1, ry + TILE - 4)])
            gs = pygame.Surface((TILE + 6, TILE + 6), pygame.SRCALPHA)
            pygame.draw.circle(gs, (100, 160, 255, clamp(25 + 15 * math.sin(t * 3))),
                               (TILE // 2 + 3, TILE // 2 + 3), TILE // 2)
            sc.blit(gs, (rx - 3, ry - 3))
        elif tile_type == WALL_VINE:
            c = wall_palettes[fi][checker]
            top_c = (min(255, c[0] + 22), min(255, c[1] + 20), min(255, c[2] + 26))
            pygame.draw.rect(sc, c, (rx, ry + 5, TILE, TILE - 5))
            pygame.draw.rect(sc, top_c, (rx, ry, TILE, 5))
            vb = min(255, 100 + int(30 * math.sin(t * 1.2 + gy)))
            vine_d = (30, max(0, vb - 20), 22)
            vine_c = (40, vb, 30)
            vine_hi = (55, min(255, vb + 25), 42)
            vx = rx + TILE // 2 + int(3 * math.sin(t * 0.8 + gx))
            for vy in range(0, TILE, 3):
                vx_off = int(2 * math.sin(vy * 0.5 + t * 1.5))
                pygame.draw.circle(sc, vine_d, (vx + vx_off + 1, ry + vy + 1), 2)
                pygame.draw.circle(sc, vine_c, (vx + vx_off, ry + vy), 2)
                pygame.draw.circle(sc, vine_hi, (vx + vx_off - 1, ry + vy - 1), 1)
            if (gx + gy) % 4 == 0:
                ly = ry + TILE // 2
                pygame.draw.ellipse(sc, (25, 100, 15), (vx - 5, ly + 1, 10, 5))
                pygame.draw.ellipse(sc, (35, 135, 25), (vx - 4, ly, 8, 4))
                pygame.draw.ellipse(sc, (50, 160, 35), (vx - 2, ly + 1, 4, 2))

    def draw_decoration(self, deco, ox, oy):
        dx2, dy2 = deco.x - ox, deco.y - oy
        if dx2 < -30 or dx2 > SW + 30 or dy2 < -30 or dy2 > SH + 30:
            return
        ix, iy = int(dx2), int(dy2)

        if deco.kind == "bones":
            pygame.draw.line(self.screen, BONE, (ix - 5, iy - 2), (ix + 5, iy + 2), 2)
            pygame.draw.line(self.screen, BONE, (ix - 4, iy + 3), (ix + 4, iy - 3), 2)
            pygame.draw.circle(self.screen, BONE, (ix, iy), 3)
        elif deco.kind == "rubble":
            for j in range(3):
                rx2 = ix - 4 + j * 4
                ry2 = iy - 2 + (j * 3) % 5
                pygame.draw.rect(self.screen, (60 + j * 5, 55 + j * 3, 50 + j * 4), (rx2, ry2, 3 + j, 3))
        elif deco.kind == "cobweb":
            col = (100, 100, 110, 80)
            pygame.draw.line(self.screen, GRAY, (ix - 6, iy - 6), (ix + 6, iy + 6), 1)
            pygame.draw.line(self.screen, GRAY, (ix + 6, iy - 6), (ix - 6, iy + 6), 1)
            pygame.draw.line(self.screen, GRAY, (ix, iy - 7), (ix, iy + 7), 1)
            pygame.draw.circle(self.screen, GRAY, (ix, iy), 5, 1)
        elif deco.kind == "mushroom":
            stem_col = (180, 170, 150)
            cap_col = (clamp(100 + 40 * math.sin(deco.anim)), 60, clamp(120 + 30 * math.cos(deco.anim)))
            pygame.draw.rect(self.screen, stem_col, (ix - 1, iy, 2, 5))
            pygame.draw.ellipse(self.screen, cap_col, (ix - 4, iy - 4, 8, 6))
            pygame.draw.circle(self.screen, (min(255, cap_col[0] + 40), cap_col[1], min(255, cap_col[2] + 20)), (ix - 1, iy - 2), 1)
            pygame.draw.circle(self.screen, (min(255, cap_col[0] + 40), cap_col[1], min(255, cap_col[2] + 20)), (ix + 2, iy - 1), 1)
        elif deco.kind == "bloodpool":
            pygame.draw.ellipse(self.screen, BLOOD_RED, (ix - 6, iy - 3, 12, 6))
            pygame.draw.ellipse(self.screen, (120, 20, 20), (ix - 3, iy - 1, 6, 3))
        elif deco.kind == "barrel":
            pygame.draw.ellipse(self.screen, DARK_BROWN, (ix - 5, iy + 2, 10, 4))
            pygame.draw.rect(self.screen, BROWN, (ix - 5, iy - 5, 10, 10))
            pygame.draw.ellipse(self.screen, (min(255, BROWN[0] + 20), min(255, BROWN[1] + 15), min(255, BROWN[2] + 10)),
                                (ix - 5, iy - 7, 10, 4))
            pygame.draw.line(self.screen, (60, 60, 70), (ix - 5, iy - 2), (ix + 5, iy - 2), 1)
            pygame.draw.line(self.screen, (60, 60, 70), (ix - 5, iy + 2), (ix + 5, iy + 2), 1)
        elif deco.kind == "crate":
            pygame.draw.rect(self.screen, (100, 75, 45), (ix - 5, iy - 5, 10, 10))
            pygame.draw.rect(self.screen, (80, 60, 35), (ix - 5, iy - 5, 10, 10), 1)
            pygame.draw.line(self.screen, (80, 60, 35), (ix - 5, iy), (ix + 5, iy), 1)
            pygame.draw.line(self.screen, (80, 60, 35), (ix, iy - 5), (ix, iy + 5), 1)
        elif deco.kind == "crystal":
            glow = clamp(150 + 80 * math.sin(deco.anim * 2))
            cr_col = (glow // 2, glow, 255)
            pygame.draw.polygon(self.screen, cr_col, [(ix - 3, iy + 5), (ix, iy - 7), (ix + 3, iy + 5)])
            pygame.draw.polygon(self.screen, (min(255, glow), min(255, glow + 30), 255),
                                [(ix - 1, iy + 3), (ix, iy - 4), (ix + 1, iy + 3)])
        elif deco.kind == "icicle":
            pygame.draw.polygon(self.screen, ICE_BLUE, [(ix - 2, iy - 6), (ix + 2, iy - 6), (ix, iy + 6)])
            pygame.draw.polygon(self.screen, FROST, [(ix - 1, iy - 5), (ix + 1, iy - 5), (ix, iy + 3)])
        elif deco.kind == "statue":
            pygame.draw.rect(self.screen, GOLEM_GRAY, (ix - 4, iy - 2, 8, 10))
            pygame.draw.circle(self.screen, GOLEM_GRAY, (ix, iy - 5), 4)
            pygame.draw.circle(self.screen, (200, 50, 50), (ix - 1, iy - 6), 1)
            pygame.draw.circle(self.screen, (200, 50, 50), (ix + 1, iy - 6), 1)
        elif deco.kind == "fire_pit":
            pygame.draw.ellipse(self.screen, DARK_GRAY, (ix - 6, iy - 2, 12, 6))
            fh = 4 + int(3 * math.sin(deco.anim * 4))
            pygame.draw.ellipse(self.screen, FIRE_RED, (ix - 4, iy - 2 - fh, 8, fh + 2))
            pygame.draw.ellipse(self.screen, FIRE_ORANGE, (ix - 2, iy - fh, 4, fh - 1))
        elif deco.kind == "demon_skull":
            pygame.draw.circle(self.screen, DEMON_RED, (ix, iy - 2), 5)
            pygame.draw.rect(self.screen, DEMON_RED, (ix - 3, iy + 2, 6, 4))
            pygame.draw.circle(self.screen, BLACK, (ix - 2, iy - 2), 2)
            pygame.draw.circle(self.screen, BLACK, (ix + 2, iy - 2), 2)
            pygame.draw.polygon(self.screen, DEMON_DARK, [(ix - 5, iy - 5), (ix - 3, iy - 8), (ix - 2, iy - 4)])
            pygame.draw.polygon(self.screen, DEMON_DARK, [(ix + 5, iy - 5), (ix + 3, iy - 8), (ix + 2, iy - 4)])
        elif deco.kind == "lava_pool":
            t = deco.anim
            base_r = clamp(160 + 40 * math.sin(t * 2))
            pygame.draw.ellipse(self.screen, (base_r, 60, 10), (ix - 7, iy - 3, 14, 8))
            pygame.draw.ellipse(self.screen, (min(255, base_r + 30), 90, 15), (ix - 4, iy - 1, 8, 4))
        elif deco.kind == "dark_crystal":
            glow = clamp(100 + 60 * math.sin(deco.anim * 1.5))
            pygame.draw.polygon(self.screen, (glow, 20, glow + 30), [(ix - 3, iy + 5), (ix, iy - 8), (ix + 3, iy + 5)])
            pygame.draw.polygon(self.screen, (min(255, glow + 40), 30, min(255, glow + 50)),
                                [(ix - 1, iy + 3), (ix, iy - 5), (ix + 1, iy + 3)])

        deco.anim += 0.02

    def draw_trap(self, trap, ox, oy):
        tx, ty = trap["x"] - ox, trap["y"] - oy
        if tx < -20 or tx > SW + 20 or ty < -20 or ty > SH + 20:
            return
        ix, iy = int(tx), int(ty)
        t = trap["anim"]
        if trap["cooldown"] > 0:
            pulse = clamp(80 + 60 * math.sin(t * 8))
            pygame.draw.rect(self.screen, (pulse, pulse // 3, 0), (ix - 6, iy - 6, 12, 12))
            # Spikes up
            for sp in range(-4, 5, 4):
                pygame.draw.polygon(self.screen, (160, 160, 170), [(ix + sp - 2, iy - 4), (ix + sp, iy - 10), (ix + sp + 2, iy - 4)])
        else:
            pygame.draw.rect(self.screen, (50, 40, 30), (ix - 6, iy - 6, 12, 12))
            pygame.draw.rect(self.screen, (60, 50, 40), (ix - 5, iy - 5, 10, 10), 1)
            # Pressure plate look
            pygame.draw.rect(self.screen, (70, 60, 45), (ix - 3, iy - 3, 6, 6))

    def draw_chest(self, chest, ox, oy):
        cx, cy = chest["x"] - ox, chest["y"] - oy
        if cx < -20 or cx > SW + 20 or cy < -20 or cy > SH + 20:
            return
        ix, iy = int(cx), int(cy)
        tier = chest["tier"]
        sc = self.screen
        if not chest["opened"]:
            body_col = BROWN if tier == 1 else DARK_GOLD if tier == 2 else (180, 60, 200)
            b_hi = (min(255, body_col[0]+30), min(255, body_col[1]+22), min(255, body_col[2]+15))
            b_sh = (max(0, body_col[0]-25), max(0, body_col[1]-18), max(0, body_col[2]-12))
            b_spec = (min(255, b_hi[0]+15), min(255, b_hi[1]+12), min(255, b_hi[2]+8))
            pygame.draw.rect(sc, b_sh, (ix-6, iy-3, 14, 10))
            pygame.draw.rect(sc, body_col, (ix-7, iy-4, 14, 10))
            pygame.draw.rect(sc, b_hi, (ix-7, iy-4, 14, 2))
            pygame.draw.rect(sc, b_hi, (ix-7, iy-4, 2, 8))
            pygame.draw.rect(sc, b_spec, (ix-5, iy-2, 5, 3))
            band_col = (max(0, body_col[0]-35), max(0, body_col[1]-28), max(0, body_col[2]-18))
            band_hi = (max(0, body_col[0]-15), max(0, body_col[1]-10), max(0, body_col[2]-5))
            pygame.draw.rect(sc, band_col, (ix-7, iy-1, 14, 2))
            pygame.draw.line(sc, band_hi, (ix-7, iy-1), (ix+7, iy-1), 1)
            lid_col = (min(255, body_col[0]+20), min(255, body_col[1]+15), min(255, body_col[2]+10))
            lid_hi = (min(255, lid_col[0]+20), min(255, lid_col[1]+15), min(255, lid_col[2]+10))
            lid_sh = (max(0, lid_col[0]-20), max(0, lid_col[1]-15), max(0, lid_col[2]-10))
            pygame.draw.rect(sc, lid_sh, (ix-7, iy-7, 16, 5))
            pygame.draw.rect(sc, lid_col, (ix-8, iy-8, 16, 5))
            pygame.draw.rect(sc, lid_hi, (ix-8, iy-8, 16, 1))
            pygame.draw.rect(sc, lid_hi, (ix-8, iy-8, 2, 4))
            pygame.draw.arc(sc, lid_sh, pygame.Rect(ix-7, iy-11, 16, 10), 0, PI, 3)
            pygame.draw.arc(sc, lid_col, pygame.Rect(ix-8, iy-12, 16, 10), 0, PI, 2)
            pygame.draw.arc(sc, lid_hi, pygame.Rect(ix-8, iy-12, 12, 8), 0.3, PI-0.3, 1)
            lock_col = GOLD if tier >= 2 else SILVER
            lock_hi = (min(255, lock_col[0]+30), min(255, lock_col[1]+25), min(255, lock_col[2]+18))
            lock_sh = (max(0, lock_col[0]-25), max(0, lock_col[1]-20), max(0, lock_col[2]-12))
            pygame.draw.rect(sc, lock_sh, (ix-1, iy-1, 4, 4))
            pygame.draw.rect(sc, lock_col, (ix-2, iy-2, 4, 4))
            pygame.draw.rect(sc, lock_hi, (ix-2, iy-2, 4, 1))
            pygame.draw.circle(sc, lock_sh, (ix+1, iy-3), 2)
            pygame.draw.circle(sc, lock_col, (ix, iy-4), 2)
            pygame.draw.circle(sc, lock_hi, (ix-1, iy-5), 1)
            if tier >= 2:
                glow_a = clamp(150 + 80 * math.sin(self.water_anim * 3))
                glow_col = (glow_a, min(255, glow_a+20), 0) if tier == 2 else (glow_a, glow_a//2, glow_a)
                glow_s = pygame.Surface((24, 24), pygame.SRCALPHA)
                for r in range(10, 0, -2):
                    a = clamp(40 * (1 - r / 10))
                    pygame.draw.circle(glow_s, (*glow_col, a), (12, 12), r)
                sc.blit(glow_s, (ix-12, iy-16))
        else:
            db_hi = (min(255, DARK_BROWN[0]+20), min(255, DARK_BROWN[1]+15), min(255, DARK_BROWN[2]+10))
            db_sh = (max(0, DARK_BROWN[0]-15), max(0, DARK_BROWN[1]-10), max(0, DARK_BROWN[2]-8))
            pygame.draw.rect(sc, db_sh, (ix-6, iy-1, 14, 8))
            pygame.draw.rect(sc, DARK_BROWN, (ix-7, iy-2, 14, 8))
            pygame.draw.rect(sc, db_hi, (ix-7, iy-2, 14, 1))
            pygame.draw.rect(sc, (40, 30, 20), (ix-5, iy-1, 10, 6))
            pygame.draw.rect(sc, (30, 22, 14), (ix-4, iy, 8, 4))
            b_hi = (min(255, BROWN[0]+20), min(255, BROWN[1]+15), min(255, BROWN[2]+10))
            b_sh = (max(0, BROWN[0]-15), max(0, BROWN[1]-10), max(0, BROWN[2]-8))
            pygame.draw.rect(sc, b_sh, (ix-7, iy-9, 16, 5))
            pygame.draw.rect(sc, BROWN, (ix-8, iy-10, 16, 5))
            pygame.draw.rect(sc, b_hi, (ix-8, iy-10, 16, 1))
            lid_open = (min(255, BROWN[0]+10), min(255, BROWN[1]+10), min(255, BROWN[2]+5))
            lid_hi = (min(255, lid_open[0]+15), min(255, lid_open[1]+12), min(255, lid_open[2]+8))
            pygame.draw.rect(sc, (max(0, lid_open[0]-12), max(0, lid_open[1]-10), max(0, lid_open[2]-5)),
                             (ix-6, iy-13, 14, 5))
            pygame.draw.rect(sc, lid_open, (ix-7, iy-14, 14, 5))
            pygame.draw.rect(sc, lid_hi, (ix-7, iy-14, 14, 1))

    # ========== GAME RENDERING ==========

    def draw_game(self):
        ox = int(self.cam_x) + self.shake_x
        oy = int(self.cam_y) + self.shake_y

        for layer_surf, depth in self._parallax_layers:
            px = -int(ox * depth) % (SW + 200) - 100
            py = -int(oy * depth) % (SH + 200) - 100
            self.screen.blit(layer_surf, (px, py))

        sx_start = max(0, ox // TILE)
        sy_start = max(0, oy // TILE)
        sx_end = min(self.dungeon.W, (ox + SW) // TILE + 2)
        sy_end = min(self.dungeon.H, (oy + SH) // TILE + 2)

        ao_s = pygame.Surface((TILE, TILE), pygame.SRCALPHA)

        for gy in range(sy_start, sy_end):
            for gx in range(sx_start, sx_end):
                rx, ry = gx * TILE - ox, gy * TILE - oy
                tile = self.dungeon.tiles[gy][gx]
                self.draw_tile(gx, gy, rx, ry, tile)
                if tile not in WALL_TYPES:
                    for dx2, dy2 in [(0, -1), (0, 1), (-1, 0), (1, 0)]:
                        nx, ny = gx + dx2, gy + dy2
                        if 0 <= nx < self.dungeon.W and 0 <= ny < self.dungeon.H:
                            if self.dungeon.tiles[ny][nx] in WALL_TYPES:
                                ao_s.fill((0, 0, 0, 0))
                                if dy2 == -1:
                                    ao_s.fill((0, 0, 0, 35), (0, 0, TILE, 6))
                                    ao_s.fill((0, 0, 0, 18), (0, 6, TILE, 4))
                                elif dy2 == 1:
                                    ao_s.fill((0, 0, 0, 30), (0, TILE-5, TILE, 5))
                                    ao_s.fill((0, 0, 0, 15), (0, TILE-9, TILE, 4))
                                elif dx2 == -1:
                                    ao_s.fill((0, 0, 0, 28), (0, 0, 5, TILE))
                                    ao_s.fill((0, 0, 0, 12), (5, 0, 3, TILE))
                                elif dx2 == 1:
                                    ao_s.fill((0, 0, 0, 28), (TILE-5, 0, 5, TILE))
                                    ao_s.fill((0, 0, 0, 12), (TILE-8, 0, 3, TILE))
                                self.screen.blit(ao_s, (rx, ry))
                if tile in WALL_TYPES:
                    for dx2, dy2 in [(0, 1), (0, -1)]:
                        nx, ny = gx + dx2, gy + dy2
                        if 0 <= nx < self.dungeon.W and 0 <= ny < self.dungeon.H:
                            nt = self.dungeon.tiles[ny][nx]
                            if nt not in WALL_TYPES:
                                edge = (clamp(90), clamp(85), clamp(100))
                                if dy2 == 1:
                                    pygame.draw.line(self.screen, edge, (rx, ry + TILE - 1), (rx + TILE, ry + TILE - 1), 2)
                                else:
                                    pygame.draw.line(self.screen, edge, (rx, ry), (rx + TILE, ry), 2)

        # Draw decorations
        for deco in self.dungeon.decorations:
            self.draw_decoration(deco, ox, oy)

        # Draw traps
        for trap in self.dungeon.traps:
            self.draw_trap(trap, ox, oy)

        # Draw chests
        for chest in self.dungeon.chests:
            self.draw_chest(chest, ox, oy)

        # Draw projectile trails
        trail_s = pygame.Surface((SW, SH), pygame.SRCALPHA)
        for proj in self.projectiles:
            n = len(proj.positions)
            if n < 2:
                continue
            for i, (px2, py2) in enumerate(proj.positions):
                prx, pry = int(px2 - ox), int(py2 - oy)
                frac = i / n
                sz = max(1, int(proj.size * frac * 0.7))
                a = clamp(120 * frac)
                pygame.draw.circle(trail_s, (*proj.color, a), (prx, pry), sz)
                if sz > 1:
                    pygame.draw.circle(trail_s, (min(255, proj.color[0]+60), min(255, proj.color[1]+60),
                                                  min(255, proj.color[2]+60), clamp(a*0.5)), (prx, pry), sz+1)
        self.screen.blit(trail_s, (0, 0))

        self._spawn_wall_edge_particles(ox, oy)
        if self.wall_edge_particles:
            wp_s = pygame.Surface((SW, SH), pygame.SRCALPHA)
            for wp in self.wall_edge_particles:
                wpx, wpy = int(wp[0]) - ox, int(wp[1]) - oy
                if wpx < -10 or wpx > SW + 10 or wpy < -10 or wpy > SH + 10:
                    continue
                frac = wp[4] / wp[5]
                sz = max(1, int(wp[6] * frac))
                a = clamp(140 * frac)
                pygame.draw.circle(wp_s, (*wp[7], a), (wpx, wpy), sz)
            self.screen.blit(wp_s, (0, 0))

        shadow_layer = pygame.Surface((SW, SH), pygame.SRCALPHA)
        torch_list = []
        for gy2 in range(sy_start, sy_end):
            for gx2 in range(sx_start, sx_end):
                if self.dungeon.tiles[gy2][gx2] == WALL_TORCH:
                    torch_list.append((gx2 * TILE + TILE // 2, gy2 * TILE + TILE // 2))
        p = self.player
        all_shadow_ents = [(p.x, p.y, 10)] + [(e.x, e.y, 8) for e in self.entities if e.alive and
            e.kind in ("enemy", "ranged", "bat", "skeleton", "ghost", "spider", "necromancer", "golem", "demon",
                        "boss", "frost_lich", "demon_king")]
        for ex2, ey2, base_r in all_shadow_ents:
            esx, esy = int(ex2) - ox, int(ey2) - oy
            if esx < -40 or esx > SW + 40 or esy < -40 or esy > SH + 40:
                continue
            best_torch = None
            best_dist = 999999
            for tx2, ty2 in torch_list:
                d = math.hypot(tx2 - ex2, ty2 - ey2)
                if d < best_dist and d < TILE * 8:
                    best_dist = d
                    best_torch = (tx2, ty2)
            if best_torch:
                dx2 = ex2 - best_torch[0]
                dy2 = ey2 - best_torch[1]
                dist = math.hypot(dx2, dy2) or 1
                ndx, ndy = dx2 / dist, dy2 / dist
                sh_len = min(20, int(12 * (1 - dist / (TILE * 8))))
                sh_a = clamp(50 * (1 - dist / (TILE * 8)))
                sh_x = esx + int(ndx * sh_len)
                sh_y = esy + 10 + int(ndy * sh_len * 0.5)
                sw2 = base_r + sh_len // 2
                sh2 = max(2, 4 - sh_len // 6)
                pygame.draw.ellipse(shadow_layer, (0, 0, 0, sh_a),
                    (sh_x - sw2, sh_y - sh2, sw2 * 2, sh2 * 2))
        self.screen.blit(shadow_layer, (0, 0))

        # Draw entities (sorted by y for depth)
        all_drawable = [(e.y, e) for e in self.entities if e.alive or e.death_anim < 1.5]
        all_drawable.append((self.player.y, "player"))
        all_drawable.sort(key=lambda x: x[0])

        for _, obj in all_drawable:
            if obj == "player":
                p = self.player
                ppx, ppy = p.x - ox, p.y - oy
                if p.fire_ring_timer > 0:
                    ring_r = 25 + int(5 * math.sin(self.water_anim * 4))
                    ring_s = pygame.Surface((ring_r * 2 + 10, ring_r * 2 + 10), pygame.SRCALPHA)
                    for ri in range(ring_r, ring_r - 6, -1):
                        a = clamp(80 * (1 - (ring_r - ri) / 6))
                        pygame.draw.circle(ring_s, (255, 100, 20, a), (ring_r + 5, ring_r + 5), ri, 2)
                    self.screen.blit(ring_s, (int(ppx) - ring_r - 5, int(ppy) - ring_r - 5))
                if p.shield_timer > 0:
                    sh_r = 20 + int(3 * math.sin(self.water_anim * 3))
                    sh_s = pygame.Surface((sh_r * 2 + 6, sh_r * 2 + 6), pygame.SRCALPHA)
                    pygame.draw.circle(sh_s, (100, 180, 255, 50), (sh_r + 3, sh_r + 3), sh_r)
                    pygame.draw.circle(sh_s, (150, 210, 255, 100), (sh_r + 3, sh_r + 3), sh_r, 2)
                    self.screen.blit(sh_s, (int(ppx) - sh_r - 3, int(ppy) - sh_r - 3))
                self.draw_player_character(int(ppx), int(ppy), p.facing_x, p.swing_timer, p.swing_angle,
                                           p.walk_cycle, p.blinking, p.hit_timer > 0, p.dashing)
            else:
                e = obj
                ex, ey = e.x - ox, e.y - oy
                if ex < -60 or ex > SW + 60 or ey < -60 or ey > SH + 60:
                    continue
                if e.kind == "boss":
                    self.draw_boss_character(int(ex), int(ey), e)
                elif e.kind == "frost_lich":
                    self.draw_frost_lich(int(ex), int(ey), e)
                elif e.kind == "demon_king":
                    self.draw_demon_king(int(ex), int(ey), e)
                elif e.kind == "princess":
                    self.draw_princess_character(int(ex), int(ey), e)
                elif e.kind == "merchant":
                    self.draw_merchant(int(ex), int(ey), e)
                elif e.kind in ("enemy", "ranged", "bat", "skeleton", "ghost", "spider", "necromancer", "golem", "demon"):
                    self.draw_enemy_character(int(ex), int(ey), e)
                elif e.kind == "stairs":
                    self.draw_stairs(int(ex), int(ey), e)
                elif e.kind in ("potion", "coin", "key", "armor", "speed_boots", "fire_scroll", "bomb", "mana_crystal", "life_ring", "ice_scroll"):
                    self.draw_item(int(ex), int(ey), e)

        # Draw projectiles with glow
        for proj in self.projectiles:
            prx, pry = int(proj.x - ox), int(proj.y - oy)
            ps = proj.size
            glow_r = ps + 8
            glow_s = pygame.Surface((glow_r*2+4, glow_r*2+4), pygame.SRCALPHA)
            cx, cy = glow_r+2, glow_r+2
            for r in range(glow_r, ps, -2):
                a = clamp(50 * (1 - (r - ps) / (glow_r - ps)))
                pygame.draw.circle(glow_s, (*proj.color, a), (cx, cy), r)
            self.screen.blit(glow_s, (prx - glow_r - 2, pry - glow_r - 2))
            sh_col = (max(0, proj.color[0]-30), max(0, proj.color[1]-30), max(0, proj.color[2]-30))
            pygame.draw.circle(self.screen, sh_col, (prx+1, pry+1), ps+1)
            pygame.draw.circle(self.screen, proj.color, (prx, pry), ps)
            hi_col = (min(255, proj.color[0]+80), min(255, proj.color[1]+80), min(255, proj.color[2]+80))
            pygame.draw.circle(self.screen, hi_col, (prx, pry), ps, 1)
            spec = (min(255, proj.color[0]+120), min(255, proj.color[1]+120), min(255, proj.color[2]+120))
            pygame.draw.circle(self.screen, spec, (prx-1, pry-1), max(1, ps//2))

        # Particles
        for part in self.particles:
            prx, pry = part.x - ox, part.y - oy
            frac = part.life / part.max_life
            sz = max(1, int(part.size * frac))
            if part.glow:
                glow_s = pygame.Surface((sz * 4, sz * 4), pygame.SRCALPHA)
                a = clamp(120 * frac)
                pygame.draw.circle(glow_s, (*part.color, a), (sz * 2, sz * 2), sz * 2)
                pygame.draw.circle(glow_s, (*part.color, min(255, a + 80)), (sz * 2, sz * 2), sz)
                self.screen.blit(glow_s, (int(prx) - sz * 2, int(pry) - sz * 2))
            else:
                pygame.draw.circle(self.screen, part.color, (int(prx), int(pry)), sz)

        # Damage texts
        for txt in self.dmg_texts:
            tx, ty = txt[0] - ox, txt[1] - oy
            alpha = clamp(255 * txt[4])
            font_size = txt[5] if len(txt) > 5 else 12
            font = self.font_sm if font_size >= 14 else self.font_xs
            r = font.render(txt[2], True, txt[3])
            r.set_alpha(alpha)
            self.screen.blit(r, (int(tx) - r.get_width() // 2, int(ty)))

        # Lighting
        p = self.player
        ppx, ppy = p.x - ox, p.y - oy
        dark = pygame.Surface((SW, SH), pygame.SRCALPHA)
        dark.fill((0, 0, 0, 90))

        # Player light
        pr = 220
        pygame.draw.circle(dark, (0, 0, 0, 0), (int(ppx), int(ppy)), pr)
        for r in range(pr, pr + 80, 3):
            a = clamp(90 * (r - pr) / 80)
            pygame.draw.circle(dark, (0, 0, 0, a), (int(ppx), int(ppy)), r, 3)

        # Torch lights
        for gy in range(sy_start, sy_end):
            for gx in range(sx_start, sx_end):
                if self.dungeon.tiles[gy][gx] == WALL_TORCH:
                    tx, ty = gx * TILE + TILE // 2 - ox, gy * TILE + TILE // 2 - oy
                    flicker = int(8 * math.sin(self.water_anim * 6 + gx * 3 + gy * 5))
                    tr = 50 + flicker
                    pygame.draw.circle(dark, (0, 0, 0, 0), (int(tx), int(ty)), tr)

        # Entity lights
        for e in self.entities:
            if not e.alive:
                continue
            ex2, ey2 = e.x - ox, e.y - oy
            if e.kind in ("stairs", "princess"):
                pygame.draw.circle(dark, (0, 0, 0, 0), (int(ex2), int(ey2)), 70)
            elif e.kind == "boss" and e.boss_phase >= 2:
                pygame.draw.circle(dark, (0, 0, 0, 0), (int(ex2), int(ey2)), 50)

        # Lava glow
        for gy in range(sy_start, sy_end):
            for gx in range(sx_start, sx_end):
                if self.dungeon.tiles[gy][gx] == FLOOR_LAVA:
                    lx, ly = gx * TILE + TILE // 2 - ox, gy * TILE + TILE // 2 - oy
                    pygame.draw.circle(dark, (0, 0, 0, 0), (int(lx), int(ly)), 30)

        self.screen.blit(dark, (0, 0))
        self.screen.blit(self.vignette, (0, 0))

        floor_tint = pygame.Surface((SW, SH), pygame.SRCALPHA)
        fl = self.floor    
        if fl == 1:
            floor_tint.fill((10, 15, 8, 18))
        elif fl == 2:
            floor_tint.fill((5, 8, 20, 22))
        elif fl == 3:
            floor_tint.fill((20, 8, 5, 20))
        elif fl == 4:
            floor_tint.fill((5, 15, 25, 25))
        elif fl == 5:
            floor_tint.fill((25, 5, 8, 28))
        self.screen.blit(floor_tint, (0, 0))

        # Ambient dust particles
        dust_s = pygame.Surface((SW, SH), pygame.SRCALPHA)
        t = self.water_anim
        for i in range(18):
            dx = (i * 137 + int(t * 8 + i * 20)) % SW
            dy = (i * 89 + int(t * 5 + i * 15)) % SH
            da = clamp(30 + 25 * math.sin(t * 1.2 + i * 0.8))
            ds = 1 + (i % 2)
            pygame.draw.circle(dust_s, (200, 195, 180, da), (dx, dy), ds)
        self.screen.blit(dust_s, (0, 0))

        # Screen flash
        if self.screen_flash > 0:
            flash_s = pygame.Surface((SW, SH), pygame.SRCALPHA)
            fa = clamp(200 * self.screen_flash / 0.4)
            flash_s.fill((*self.screen_flash_color, fa))
            self.screen.blit(flash_s, (0, 0))

        self.draw_ui()
        self.draw_minimap()

    def draw_stairs(self, sx, sy, e):
        bob_a = e.anim
        glow = clamp(180 + 75 * math.sin(bob_a * 2))
        sc = self.screen
        glow_s = pygame.Surface((40, 40), pygame.SRCALPHA)
        for r in range(18, 0, -2):
            a = clamp(40 * (1 - r / 18))
            pygame.draw.circle(glow_s, (0, glow, glow, a), (20, 20), r)
        sc.blit(glow_s, (sx-20, sy-20))
        dc_sh = (max(0, DARK_CYAN[0]-15), max(0, DARK_CYAN[1]-15), max(0, DARK_CYAN[2]-15))
        dc_hi = (min(255, DARK_CYAN[0]+20), min(255, DARK_CYAN[1]+20), min(255, DARK_CYAN[2]+20))
        pygame.draw.rect(sc, dc_sh, (sx-9, sy-9, 20, 20), border_radius=4)
        pygame.draw.rect(sc, DARK_CYAN, (sx-10, sy-10, 20, 20), border_radius=4)
        pygame.draw.rect(sc, dc_hi, (sx-10, sy-10, 20, 3), border_radius=4)
        c_hi = (min(255, CYAN[0]+25), min(255, CYAN[1]+25), min(255, CYAN[2]+25))
        c_sh = (max(0, CYAN[0]-20), max(0, CYAN[1]-20), max(0, CYAN[2]-20))
        pygame.draw.rect(sc, c_sh, (sx-6, sy-6, 14, 14), border_radius=3)
        pygame.draw.rect(sc, CYAN, (sx-7, sy-7, 14, 14), border_radius=3)
        pygame.draw.rect(sc, c_hi, (sx-7, sy-7, 14, 2), border_radius=3)
        for i in range(3):
            step_y = sy - 5 + i * 4
            step_col = (min(255, CYAN[0]+30), min(255, CYAN[1]+30), min(255, CYAN[2]+30))
            step_hi = (min(255, step_col[0]+20), min(255, step_col[1]+20), min(255, step_col[2]+20))
            step_sh = (max(0, step_col[0]-20), max(0, step_col[1]-20), max(0, step_col[2]-20))
            w = 10 - i * 4
            x = sx - 5 + i * 2
            pygame.draw.rect(sc, step_sh, (x+1, step_y+1, w, 3))
            pygame.draw.rect(sc, step_col, (x, step_y, w, 3))
            pygame.draw.rect(sc, step_hi, (x, step_y, w, 1))
        pygame.draw.circle(sc, (0, glow, glow), (sx, sy), 16, 2)
        pygame.draw.circle(sc, (0, min(255, glow+30), min(255, glow+30)), (sx, sy), 15, 1)
        arr_sh = (180, 180, 190)
        pygame.draw.polygon(sc, arr_sh, [(sx-3, sy+3), (sx+5, sy+3), (sx+1, sy-4)])
        pygame.draw.polygon(sc, WHITE, [(sx-4, sy+2), (sx+4, sy+2), (sx, sy-5)])
        pygame.draw.polygon(sc, (240, 245, 255), [(sx-2, sy+1), (sx+2, sy+1), (sx, sy-3)])

    def draw_item(self, sx, sy, e):
        bob = int(4 * math.sin(e.anim * 2))
        iy = sy + bob
        sc = self.screen

        item_s = pygame.Surface((24, 24), pygame.SRCALPHA)
        glow_pulse = clamp(100 + 60 * math.sin(e.anim * 3))
        for r in range(11, 0, -2):
            a = clamp(glow_pulse * 0.25 * (1 - r / 11))
            pygame.draw.circle(item_s, (glow_pulse, glow_pulse, min(255, glow_pulse+40), a), (12, 12), r)
        sc.blit(item_s, (sx-12, iy-12))

        if e.kind == "potion":
            pygame.draw.rect(sc, (28, 90, 38), (sx-2, iy-1, 6, 8), border_radius=2)
            pygame.draw.rect(sc, (40, 120, 50), (sx-3, iy-2, 6, 8), border_radius=2)
            pygame.draw.rect(sc, (60, 155, 70), (sx-1, iy-1, 3, 4))
            pygame.draw.rect(sc, (80, 180, 95), (sx, iy, 1, 3))
            pygame.draw.rect(sc, (45, 130, 55), (sx-2, iy-4, 4, 3))
            pygame.draw.rect(sc, (60, 160, 70), (sx-2, iy-4, 4, 1))
            pygame.draw.rect(sc, (max(0, BROWN[0]-15), max(0, BROWN[1]-10), max(0, BROWN[2]-8)), (sx-1, iy-6, 4, 2))
            pygame.draw.rect(sc, BROWN, (sx-2, iy-6, 4, 2))
            pygame.draw.rect(sc, (min(255, BROWN[0]+20), min(255, BROWN[1]+15), min(255, BROWN[2]+10)), (sx-2, iy-6, 4, 1))
            if int(e.anim * 5) % 3 == 0:
                pygame.draw.circle(sc, WHITE, (sx+2, iy-1), 1)

        elif e.kind == "coin":
            pygame.draw.circle(sc, (max(0, GOLD[0]-25), max(0, GOLD[1]-20), max(0, GOLD[2]-10)), (sx+1, iy+1), 6)
            pygame.draw.circle(sc, GOLD, (sx, iy), 6)
            pygame.draw.circle(sc, YELLOW, (sx, iy), 4)
            pygame.draw.circle(sc, (min(255, GOLD[0]+40), min(255, GOLD[1]+30), min(255, GOLD[2]+15)), (sx-2, iy-2), 2)
            pygame.draw.circle(sc, (min(255, GOLD[0]+60), min(255, GOLD[1]+50), min(255, GOLD[2]+30)), (sx-2, iy-3), 1)
            pygame.draw.line(sc, DARK_GOLD, (sx, iy-3), (sx, iy+3), 1)

        elif e.kind == "key":
            s_hi = (min(255, SILVER[0]+25), min(255, SILVER[1]+20), min(255, SILVER[2]+18))
            s_sh = (max(0, SILVER[0]-25), max(0, SILVER[1]-20), max(0, SILVER[2]-18))
            pygame.draw.circle(sc, s_sh, (sx+1, iy-3), 4, 1)
            pygame.draw.circle(sc, SILVER, (sx, iy-4), 4, 1)
            pygame.draw.circle(sc, s_hi, (sx-1, iy-5), 2)
            pygame.draw.circle(sc, SILVER, (sx, iy-4), 2)
            pygame.draw.rect(sc, s_sh, (sx, iy, 2, 8))
            pygame.draw.rect(sc, SILVER, (sx-1, iy-1, 2, 8))
            pygame.draw.line(sc, s_hi, (sx-1, iy-1), (sx-1, iy+6), 1)
            pygame.draw.rect(sc, SILVER, (sx, iy+4, 3, 2))
            pygame.draw.rect(sc, SILVER, (sx, iy+1, 3, 2))

        elif e.kind == "armor":
            a_sh = (max(0, LIGHT_BLUE[0]-30), max(0, LIGHT_BLUE[1]-25), max(0, LIGHT_BLUE[2]-15))
            pygame.draw.polygon(sc, a_sh,
                [(sx-5, iy-5), (sx+7, iy-5), (sx+7, iy+3), (sx+1, iy+9), (sx-5, iy+3)])
            pygame.draw.polygon(sc, LIGHT_BLUE,
                [(sx-6, iy-6), (sx+6, iy-6), (sx+6, iy+2), (sx, iy+8), (sx-6, iy+2)])
            pygame.draw.polygon(sc, (180, 220, 255),
                [(sx-4, iy-4), (sx+4, iy-4), (sx+4, iy), (sx, iy+5), (sx-4, iy)])
            pygame.draw.polygon(sc, (210, 240, 255),
                [(sx-3, iy-3), (sx+1, iy-3), (sx+1, iy-1), (sx-3, iy-1)])
            pygame.draw.line(sc, WHITE, (sx, iy-4), (sx, iy+4), 1)
            pygame.draw.line(sc, WHITE, (sx-3, iy-1), (sx+3, iy-1), 1)

        elif e.kind == "speed_boots":
            b_sh = (max(0, BROWN[0]-15), max(0, BROWN[1]-10), max(0, BROWN[2]-8))
            b_hi = (min(255, BROWN[0]+20), min(255, BROWN[1]+15), min(255, BROWN[2]+10))
            pygame.draw.rect(sc, b_sh, (sx-4, iy+3, 10, 6))
            pygame.draw.rect(sc, BROWN, (sx-5, iy+2, 10, 6))
            pygame.draw.rect(sc, b_hi, (sx-5, iy+2, 10, 1))
            db_hi = (min(255, DARK_BROWN[0]+15), min(255, DARK_BROWN[1]+10), min(255, DARK_BROWN[2]+8))
            for bx in [(-4, 4), (1, 4)]:
                pygame.draw.rect(sc, (max(0, DARK_BROWN[0]-10), max(0, DARK_BROWN[1]-8), max(0, DARK_BROWN[2]-5)),
                                 (sx+bx[0]+1, iy-1, bx[1], 6))
                pygame.draw.rect(sc, DARK_BROWN, (sx+bx[0], iy-2, bx[1], 6))
                pygame.draw.rect(sc, db_hi, (sx+bx[0], iy-2, bx[1], 1))
            w_off = int(3 * math.sin(e.anim * 6))
            pygame.draw.line(sc, (255, 220, 60), (sx+6, iy+w_off), (sx+10, iy-3+w_off), 2)
            pygame.draw.line(sc, YELLOW, (sx+6, iy+w_off), (sx+10, iy-3+w_off), 1)
            pygame.draw.line(sc, (255, 220, 60), (sx+10, iy-3+w_off), (sx+6, iy-6+w_off), 2)
            pygame.draw.line(sc, YELLOW, (sx+10, iy-3+w_off), (sx+6, iy-6+w_off), 1)

        elif e.kind == "fire_scroll":
            sc_sh = (170, 150, 110)
            sc_hi = (220, 200, 165)
            pygame.draw.rect(sc, sc_sh, (sx-2, iy-5, 6, 12))
            pygame.draw.rect(sc, (200, 180, 140), (sx-3, iy-6, 6, 12))
            pygame.draw.rect(sc, sc_hi, (sx-3, iy-6, 2, 10))
            pygame.draw.rect(sc, (155, 135, 95), (sx-4, iy-7, 8, 2))
            pygame.draw.rect(sc, (180, 160, 120), (sx-4, iy-7, 8, 1))
            pygame.draw.rect(sc, (155, 135, 95), (sx-4, iy+5, 8, 2))
            flame_h = 3 + int(2 * math.sin(e.anim * 5))
            pygame.draw.ellipse(sc, (max(0, FIRE_RED[0]-20), 0, 0), (sx-2, iy-3, 4, flame_h+1))
            pygame.draw.ellipse(sc, FIRE_RED, (sx-2, iy-4, 4, flame_h))
            pygame.draw.ellipse(sc, FIRE_ORANGE, (sx-1, iy-3, 2, flame_h-1))
            pygame.draw.ellipse(sc, (255, 255, 120), (sx, iy-2, 1, max(1, flame_h-2)))

        elif e.kind == "bomb":
            pygame.draw.circle(sc, (35, 35, 40), (sx+1, iy+3), 6)
            pygame.draw.circle(sc, DARK_GRAY, (sx, iy+2), 6)
            pygame.draw.circle(sc, (75, 75, 85), (sx-2, iy), 3)
            pygame.draw.circle(sc, (90, 90, 100), (sx-2, iy-1), 1)
            pygame.draw.circle(sc, (60, 60, 70), (sx, iy+2), 4)
            pygame.draw.line(sc, (max(0, BROWN[0]-10), max(0, BROWN[1]-8), max(0, BROWN[2]-5)), (sx+1, iy-3), (sx+3, iy-6), 2)
            pygame.draw.line(sc, BROWN, (sx, iy-4), (sx+2, iy-7), 2)
            spark = clamp(200 + 55 * math.sin(e.anim * 8))
            spark_s = pygame.Surface((10, 10), pygame.SRCALPHA)
            for r in range(4, 0, -1):
                sa = clamp(120 * (1 - r / 4))
                pygame.draw.circle(spark_s, (spark, spark, 0, sa), (5, 5), r)
            sc.blit(spark_s, (sx-3, iy-13))
            pygame.draw.circle(sc, (spark, spark, 0), (sx+2, iy-8), 2)
            pygame.draw.circle(sc, (255, 255, 180), (sx+2, iy-8), 1)

        elif e.kind == "mana_crystal":
            glow = clamp(180 + 60 * math.sin(e.anim * 3))
            cryst_s = pygame.Surface((16, 20), pygame.SRCALPHA)
            for r in range(8, 0, -1):
                ca = clamp(60 * (1 - r / 8))
                pygame.draw.circle(cryst_s, (glow//2, glow, 255, ca), (8, 10), r)
            sc.blit(cryst_s, (sx-8, iy-10))
            pygame.draw.polygon(sc, (max(0, glow//2-20), max(0, glow-20), 220),
                [(sx+1, iy-7), (sx+6, iy+1), (sx+1, iy+7), (sx-4, iy+1)])
            pygame.draw.polygon(sc, (glow//2, glow, 255),
                [(sx, iy-8), (sx+5, iy), (sx, iy+6), (sx-5, iy)])
            pygame.draw.polygon(sc, (min(255, glow), min(255, glow+30), 255),
                [(sx, iy-5), (sx+3, iy), (sx, iy+3), (sx-3, iy)])
            pygame.draw.polygon(sc, (min(255, glow+30), 255, 255),
                [(sx-1, iy-3), (sx+1, iy-1), (sx-1, iy+1), (sx-2, iy-1)])

        elif e.kind == "life_ring":
            glow = clamp(160 + 60 * math.sin(e.anim * 2.5))
            ring_s = pygame.Surface((20, 20), pygame.SRCALPHA)
            for r in range(9, 0, -1):
                ra = clamp(50 * (1 - r / 9))
                pygame.draw.circle(ring_s, (50, glow, 80, ra), (10, 10), r)
            sc.blit(ring_s, (sx-10, iy-10))
            pygame.draw.circle(sc, (35, max(0, glow-25), 60), (sx+1, iy+1), 7, 2)
            pygame.draw.circle(sc, (50, glow, 80), (sx, iy), 7, 2)
            pygame.draw.circle(sc, (70, min(255, glow+20), 100), (sx-2, iy-2), 5, 1)
            pygame.draw.circle(sc, EMERALD, (sx, iy), 5, 1)
            pygame.draw.circle(sc, (100, 255, 140), (sx-1, iy-2), 2)
            pygame.draw.circle(sc, (180, 255, 200), (sx-1, iy-3), 1)

        elif e.kind == "ice_scroll":
            sc_col = (180, 200, 220)
            sc_hi = (200, 220, 240)
            sc_sh = (150, 170, 195)
            pygame.draw.rect(sc, sc_sh, (sx-2, iy-5, 6, 12))
            pygame.draw.rect(sc, sc_col, (sx-3, iy-6, 6, 12))
            pygame.draw.rect(sc, sc_hi, (sx-3, iy-6, 2, 10))
            cap_sh = (135, 155, 175)
            cap_col = (160, 180, 200)
            pygame.draw.rect(sc, cap_sh, (sx-4, iy-7, 8, 2))
            pygame.draw.rect(sc, cap_col, (sx-4, iy-7, 8, 1))
            pygame.draw.rect(sc, cap_sh, (sx-4, iy+5, 8, 2))
            ice_s = pygame.Surface((10, 10), pygame.SRCALPHA)
            for r in range(4, 0, -1):
                ia = clamp(80 * (1 - r / 4))
                pygame.draw.circle(ice_s, (*ICE_BLUE, ia), (5, 5), r)
            sc.blit(ice_s, (sx-5, iy-6))
            pygame.draw.circle(sc, ICE_BLUE, (sx, iy-1), 3)
            pygame.draw.circle(sc, FROST, (sx, iy-1), 1)
            pygame.draw.circle(sc, (240, 250, 255), (sx-1, iy-2), 1)

    # ========== UI ==========

    def _draw_gradient_bar(self, x, y, w, h, fill_pct, col_top, col_bot, bg_col, border_col):
        sc = self.screen
        pygame.draw.rect(sc, (max(0, bg_col[0] - 10), max(0, bg_col[1] - 10), max(0, bg_col[2] - 8)),
                         (x - 1, y - 1, w + 2, h + 2), border_radius=4)
        pygame.draw.rect(sc, bg_col, (x, y, w, h), border_radius=3)
        fill = max(0, int(w * min(1.0, fill_pct)))
        if fill > 0:
            bar_s = pygame.Surface((fill, h), pygame.SRCALPHA)
            for row in range(h):
                frac = row / max(1, h - 1)
                r = int(col_top[0] + (col_bot[0] - col_top[0]) * frac)
                g = int(col_top[1] + (col_bot[1] - col_top[1]) * frac)
                b = int(col_top[2] + (col_bot[2] - col_top[2]) * frac)
                pygame.draw.line(bar_s, (clamp(r), clamp(g), clamp(b)), (0, row), (fill - 1, row))
            hi_s = pygame.Surface((fill, 3), pygame.SRCALPHA)
            hi_s.fill((255, 255, 255, 45))
            bar_s.blit(hi_s, (0, 1))
            sc.blit(bar_s, (x, y))
        pygame.draw.rect(sc, border_col, (x, y, w, h), 1, border_radius=3)

    def draw_ui(self):
        p = self.player
        sc = self.screen

        panel = pygame.Surface((248, 88), pygame.SRCALPHA)
        for row in range(88):
            a = clamp(120 + row * 0.4)
            pygame.draw.line(panel, (8, 5, 15, a), (0, row), (247, row))
        sc.blit(panel, (8, SH - 92))
        pygame.draw.rect(sc, (100, 70, 140), (8, SH - 92, 248, 88), 1, border_radius=6)
        pygame.draw.rect(sc, (140, 100, 180), (9, SH - 92, 246, 1))

        portrait_x, portrait_y = 22, SH - 82
        port_bg = pygame.Surface((36, 36), pygame.SRCALPHA)
        for row in range(36):
            a = 80 + row * 2
            pygame.draw.line(port_bg, (20, 15, 35, clamp(a)), (0, row), (35, row))
        sc.blit(port_bg, (portrait_x - 3, portrait_y - 3))
        pygame.draw.rect(sc, (80, 60, 120), (portrait_x - 3, portrait_y - 3, 36, 36), 1, border_radius=4)
        skin_sh = (max(0, SKIN[0] - 20), max(0, SKIN[1] - 18), max(0, SKIN[2] - 15))
        pygame.draw.circle(sc, skin_sh, (portrait_x + 16, portrait_y + 11), 10)
        pygame.draw.circle(sc, SKIN, (portrait_x + 15, portrait_y + 10), 10)
        pygame.draw.circle(sc, (min(255, SKIN[0] + 12), min(255, SKIN[1] + 8), min(255, SKIN[2] + 5)),
                           (portrait_x + 13, portrait_y + 7), 5)
        pygame.draw.arc(sc, HAIR_BROWN, pygame.Rect(portrait_x + 5, portrait_y, 20, 14), 0, PI, 3)
        pygame.draw.circle(sc, (35, 70, 155), (portrait_x + 12, portrait_y + 9), 2)
        pygame.draw.circle(sc, (35, 70, 155), (portrait_x + 18, portrait_y + 9), 2)
        pygame.draw.circle(sc, BLACK, (portrait_x + 12, portrait_y + 9), 1)
        pygame.draw.circle(sc, BLACK, (portrait_x + 18, portrait_y + 9), 1)
        pygame.draw.circle(sc, WHITE, (portrait_x + 11, portrait_y + 8), 1)
        pygame.draw.circle(sc, WHITE, (portrait_x + 17, portrait_y + 8), 1)
        pygame.draw.rect(sc, (105, 115, 155), (portrait_x + 5, portrait_y + 4, 20, 3))
        pygame.draw.line(sc, (130, 140, 175), (portrait_x + 5, portrait_y + 4), (portrait_x + 24, portrait_y + 4))
        lvl_badge = self.font_tiny.render(f"LV{p.level}", True, GOLD)
        sc.blit(lvl_badge, (portrait_x + 2, portrait_y + 24))

        bx, by, bw, bh = 60, SH - 80, 185, 18
        hp_pct = p.hp / p.max_hp if p.max_hp > 0 else 0
        if hp_pct > 0.6:
            ct, cb = (80, 230, 100), (30, 150, 45)
        elif hp_pct > 0.3:
            ct, cb = (255, 240, 70), (200, 170, 30)
        else:
            ct, cb = (240, 70, 60), (160, 25, 20)
        self._draw_gradient_bar(bx, by, bw, bh, hp_pct, ct, cb, (35, 12, 12), (120, 50, 50))
        ht = self.font_xs.render(f"HP {p.hp}/{p.max_hp}", True, WHITE)
        ht_sh = self.font_xs.render(f"HP {p.hp}/{p.max_hp}", True, (0, 0, 0))
        sc.blit(ht_sh, (bx + bw // 2 - ht.get_width() // 2 + 1, by + 3))
        sc.blit(ht, (bx + bw // 2 - ht.get_width() // 2, by + 2))

        xp_y = by + bh + 4
        xp_pct = p.xp / p.xp_to_next if p.xp_to_next > 0 else 0
        self._draw_gradient_bar(bx, xp_y, bw, 8, xp_pct,
                                (180, 120, 240), (100, 50, 160), (18, 12, 32), (80, 60, 120))
        lvl = self.font_tiny.render(f"XP {p.xp}/{p.xp_to_next}", True, (190, 160, 230))
        sc.blit(lvl, (bx + 4, xp_y - 1))

        # Dash bar
        dx, dy = 60, SH - 52
        pct = 1 - p.dash_cd / 2.0
        dw = 80
        pygame.draw.rect(self.screen, DARK_GRAY, (dx, dy, dw, 6), border_radius=3)
        pygame.draw.rect(self.screen, LIGHT_BLUE if pct >= 1 else GRAY, (dx, dy, int(dw * min(1, pct)), 6), border_radius=3)
        self.screen.blit(self.font_tiny.render("DASH[SHIFT]", True, LIGHT_BLUE if pct >= 1 else GRAY), (dx, dy - 11))

        # Inventory panel
        inv_panel = pygame.Surface((350, 30), pygame.SRCALPHA)
        inv_panel.fill((0, 0, 0, 120))
        self.screen.blit(inv_panel, (260, SH - 42))

        # Mana bar
        mana_x, mana_y = 60, SH - 46
        mana_w = 120
        mana_pct = p.mana / p.max_mana if p.max_mana > 0 else 0
        self._draw_gradient_bar(mana_x, mana_y, mana_w, 8, mana_pct,
                                (130, 190, 255), (50, 90, 200), (12, 12, 38), (70, 100, 180))
        mt = self.font_tiny.render(f"MP {int(p.mana)}/{p.max_mana}", True, ICE_BLUE)
        self.screen.blit(mt, (mana_x + 4, mana_y - 1))

        inv_x = 270
        items_info = [
            (f"Potions[E]: {p.potions}", GREEN),
            (f"Keys: {p.keys}", GOLD),
            (f"Coins: {p.coins}", YELLOW),
            (f"Floor: {self.floor}/5", PURPLE),
        ]
        for text, col in items_info:
            ts = self.font_xs.render(text, True, col)
            self.screen.blit(ts, (inv_x, SH - 38))
            inv_x += ts.get_width() + 18

        # Combo display
        if p.combo > 1:
            ct = self.font_md.render(f"COMBO x{p.combo}!", True, ORANGE)
            self.screen.blit(ct, (SW - ct.get_width() - 20, SH - 90))
            mult = self.font_xs.render(f"DMG x{1 + p.combo * 0.12:.1f}", True, YELLOW)
            self.screen.blit(mult, (SW - mult.get_width() - 20, SH - 60))

        # Ability cooldown indicators
        abilities = []
        if p.fireball_cd > 0:
            abilities.append((f"Fire:{p.fireball_cd:.0f}s", FIRE_RED))
        if p.ice_cd > 0:
            abilities.append((f"Ice:{p.ice_cd:.0f}s", ICE_BLUE))
        if p.arrow_cd > 0:
            abilities.append((f"Arrow:{p.arrow_cd:.0f}s", SILVER))
        if p.charge_atk_cd > 0:
            abilities.append((f"Charge:{p.charge_atk_cd:.0f}s", ORANGE))
        for i, (abtxt, abcol) in enumerate(abilities):
            at = self.font_tiny.render(abtxt, True, abcol)
            self.screen.blit(at, (10, SH - 120 - i * 16))

        # Shield indicator
        if p.shield_timer > 0:
            shield_txt = self.font_xs.render(f"Shield: {p.shield_timer:.0f}s", True, LIGHT_BLUE)
            self.screen.blit(shield_txt, (260, SH - 60))

        # Armor indicator
        if p.armor > 0:
            armor_txt = self.font_xs.render(f"Armor: {p.armor}", True, SILVER)
            self.screen.blit(armor_txt, (360, SH - 60))

        # Poison status
        if p.poison_timer > 0:
            ptxt = self.font_xs.render(f"POISON {p.poison_timer:.0f}s", True, POISON_GREEN)
            self.screen.blit(ptxt, (260, SH - 76))

        # Freeze status
        if p.freeze_timer > 0:
            ftxt = self.font_xs.render(f"FROZEN {p.freeze_timer:.0f}s", True, ICE_BLUE)
            self.screen.blit(ftxt, (350, SH - 76))

        # Fire ring indicator
        if p.fire_ring_timer > 0:
            frtxt = self.font_xs.render(f"Fire Ring {p.fire_ring_timer:.0f}s", True, FIRE_ORANGE)
            self.screen.blit(frtxt, (260, SH - 92))

        # Bombs count
        if p.bombs > 0:
            btxt = self.font_xs.render(f"Bombs[B]: {p.bombs}", True, DARK_GRAY)
            self.screen.blit(btxt, (inv_x, SH - 38))

        # Kill counter
        kill_txt = self.font_tiny.render(f"Kills: {self.kills_total}", True, RED)
        self.screen.blit(kill_txt, (SW - 80, 10))

        # Time
        mins = int(self.game_time) // 60
        secs = int(self.game_time) % 60
        time_txt = self.font_tiny.render(f"{mins:02d}:{secs:02d}", True, GRAY)
        self.screen.blit(time_txt, (SW - 80, 25))

    def draw_minimap(self):
        mm_size = 130
        mm_x, mm_y = SW - mm_size - 12, 45
        mm_bg = pygame.Surface((mm_size, mm_size), pygame.SRCALPHA)
        mm_bg.fill((0, 0, 0, 150))
        self.screen.blit(mm_bg, (mm_x, mm_y))
        pygame.draw.rect(self.screen, PURPLE, (mm_x, mm_y, mm_size, mm_size), 2, border_radius=4)

        scale = mm_size / max(self.dungeon.W, self.dungeon.H)
        for gy in range(self.dungeon.H):
            for gx in range(self.dungeon.W):
                t = self.dungeon.tiles[gy][gx]
                if t not in WALL_TYPES:
                    rx = mm_x + int(gx * scale)
                    ry = mm_y + int(gy * scale)
                    sz = max(1, int(scale))
                    if t == FLOOR_LAVA:
                        col = (80, 40, 20)
                    elif t == FLOOR_ICE:
                        col = (80, 100, 130)
                    elif t == FLOOR_POISON:
                        col = (40, 70, 30)
                    else:
                        col = (50, 45, 65)
                    pygame.draw.rect(self.screen, col, (rx, ry, sz, sz))

        # Player
        pp_x = mm_x + int((self.player.x / TILE) * scale)
        pp_y = mm_y + int((self.player.y / TILE) * scale)
        pygame.draw.circle(self.screen, GREEN, (pp_x, pp_y), 3)
        fx_dir = self.player.facing_x if self.player.facing_x != 0 else 0
        fy_dir = self.player.facing_y if hasattr(self.player, 'facing_y') else 0
        pygame.draw.circle(self.screen, WHITE, (pp_x + fx_dir * 3, pp_y + int(fy_dir * 3)), 1)

        for e in self.entities:
            if not e.alive:
                continue
            emx = mm_x + int((e.x / TILE) * scale)
            emy = mm_y + int((e.y / TILE) * scale)
            if e.kind in ("enemy", "ranged", "bat", "skeleton", "spider"):
                pygame.draw.circle(self.screen, RED, (emx, emy), 1)
            elif e.kind == "ghost":
                pygame.draw.circle(self.screen, GHOST_BLUE, (emx, emy), 1)
            elif e.kind in ("necromancer", "golem", "demon"):
                pygame.draw.circle(self.screen, ORANGE, (emx, emy), 2)
            elif e.kind in ("boss", "frost_lich", "demon_king"):
                pygame.draw.circle(self.screen, PURPLE, (emx, emy), 3)
            elif e.kind == "stairs":
                pygame.draw.circle(self.screen, CYAN, (emx, emy), 2)
            elif e.kind == "princess":
                pygame.draw.circle(self.screen, PINK, (emx, emy), 2)
            elif e.kind == "merchant":
                pygame.draw.circle(self.screen, GOLD, (emx, emy), 2)

        title = self.font_tiny.render(f"Floor {self.floor}", True, GOLD)
        self.screen.blit(title, (mm_x + mm_size // 2 - title.get_width() // 2, mm_y - 12))

    def draw_pause(self):
        overlay = pygame.Surface((SW, SH), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.screen.blit(overlay, (0, 0))
        title = self.font_big.render("PAUSED", True, PURPLE)
        self.screen.blit(title, (SW // 2 - title.get_width() // 2, SH // 3))
        sub = self.font_md.render("[ESC/P] Resume", True, WHITE)
        self.screen.blit(sub, (SW // 2 - sub.get_width() // 2, SH // 3 + 60))

        if self.player:
            stats = [
                f"Level: {self.player.level}  |  HP: {self.player.hp}/{self.player.max_hp}",
                f"ATK: {self.player.atk_dmg}  |  Armor: {self.player.armor}",
                f"Kills: {self.kills_total}  |  Coins: {self.player.coins}",
                f"Total DMG: {self.player.total_dmg}",
            ]
            for i, line in enumerate(stats):
                st = self.font_sm.render(line, True, GRAY)
                self.screen.blit(st, (SW // 2 - st.get_width() // 2, SH // 2 + 30 + i * 30))

    # ========== MENU ==========

    def draw_menu(self):
        t = self.menu_anim
        sc = self.screen

        for y in range(0, SH, 2):
            frac = y / SH
            r = int(8 + 10 * frac)
            g = int(4 + 6 * frac)
            b = int(18 + 14 * frac)
            pygame.draw.line(sc, (r, g, b), (0, y), (SW, y))

        for i in range(80):
            a = 20 + int(15 * math.sin(t * 0.5 + i * 0.7))
            x = (i * 137 + int(t * 12)) % SW
            y = (i * 89 + int(t * 6)) % SH
            sz = 1 + (i % 3)
            star_s = pygame.Surface((sz*4, sz*4), pygame.SRCALPHA)
            pygame.draw.circle(star_s, (max(0, a+15), max(0, a+10), min(255, a+30), 60), (sz*2, sz*2), sz*2)
            pygame.draw.circle(star_s, (max(0, a), max(0, a-5), min(255, a+10), 180), (sz*2, sz*2), sz)
            sc.blit(star_s, (x-sz*2, y-sz*2))

        for i in range(30):
            ex = (i * 97 + int(t * 30)) % SW
            ey = SH - (i * 43 + int(t * 40 + i * 20)) % SH
            eb = clamp(150 + 80 * math.sin(t * 3 + i))
            ember_s = pygame.Surface((12, 12), pygame.SRCALPHA)
            for r2 in range(5, 0, -1):
                ea = clamp(80 * (1 - r2 / 5))
                pygame.draw.circle(ember_s, (eb, clamp(eb*0.5), 0, ea), (6, 6), r2)
            pygame.draw.circle(ember_s, (eb, clamp(eb*0.5), 0, 220), (6, 6), 2)
            pygame.draw.circle(ember_s, (255, clamp(eb*0.7), 0, 255), (5, 5), 1)
            sc.blit(ember_s, (ex-6, ey-6))

        fog_s = pygame.Surface((SW, 80), pygame.SRCALPHA)
        for fy in range(80):
            fa = clamp(25 * (1 - fy / 80) * (0.5 + 0.5 * math.sin(t * 0.3 + fy * 0.05)))
            pygame.draw.line(fog_s, (30, 20, 50, fa), (0, fy), (SW, fy))
        sc.blit(fog_s, (0, SH - 80))

        title_x = SW // 2
        title_y = SH // 6

        title_glow = pygame.Surface((400, 60), pygame.SRCALPHA)
        glow_a = clamp(30 + 15 * math.sin(t * 1.5))
        for r2 in range(50, 0, -5):
            a = clamp(glow_a * (1 - r2 / 50))
            pygame.draw.ellipse(title_glow, (100, 40, 140, a), (200-r2*3, 30-r2, r2*6, r2*2))
        sc.blit(title_glow, (title_x - 200, title_y - 10))

        title_s2 = self.font_title.render("DUNGEON", True, (20, 8, 30))
        title_s = self.font_title.render("DUNGEON", True, (50, 25, 75))
        title = self.font_title.render("DUNGEON", True, PURPLE)
        title_hi = self.font_title.render("DUNGEON", True, (min(255, PURPLE[0]+40), min(255, PURPLE[1]+30), min(255, PURPLE[2]+45)))
        tw = title.get_width()
        sc.blit(title_s2, (title_x - tw//2 + 4, title_y + 4))
        sc.blit(title_s, (title_x - tw//2 + 2, title_y + 2))
        sc.blit(title, (title_x - tw//2, title_y))
        hi_s = pygame.Surface((tw, title.get_height()//2), pygame.SRCALPHA)
        hi_s.blit(title_hi, (0, 0))
        hi_s.set_alpha(80)
        sc.blit(hi_s, (title_x - tw//2, title_y))

        title2_s2 = self.font_title.render("OF SHADOWS", True, (30, 6, 6))
        title2_s = self.font_title.render("OF SHADOWS", True, (80, 20, 20))
        title2 = self.font_title.render("OF SHADOWS", True, RED)
        title2_hi = self.font_title.render("OF SHADOWS", True, (min(255, RED[0]+50), min(255, RED[1]+25), min(255, RED[2]+15)))
        tw2 = title2.get_width()
        sc.blit(title2_s2, (title_x - tw2//2 + 4, title_y + 74))
        sc.blit(title2_s, (title_x - tw2//2 + 2, title_y + 72))
        sc.blit(title2, (title_x - tw2//2, title_y + 70))
        hi_s2 = pygame.Surface((tw2, title2.get_height()//2), pygame.SRCALPHA)
        hi_s2.blit(title2_hi, (0, 0))
        hi_s2.set_alpha(70)
        sc.blit(hi_s2, (title_x - tw2//2, title_y + 70))

        sword_y = title_y + 140
        s_sh = (max(0, SILVER[0]-30), max(0, SILVER[1]-25), max(0, SILVER[2]-20))
        s_hi = (min(255, SILVER[0]+25), min(255, SILVER[1]+22), min(255, SILVER[2]+18))
        pygame.draw.line(sc, s_sh, (title_x-80, sword_y+1), (title_x+80, sword_y+1), 3)
        pygame.draw.line(sc, SILVER, (title_x-80, sword_y), (title_x+80, sword_y), 2)
        pygame.draw.line(sc, s_hi, (title_x-78, sword_y-1), (title_x+78, sword_y-1), 1)
        gold_sh = (max(0, GOLD[0]-30), max(0, GOLD[1]-25), max(0, GOLD[2]-15))
        gold_hi = (min(255, GOLD[0]+30), min(255, GOLD[1]+25), min(255, GOLD[2]+18))
        pygame.draw.circle(sc, gold_sh, (title_x+1, sword_y+1), 5)
        pygame.draw.circle(sc, GOLD, (title_x, sword_y), 4)
        pygame.draw.circle(sc, gold_hi, (title_x-1, sword_y-1), 2)
        for side in [-1, 1]:
            bx = title_x + side * 85
            pygame.draw.polygon(sc, s_sh, [(bx, sword_y-2), (bx+side*11, sword_y+1), (bx, sword_y+4)])
            pygame.draw.polygon(sc, SILVER, [(bx, sword_y-3), (bx+side*10, sword_y), (bx, sword_y+3)])
            pygame.draw.polygon(sc, s_hi, [(bx, sword_y-2), (bx+side*7, sword_y-1), (bx, sword_y+1)])

        tag_pulse = 0.7 + 0.3 * math.sin(t * 1.2)
        tag_c = tuple(clamp(int(v * tag_pulse)) for v in (150, 145, 160))
        tag = self.font_sm.render("A Dark Adventure Awaits...", True, tag_c)
        tag_sh = self.font_sm.render("A Dark Adventure Awaits...", True, (30, 28, 35))
        sc.blit(tag_sh, (title_x - tag.get_width()//2 + 1, sword_y + 16))
        sc.blit(tag, (title_x - tag.get_width()//2, sword_y + 15))

        opts = ["[ENTER] Start Game", "[H] How to Play", "[ESC] Quit"]
        for i, txt in enumerate(opts):
            oy = SH // 2 + 80 + i * 50
            pulse = 0.6 + 0.4 * abs(math.sin(t * 2)) if i == 0 else 1.0
            c = tuple(clamp(int(v * pulse)) for v in (200, 200, 220))
            c_sh = tuple(max(0, v - 80) for v in c)
            r_sh = self.font_md.render(txt, True, c_sh)
            r = self.font_md.render(txt, True, c)
            rw = r.get_width()
            sc.blit(r_sh, (title_x - rw//2 + 2, oy + 2))
            sc.blit(r, (title_x - rw//2, oy))
            if i == 0:
                arrow_x = title_x - rw//2 - 22
                arrow_bob = int(3 * math.sin(t * 3))
                pygame.draw.polygon(sc, gold_sh, [(arrow_x, oy+6+arrow_bob), (arrow_x+9, oy+11+arrow_bob), (arrow_x, oy+16+arrow_bob)])
                pygame.draw.polygon(sc, GOLD, [(arrow_x, oy+5+arrow_bob), (arrow_x+8, oy+10+arrow_bob), (arrow_x, oy+15+arrow_bob)])
                pygame.draw.polygon(sc, gold_hi, [(arrow_x, oy+6+arrow_bob), (arrow_x+5, oy+9+arrow_bob), (arrow_x, oy+12+arrow_bob)])

        vig_top = pygame.Surface((SW, 60), pygame.SRCALPHA)
        for vy in range(60):
            va = clamp(80 * (1 - vy / 60))
            pygame.draw.line(vig_top, (0, 0, 0, va), (0, vy), (SW, vy))
        sc.blit(vig_top, (0, 0))
        vig_bot = pygame.Surface((SW, 60), pygame.SRCALPHA)
        for vy in range(60):
            va = clamp(80 * vy / 60)
            pygame.draw.line(vig_bot, (0, 0, 0, va), (0, vy), (SW, vy))
        sc.blit(vig_bot, (0, SH-60))

        ft_sh = self.font_xs.render("v2.0  |  Top-Down Dungeon Crawler  |  Python + Pygame", True, (15, 12, 20))
        ft = self.font_xs.render("v2.0  |  Top-Down Dungeon Crawler  |  Python + Pygame", True, (60, 55, 70))
        sc.blit(ft_sh, (title_x - ft.get_width()//2 + 1, SH - 29))
        sc.blit(ft, (title_x - ft.get_width()//2, SH - 30))

    # ========== HOW TO PLAY ==========

    def draw_how_to_play(self):
        self.screen.fill((8, 5, 15))
        title = self.font_big.render("HOW TO PLAY", True, PURPLE)
        self.screen.blit(title, (SW // 2 - title.get_width() // 2, 25))

        pages = [
            [
                ("MOVEMENT", GOLD, True),
                ("  Arrow Keys - Move around the dungeon", WHITE, False),
                ("  SHIFT - Dash through enemies (2s cooldown)", LIGHT_BLUE, False),
                ("  Mouse - Aim your attacks", WHITE, False),
                ("", WHITE, False),
                ("COMBAT", GOLD, True),
                ("  SPACE - Slash with sword", WHITE, False),
                ("  E - Drink healing potion (+20 HP)", GREEN, False),
                ("  15% chance for CRITICAL HIT (2x damage!)", YELLOW, False),
                ("  Chain hits for COMBO multiplier", ORANGE, False),
                ("", WHITE, False),
                ("ITEMS", GOLD, True),
                ("  Walk over items to pick them up", WHITE, False),
                ("  Open treasure chests for loot!", GOLD, False),
            ],
            [
                ("ABILITIES (use Mana)", GOLD, True),
                ("  F - Fireball (ranged fire attack)", FIRE_RED, False),
                ("  X - Ice Blast (freeze nearby enemies)", ICE_BLUE, False),
                ("  R - Arrow (fast ranged shot)", SILVER, False),
                ("  Q - Shield (block incoming damage)", LIGHT_BLUE, False),
                ("  C - Charge Attack (powerful melee)", ORANGE, False),
                ("  B - Throw Bomb (area explosion)", DARK_GRAY, False),
                ("", WHITE, False),
                ("ENEMIES", GOLD, True),
                ("  Ghost - Phases through walls, drains mana", GHOST_BLUE, False),
                ("  Spider - Poisons on hit", SPIDER_BROWN, False),
                ("  Necromancer - Summons skeletons", NECRO_GREEN, False),
                ("  Golem - Heavy armor, slow but tough", GOLEM_GRAY, False),
                ("  Demon - Shoots triple fireballs", DEMON_RED, False),
            ],
            [
                ("BOSSES", GOLD, True),
                ("  Shadow Lord (Floor 3) - Multi-phase boss", DARK_PURPLE, False),
                ("  Frost Lich (Floor 4) - Ice attacks", ICE_BLUE, False),
                ("  Demon King (Floor 5) - Final boss!", DEMON_RED, False),
                ("", WHITE, False),
                ("HAZARDS", GOLD, True),
                ("  Spike Traps - Step on them, take damage", ORANGE, False),
                ("  Lava Tiles - Burns you over time!", RED, False),
                ("  Ice Tiles - Slippery sliding!", ICE_BLUE, False),
                ("  Poison Tiles - Damage over time", POISON_GREEN, False),
                ("", WHITE, False),
                ("OBJECTIVE", GOLD, True),
                ("  Clear 5 dungeon floors", WHITE, False),
                ("  Defeat bosses & rescue Princess Lyra!", PINK, False),
                ("  P/ESC to pause during gameplay", GRAY, False),
            ],
        ]

        page = pages[self.htp_page]
        for i, (txt, col, header) in enumerate(page):
            font = self.font_sm if not header else self.font_md
            r = font.render(txt, True, col)
            y = 90 + i * 38
            self.screen.blit(r, (80, y))
            if header:
                pygame.draw.line(self.screen, col, (80, y + 28), (80 + r.get_width(), y + 28), 1)

        nav = self.font_sm.render(f"<- Arrow Keys ->  Page {self.htp_page + 1}/3   [ESC] Back", True, GRAY)
        self.screen.blit(nav, (SW // 2 - nav.get_width() // 2, SH - 50))
        for i in range(3):
            col = PURPLE if i == self.htp_page else DARK_GRAY
            pygame.draw.circle(self.screen, col, (SW // 2 - 20 + i * 20, SH - 75), 5)
            if i == self.htp_page:
                pygame.draw.circle(self.screen, WHITE, (SW // 2 - 20 + i * 20, SH - 75), 5, 1)

    # ========== CUTSCENES ==========

    def draw_intro_cutscene(self):
        s = pygame.Surface((SW, SH))
        t = self.story_timer
        st = t

        if self.story_scene == 0:
            s.fill((5, 3, 10))
            cx, cy = SW // 2, SH // 2 - 50
            for i in range(50):
                sx2 = (i * 137 + 50) % SW
                sy2 = (i * 89 + 20) % (SH // 2)
                bright = clamp(120 + 80 * math.sin(t * 2 + i * 0.5))
                pygame.draw.circle(s, (bright, bright, max(0, bright - 20)), (sx2, sy2), 2 if i % 5 == 0 else 1)
            # Castle with more detail
            pygame.draw.rect(s, (50, 45, 60), (cx - 120, cy, 240, 160))
            pygame.draw.rect(s, (55, 50, 65), (cx - 100, cy + 10, 200, 140))
            # Towers
            for tx2 in [-130, 90]:
                pygame.draw.rect(s, (45, 40, 55), (cx + tx2, cy - 60, 40, 220))
                pygame.draw.polygon(s, (60, 50, 70), [(cx + tx2 - 5, cy - 60), (cx + tx2 + 20, cy - 100), (cx + tx2 + 45, cy - 60)])
            # Main tower
            pygame.draw.rect(s, (45, 40, 55), (cx - 25, cy - 100, 50, 260))
            pygame.draw.polygon(s, (70, 55, 80), [(cx - 35, cy - 100), (cx, cy - 160), (cx + 35, cy - 100)])
            # Windows with warm glow
            wg = clamp(180 + 50 * math.sin(t * 3))
            for wx, wy in [(cx - 60, cy + 40), (cx + 40, cy + 40), (cx - 60, cy + 80), (cx + 40, cy + 80),
                           (cx - 115, cy - 20), (cx + 105, cy - 20), (cx - 10, cy - 60)]:
                pygame.draw.rect(s, (wg, max(0, wg - 40), 0), (wx, wy, 20, 25))
                pygame.draw.rect(s, (min(255, wg + 20), max(0, wg - 20), 0), (wx + 3, wy + 3, 14, 19))
            # Gate
            pygame.draw.rect(s, (35, 30, 25), (cx - 20, cy + 100, 40, 60))
            pygame.draw.arc(s, (40, 35, 30), pygame.Rect(cx - 20, cy + 85, 40, 30), 0, PI, 2)
            # Cross on top
            cg = clamp(150 + 80 * math.sin(t * 2))
            pygame.draw.circle(s, (cg, cg, min(255, cg + 50)), (cx, cy - 180), 15)
            pygame.draw.circle(s, WHITE, (cx, cy - 180), 8)
            # Ground
            pygame.draw.rect(s, (30, 40, 25), (0, SH - 40, SW, 40))
            for gx in range(0, SW, 8):
                gh = random.randint(2, 6)
                pygame.draw.rect(s, (35, 50, 30), (gx, SH - 40 - gh, 3, gh))
            txt = self.font_md.render("The Kingdom of Eldrath...", True, GOLD)
            txt.set_alpha(min(255, int(t * 200)))
            s.blit(txt, (SW // 2 - txt.get_width() // 2, SH - 120))
            if t > 1.5:
                txt2 = self.font_sm.render("A land once peaceful, now shrouded in darkness.", True, SILVER)
                txt2.set_alpha(min(255, int((t - 1.5) * 200)))
                s.blit(txt2, (SW // 2 - txt2.get_width() // 2, SH - 80))

        elif self.story_scene == 1:
            s.fill((8, 4, 12))
            cx, cy = SW // 2, SH // 2
            # Dark throne room
            pygame.draw.rect(s, (20, 12, 25), (cx - 200, cy - 100, 400, 250))
            # Pillars
            for px2 in [-180, -100, 100, 180]:
                pygame.draw.rect(s, (35, 25, 40), (cx + px2 - 8, cy - 80, 16, 220))
                pygame.draw.rect(s, (40, 30, 45), (cx + px2 - 10, cy - 85, 20, 8))
                pygame.draw.rect(s, (40, 30, 45), (cx + px2 - 10, cy + 135, 20, 8))
            # Throne
            pygame.draw.rect(s, (50, 30, 40), (cx - 40, cy + 20, 80, 60))
            pygame.draw.rect(s, (60, 35, 50), (cx - 50, cy - 30, 100, 55))
            pygame.draw.polygon(s, GOLD, [(cx - 50, cy - 30), (cx, cy - 60), (cx + 50, cy - 30)])
            # Boss on throne
            boss_y = cy + 10
            bx = cx
            pygame.draw.rect(s, DARK_PURPLE, (bx - 25, boss_y - 25, 50, 55))
            pygame.draw.rect(s, (60, 30, 80), (bx - 20, boss_y + 30, 40, 15))
            eg = clamp(200 + 55 * math.sin(st * 5))
            pygame.draw.circle(s, (eg, 30, 30), (bx - 10, boss_y - 8), 7)
            pygame.draw.circle(s, (eg, 30, 30), (bx + 10, boss_y - 8), 7)
            pygame.draw.circle(s, YELLOW, (bx - 10, boss_y - 8), 3)
            pygame.draw.circle(s, YELLOW, (bx + 10, boss_y - 8), 3)
            for i in range(-15, 16, 10):
                pygame.draw.polygon(s, GOLD, [(bx + i - 4, boss_y - 30), (bx + i, boss_y - 45), (bx + i + 4, boss_y - 30)])
            # Dark aura
            for j in range(8):
                a = j * TAU / 8 + st * 1.5
                ax = bx + int(50 * math.cos(a))
                ay = boss_y + int(30 * math.sin(a))
                pygame.draw.circle(s, (40, 15, 50), (ax, ay), 4 + int(2 * math.sin(st * 3 + j)))
            txt = self.font_md.render("The Shadow Lord has risen...", True, RED)
            txt.set_alpha(min(255, int(st * 180)))
            s.blit(txt, (SW // 2 - txt.get_width() // 2, 60))
            if st > 1.5:
                txt2 = self.font_sm.render("His dark army spreads across the dungeon depths.", True, ORANGE)
                txt2.set_alpha(min(255, int((st - 1.5) * 200)))
                s.blit(txt2, (SW // 2 - txt2.get_width() // 2, 110))

        elif self.story_scene == 2:
            s.fill((5, 5, 15))
            cx, cy = SW // 2, SH // 2
            # Prison cell
            pygame.draw.rect(s, (25, 20, 30), (cx - 100, cy - 80, 200, 180))
            # Bars
            shake = int(3 * math.sin(st * 8)) if st > 2 else 0
            for i in range(-40, 41, 8):
                pygame.draw.line(s, (140, 140, 150), (cx + i + shake, cy - 80), (cx + i + shake, cy + 100), 3)
            pygame.draw.line(s, (140, 140, 150), (cx - 42 + shake, cy - 80), (cx + 42 + shake, cy - 80), 3)
            pygame.draw.line(s, (140, 140, 150), (cx - 42 + shake, cy + 100), (cx + 42 + shake, cy + 100), 3)
            pygame.draw.line(s, (140, 140, 150), (cx - 42 + shake, cy + 10), (cx + 42 + shake, cy + 10), 2)
            # Princess behind bars
            bob = int(2 * math.sin(st * 2))
            # Hair
            pygame.draw.polygon(s, HAIR_BLONDE, [(cx - 8, cy - 5 + bob), (cx + 8, cy - 5 + bob), (cx + 6, cy + 20 + bob), (cx - 6, cy + 20 + bob)])
            # Head
            pygame.draw.circle(s, SKIN, (cx, cy - 12 + bob), 12)
            # Crown
            pygame.draw.rect(s, GOLD, (cx - 7, cy - 22 + bob, 14, 5))
            for cx2 in [-4, 0, 4]:
                pygame.draw.polygon(s, GOLD, [(cx + cx2 - 2, cy - 22 + bob), (cx + cx2, cy - 28 + bob), (cx + cx2 + 2, cy - 22 + bob)])
            # Eyes (sad)
            pygame.draw.circle(s, (80, 140, 200), (cx - 4, cy - 13 + bob), 3)
            pygame.draw.circle(s, (80, 140, 200), (cx + 4, cy - 13 + bob), 3)
            # Tears
            if st > 1:
                tear_y = int((st * 10) % 15)
                pygame.draw.circle(s, (100, 160, 255), (cx - 6, cy - 8 + bob + tear_y), 2)
                pygame.draw.circle(s, (100, 160, 255), (cx + 6, cy - 10 + bob + tear_y), 2)
            # Dress
            pygame.draw.polygon(s, PINK, [(cx - 6, cy + 3 + bob), (cx + 6, cy + 3 + bob), (cx + 14, cy + 30 + bob), (cx - 14, cy + 30 + bob)])
            txt = self.font_md.render("Princess Lyra was captured!", True, PINK)
            txt.set_alpha(min(255, int(st * 200)))
            s.blit(txt, (SW // 2 - txt.get_width() // 2, SH - 120))
            if st > 1.5:
                txt2 = self.font_sm.render("Imprisoned in the deepest chamber of the dungeon.", True, SILVER)
                txt2.set_alpha(min(255, int((st - 1.5) * 200)))
                s.blit(txt2, (SW // 2 - txt2.get_width() // 2, SH - 80))

        elif self.story_scene == 3:
            s.fill((10, 8, 5))
            cx, cy = SW // 2, SH // 2 + 20
            # Training grounds
            pygame.draw.rect(s, (35, 45, 30), (0, SH - 80, SW, 80))
            for gx in range(0, SW, 6):
                gh = random.randint(3, 8)
                pygame.draw.rect(s, (40, 55, 35), (gx, SH - 80 - gh, 3, gh))
            # Knight character (detailed)
            kx, ky = cx, cy
            bob = int(4 * math.sin(st * 6))
            # Cape
            cape_sway = int(5 * math.sin(st * 3))
            pygame.draw.polygon(s, (60, 20, 30), [(kx - 8, ky - 15 + bob), (kx + 8, ky - 15 + bob),
                                                   (kx + 6 + cape_sway, ky + 20 + bob), (kx - 6 + cape_sway, ky + 20 + bob)])
            # Body armor
            pygame.draw.rect(s, (100, 105, 120), (kx - 8, ky - 5 + bob, 16, 15))
            pygame.draw.rect(s, (120, 125, 140), (kx - 6, ky - 3 + bob, 12, 4))
            # Legs
            leg_off = int(5 * math.sin(st * 6))
            pygame.draw.rect(s, (80, 80, 90), (kx - 4 + leg_off, ky + 10 + bob, 3, 10))
            pygame.draw.rect(s, (80, 80, 90), (kx + 1 - leg_off, ky + 10 + bob, 3, 10))
            # Boots
            pygame.draw.rect(s, (60, 50, 40), (kx - 5 + leg_off, ky + 18 + bob, 5, 4))
            pygame.draw.rect(s, (60, 50, 40), (kx + 0 - leg_off, ky + 18 + bob, 5, 4))
            # Head
            pygame.draw.circle(s, SKIN, (kx, ky - 12 + bob), 9)
            # Hair
            pygame.draw.arc(s, HAIR_BROWN, pygame.Rect(kx - 10, ky - 22 + bob, 20, 14), 0, PI, 3)
            # Helmet
            pygame.draw.rect(s, (110, 115, 130), (kx - 9, ky - 18 + bob, 18, 4))
            pygame.draw.circle(s, GOLD, (kx, ky - 18 + bob), 2)
            # Eyes (determined)
            pygame.draw.circle(s, WHITE, (kx - 3, ky - 13 + bob), 3)
            pygame.draw.circle(s, WHITE, (kx + 3, ky - 13 + bob), 3)
            pygame.draw.circle(s, (40, 80, 160), (kx - 3, ky - 13 + bob), 2)
            pygame.draw.circle(s, (40, 80, 160), (kx + 3, ky - 13 + bob), 2)
            # Eyebrows (determined)
            pygame.draw.line(s, HAIR_BROWN, (kx - 5, ky - 17 + bob), (kx - 1, ky - 16 + bob), 1)
            pygame.draw.line(s, HAIR_BROWN, (kx + 1, ky - 16 + bob), (kx + 5, ky - 17 + bob), 1)
            # Sword swinging
            sw_ang = st * 4
            tx, ty = kx + int(35 * math.sin(sw_ang)), ky - 20 + bob + int(10 * math.cos(sw_ang))
            pygame.draw.line(s, WHITE, (kx + 10, ky + bob - 5), (tx, ty), 3)
            pygame.draw.circle(s, GOLD, (tx, ty), 4)
            # Slash effect
            pygame.draw.arc(s, (255, 255, 200), pygame.Rect(tx - 15, ty - 15, 30, 30),
                            sw_ang - 0.5, sw_ang + 0.5, 2)
            txt = self.font_md.render("You are the last Knight...", True, SILVER)
            txt.set_alpha(min(255, int(st * 180)))
            s.blit(txt, (SW // 2 - txt.get_width() // 2, 60))
            if st > 2:
                txt2 = self.font_sm.render("Brave enough to enter the Dungeon of Shadows.", True, GOLD)
                txt2.set_alpha(min(255, int((st - 2) * 200)))
                s.blit(txt2, (SW // 2 - txt2.get_width() // 2, 110))

        elif self.story_scene == 4:
            s.fill((5, 3, 8))
            # Dramatic background
            for i in range(6):
                ray_a = i * PI / 3 + st * 0.3
                for r in range(0, 400, 5):
                    rx2 = int(SW // 2 + math.cos(ray_a) * r)
                    ry2 = int(SH // 2 + math.sin(ray_a) * r)
                    a = clamp(20 * (1 - r / 400))
                    pygame.draw.circle(s, (a, a // 2, a), (rx2, ry2), 3)
            txt = self.font_big.render("YOUR QUEST BEGINS", True, GOLD)
            txt.set_alpha(min(255, int(st * 150)))
            s.blit(txt, (SW // 2 - txt.get_width() // 2, SH // 3 - 40))
            txt2 = self.font_md.render("Descend. Slay. Rescue.", True, SILVER)
            txt2.set_alpha(min(255, int((st - 0.5) * 200)))
            s.blit(txt2, (SW // 2 - txt2.get_width() // 2, SH // 3 + 30))
            if st > 1.5:
                txt3 = self.font_sm.render("5 floors. Countless monsters. One hero.", True, GRAY)
                txt3.set_alpha(min(255, int((st - 1.5) * 200)))
                s.blit(txt3, (SW // 2 - txt3.get_width() // 2, SH // 3 + 70))
            if st > 2.5:
                pulse = clamp(100 + 155 * abs(math.sin((t - 2.5) * 2.5)))
                enter = self.font_md.render("[ENTER] Begin Adventure", True, (pulse, pulse, min(255, pulse + 20)))
                s.blit(enter, (SW // 2 - enter.get_width() // 2, SH - 80))

        self.screen.blit(s, (0, 0))
        if self.story_scene < 4:
            pulse = clamp(100 + 155 * abs(math.sin(self.story_timer * 2)))
            enter = self.font_xs.render("[ENTER/SPACE] Continue...", True, (pulse, pulse, min(255, pulse + 20)))
            self.screen.blit(enter, (SW // 2 - enter.get_width() // 2, SH - 30))
        # Scene indicator
        for i in range(5):
            col = GOLD if i <= self.story_scene else DARK_GRAY
            pygame.draw.circle(self.screen, col, (SW // 2 - 40 + i * 20, SH - 55), 4)

    def draw_ending_cutscene(self):
        s = pygame.Surface((SW, SH))
        t = self.ending_timer
        st = t

        if self.ending_scene == 0:
            s.fill((8, 3, 12))
            cx, cy = SW // 2, SH // 2
            # Boss death explosion
            for i in range(16):
                ang = i * TAU / 16 + st * 2
                dist = min(200, st * 60)
                ex = cx + int(dist * math.cos(ang))
                ey = cy + int(dist * math.sin(ang))
                bs = max(1, int(14 - st * 3))
                if bs > 0:
                    pygame.draw.circle(s, (40, 15, 50), (ex, ey), bs + 10)
                    pygame.draw.circle(s, (120, 40, 160), (ex, ey), max(1, bs))
            # Crumbling boss
            if st < 3:
                shake2 = int(st * 3)
                bx = cx + random.randint(-shake2, shake2)
                by = cy + random.randint(-shake2, shake2)
                alpha = clamp(255 * (1 - st / 3))
                boss_s = pygame.Surface((60, 70), pygame.SRCALPHA)
                pygame.draw.rect(boss_s, (*DARK_PURPLE, alpha), (0, 0, 60, 70))
                s.blit(boss_s, (bx - 30, by - 30))
            # Flash
            if st < 0.5:
                fl = pygame.Surface((SW, SH), pygame.SRCALPHA)
                fl.fill((255, 255, 255, clamp(200 * (1 - st / 0.5))))
                s.blit(fl, (0, 0))
            txt = self.font_big.render("THE SHADOW LORD FALLS!", True, GOLD)
            txt.set_alpha(min(255, int((st - 0.5) * 200)))
            s.blit(txt, (SW // 2 - txt.get_width() // 2, 80))

        elif self.ending_scene == 1:
            s.fill((8, 5, 15))
            cx, cy = SW // 2, SH // 2
            # Prison bars breaking
            for i in range(-40, 41, 8):
                bar_fall = max(0, st - 0.5) * 200
                by = cy - 80 + int(bar_fall * (abs(i) / 40))
                if by < SH:
                    pygame.draw.line(s, (140, 140, 150), (cx + i, by), (cx + i, by + 180), 3)
            # Princess stepping out
            px2 = cx - 60 + int(min(st, 3) * 30)
            py2 = cy
            bob = int(3 * math.sin(st * 5))
            # Princess detailed
            pygame.draw.polygon(s, PINK, [(px2 - 8, py2 + bob), (px2 + 8, py2 + bob), (px2 + 16, py2 + 25 + bob), (px2 - 16, py2 + 25 + bob)])
            pygame.draw.circle(s, SKIN, (px2, py2 - 12 + bob), 12)
            pygame.draw.polygon(s, HAIR_BLONDE, [(px2 - 10, py2 - 5 + bob), (px2 + 10, py2 - 5 + bob), (px2 + 8, py2 + 20 + bob), (px2 - 8, py2 + 20 + bob)])
            pygame.draw.arc(s, HAIR_BLONDE, pygame.Rect(px2 - 12, py2 - 22 + bob, 24, 16), 0, PI, 4)
            pygame.draw.circle(s, (80, 140, 200), (px2 - 4, py2 - 13 + bob), 3)
            pygame.draw.circle(s, (80, 140, 200), (px2 + 4, py2 - 13 + bob), 3)
            pygame.draw.arc(s, (220, 120, 140), pygame.Rect(px2 - 3, py2 - 7 + bob, 6, 5), PI, TAU, 1)
            # Crown
            pygame.draw.rect(s, GOLD, (px2 - 7, py2 - 22 + bob, 14, 5))
            # Knight
            kx = cx + 60
            ky = cy + bob
            pygame.draw.rect(s, (100, 105, 120), (kx - 8, ky - 5, 16, 15))
            pygame.draw.circle(s, SKIN, (kx, ky - 12), 9)
            pygame.draw.rect(s, (110, 115, 130), (kx - 9, ky - 18, 18, 4))
            pygame.draw.circle(s, WHITE, (kx - 3, ky - 13), 3)
            pygame.draw.circle(s, WHITE, (kx + 3, ky - 13), 3)
            pygame.draw.circle(s, (40, 80, 160), (kx - 3, ky - 13), 2)
            pygame.draw.circle(s, (40, 80, 160), (kx + 3, ky - 13), 2)
            txt = self.font_md.render("Princess Lyra is freed!", True, PINK)
            txt.set_alpha(min(255, int((st - 1) * 200)))
            s.blit(txt, (SW // 2 - txt.get_width() // 2, 80))

        elif self.ending_scene == 2:
            bright = clamp(st * 7, 0, 40)
            s.fill((bright, max(0, bright - 3), min(255, bright + 10)))
            cx, cy = SW // 2, SH // 2
            # Walking together scene
            walk = min(st, 4)
            kx = int(SW // 2 - 180 + walk * 80)
            ky = cy + 20
            ppx2 = kx + 35
            bob = int(3 * math.sin(st * 5))
            # Knight walking
            leg_off = int(5 * math.sin(st * 8))
            pygame.draw.rect(s, (80, 80, 90), (kx - 4 + leg_off, ky + 10 + bob, 3, 10))
            pygame.draw.rect(s, (80, 80, 90), (kx + 1 - leg_off, ky + 10 + bob, 3, 10))
            pygame.draw.rect(s, (100, 105, 120), (kx - 8, ky - 5 + bob, 16, 15))
            pygame.draw.circle(s, SKIN, (kx, ky - 12 + bob), 9)
            pygame.draw.line(s, SILVER, (kx + 8, ky + bob), (kx + 12, ky - 15 + bob), 2)
            # Princess walking
            pygame.draw.polygon(s, PINK, [(ppx2 - 6, ky + bob), (ppx2 + 6, ky + bob),
                                          (ppx2 + 14, ky + 22 + bob), (ppx2 - 14, ky + 22 + bob)])
            pygame.draw.circle(s, SKIN, (ppx2, ky - 12 + bob), 10)
            pygame.draw.polygon(s, HAIR_BLONDE, [(ppx2 - 8, ky - 5 + bob), (ppx2 + 8, ky - 5 + bob),
                                                  (ppx2 + 6, ky + 15 + bob), (ppx2 - 6, ky + 15 + bob)])
            # Hearts floating
            if st > 2:
                for i in range(5):
                    hx = kx + 15
                    hy = ky - 40 - int((st - 2 + i * 0.4) * 15) % 60
                    pygame.draw.circle(s, (255, 80, 80), (hx - 3, hy), 4)
                    pygame.draw.circle(s, (255, 80, 80), (hx + 3, hy), 4)
                    pygame.draw.polygon(s, (255, 80, 80), [(hx - 6, hy + 2), (hx, hy + 8), (hx + 6, hy + 2)])
            txt = self.font_md.render("Together they escape the dungeon...", True, GOLD)
            txt.set_alpha(min(255, int((st - 1.5) * 200)))
            s.blit(txt, (SW // 2 - txt.get_width() // 2, 80))
            if st > 3:
                txt2 = self.font_sm.render("The shadows recede as dawn breaks.", True, SILVER)
                txt2.set_alpha(min(255, int((st - 3.5) * 200)))
                s.blit(txt2, (SW // 2 - txt2.get_width() // 2, 130))

        elif self.ending_scene == 3:
            # Castle scene restored
            p = min(1, st / 4)
            for y in range(0, SH, 3):
                r = clamp(40 + (SH - y) * 0.1 * p + 60 * p, 0, 140)
                g = clamp(30 + (SH - y) * 0.08 * p + 50 * p, 0, 110)
                b = clamp(60 + (SH - y) * 0.12 * p + 40 * p, 0, 160)
                pygame.draw.line(s, (r, g, b), (0, y), (SW, y))
            cx, cy = SW // 2, SH // 2 - 50
            bf = min(1, st / 3)
            cb = int(60 + 50 * bf)
            # Castle
            pygame.draw.rect(s, (cb, max(0, cb - 10), min(255, cb + 15)), (cx - 120, cy, 240, 160))
            pygame.draw.rect(s, (max(0, cb - 5), max(0, cb - 15), min(255, cb + 10)), (cx - 130, cy - 60, 40, 220))
            pygame.draw.rect(s, (max(0, cb - 5), max(0, cb - 15), min(255, cb + 10)), (cx + 90, cy - 60, 40, 220))
            pygame.draw.polygon(s, (min(255, cb + 20), min(255, cb + 10), min(255, cb + 30)),
                                [(cx - 35, cy - 100), (cx, cy - 160), (cx + 35, cy - 100)])
            # Light beacon
            cp = clamp(200 + 55 * math.sin(st * 3))
            pygame.draw.circle(s, (cp, cp, min(255, cp + 30)), (cx, cy - 180), 18)
            pygame.draw.circle(s, WHITE, (cx, cy - 180), 10)
            # Windows (warm light)
            wg = clamp(200 + 40 * math.sin(st * 2))
            for wx, wy in [(cx - 60, cy + 40), (cx + 40, cy + 40), (cx - 60, cy + 80), (cx + 40, cy + 80)]:
                pygame.draw.rect(s, (wg, max(0, wg - 30), 0), (wx, wy, 20, 25))
            # Ground with flowers
            gc = max(0, int(40 + 30 * bf))
            pygame.draw.rect(s, (gc, min(255, gc + 15), max(0, gc - 5)), (0, SH - 40, SW, 40))
            if bf > 0.5:
                for fx in range(20, SW, 30):
                    fc = random.choice([(255, 100, 100), (255, 200, 50), (200, 100, 255), (100, 200, 255)])
                    pygame.draw.circle(s, fc, (fx, SH - 35 + random.randint(-3, 3)), 3)
            txt = self.font_md.render("Peace returns to Eldrath.", True, GOLD)
            txt.set_alpha(min(255, int((st - 1) * 180)))
            s.blit(txt, (SW // 2 - txt.get_width() // 2, SH - 120))
            if st > 3:
                txt2 = self.font_sm.render("The kingdom celebrates their hero.", True, SILVER)
                txt2.set_alpha(min(255, int((st - 3) * 180)))
                s.blit(txt2, (SW // 2 - txt2.get_width() // 2, SH - 80))

        elif self.ending_scene == 4:
            s.fill((5, 3, 10))
            for i in range(100):
                sx2 = (i * 137 + 50) % SW
                sy2 = (i * 89 + 20) % SH
                bright = clamp(80 + 60 * math.sin(st * 1.5 + i * 0.5))
                pygame.draw.circle(s, (bright, bright, max(0, bright - 10)), (sx2, sy2), 1 + (i % 3 == 0))
            txt = self.font_big.render("THANK YOU FOR PLAYING!", True, GOLD)
            txt.set_alpha(min(255, int(st * 150)))
            s.blit(txt, (SW // 2 - txt.get_width() // 2, SH // 4 - 20))
            txt2 = self.font_sub.render("DUNGEON OF SHADOWS", True, PURPLE)
            txt2.set_alpha(min(255, int((st - 1) * 200)))
            s.blit(txt2, (SW // 2 - txt2.get_width() // 2, SH // 4 + 40))
            if st > 2 and self.player:
                p = self.player
                stats = [
                    (f"Level Reached: {p.level}", GOLD),
                    (f"Enemies Slain: {self.kills_total}", RED),
                    (f"Total Damage: {p.total_dmg}", ORANGE),
                    (f"Coins Collected: {p.coins}", YELLOW),
                    (f"Floors Cleared: 5", PURPLE),
                    (f"Time: {int(self.game_time) // 60}m {int(self.game_time) % 60}s", GRAY),
                ]
                for i, (line, col) in enumerate(stats):
                    stxt = self.font_sm.render(line, True, col)
                    a = min(255, int((st - 2 - i * 0.3) * 200))
                    if a > 0:
                        stxt.set_alpha(a)
                        s.blit(stxt, (SW // 2 - stxt.get_width() // 2, SH // 2 - 20 + i * 32))
            if st > 5:
                ret = self.font_md.render("[ENTER] Return to Menu", True, WHITE)
                ret.set_alpha(clamp(100 + 155 * abs(math.sin(st * 2))))
                s.blit(ret, (SW // 2 - ret.get_width() // 2, SH - 70))

        self.screen.blit(s, (0, 0))
        if self.ending_scene < 4:
            pulse = clamp(100 + 155 * abs(math.sin(self.ending_timer * 2)))
            enter = self.font_xs.render("[ENTER/SPACE] Continue...", True, (pulse, pulse, min(255, pulse + 20)))
            self.screen.blit(enter, (SW // 2 - enter.get_width() // 2, SH - 30))
        for i in range(5):
            col = GOLD if i <= self.ending_scene else DARK_GRAY
            pygame.draw.circle(self.screen, col, (SW // 2 - 40 + i * 20, SH - 55), 4)

    def draw_map_overview(self):
        self.screen.fill(BG)
        title = self.font_md.render(f"FLOOR {self.floor} / 5", True, PURPLE)
        self.screen.blit(title, (SW // 2 - title.get_width() // 2, 25))

        floor_names = ["The Dark Entrance", "The Forgotten Depths", "Shadow Lord's Domain", "The Frozen Abyss", "Demon King's Throne"]
        fname = self.font_sm.render(floor_names[min(self.floor - 1, 4)], True, GOLD)
        self.screen.blit(fname, (SW // 2 - fname.get_width() // 2, 55))

        mx, my = 80, 90
        ms = min((SW - 160) // self.dungeon.W, (SH - 220) // self.dungeon.H)
        for gy in range(self.dungeon.H):
            for gx in range(self.dungeon.W):
                t = self.dungeon.tiles[gy][gx]
                if t not in WALL_TYPES:
                    col = (60, 55, 75)
                    if t == FLOOR_LAVA:
                        col = (80, 40, 20)
                    elif t == FLOOR_WATER:
                        col = (30, 40, 70)
                    elif t == FLOOR_ICE:
                        col = (80, 110, 140)
                    elif t == FLOOR_POISON:
                        col = (40, 70, 25)
                    pygame.draw.rect(self.screen, col, (mx + gx * ms, my + gy * ms, ms, ms))

        px2, py2 = int(self.player.x // TILE), int(self.player.y // TILE)
        pygame.draw.rect(self.screen, GREEN, (mx + px2 * ms, my + py2 * ms, ms + 1, ms + 1))

        for i in range(5):
            x = SW // 2 - 110 + i * 50
            y = SH - 70
            col = PURPLE if i < self.floor else DARK_GRAY
            pygame.draw.rect(self.screen, col, (x, y, 35, 25), border_radius=4)
            if i < self.floor:
                pygame.draw.rect(self.screen, (min(255, col[0] + 30), min(255, col[1] + 20), min(255, col[2] + 30)),
                                 (x, y, 35, 25), 2, border_radius=4)
            ft = self.font_xs.render(str(i + 1), True, WHITE if i < self.floor else GRAY)
            self.screen.blit(ft, (x + 12, y + 4))

        pulse = clamp(100 + 155 * abs(math.sin(self.story_timer * 2)))
        enter = self.font_md.render("[ENTER] Enter Dungeon", True, (pulse, pulse, min(255, pulse + 20)))
        self.screen.blit(enter, (SW // 2 - enter.get_width() // 2, SH - 30))

    def draw_dead(self):
        self.screen.fill((15, 5, 5))
        # Blood drip effect
        for i in range(20):
            dx2 = (i * 53) % SW
            drip_h = int(30 + 20 * math.sin(self.menu_anim + i))
            pygame.draw.line(self.screen, (60, 10, 10), (dx2, 0), (dx2, drip_h), 2)

        title = self.font_big.render("YOU HAVE FALLEN", True, RED)
        self.screen.blit(title, (SW // 2 - title.get_width() // 2, SH // 4))
        sub = self.font_md.render("The shadows consume you...", True, DARK_RED)
        self.screen.blit(sub, (SW // 2 - sub.get_width() // 2, SH // 4 + 60))

        # Skull
        skull_x, skull_y = SW // 2, SH // 2 + 20
        pygame.draw.circle(self.screen, BONE, (skull_x, skull_y), 25)
        pygame.draw.rect(self.screen, BONE, (skull_x - 15, skull_y + 15, 30, 15))
        pygame.draw.circle(self.screen, (15, 5, 5), (skull_x - 8, skull_y - 3), 7)
        pygame.draw.circle(self.screen, (15, 5, 5), (skull_x + 8, skull_y - 3), 7)
        pygame.draw.polygon(self.screen, (15, 5, 5), [(skull_x - 3, skull_y + 8), (skull_x + 3, skull_y + 8), (skull_x, skull_y + 13)])
        for jx in range(-10, 11, 5):
            pygame.draw.line(self.screen, (15, 5, 5), (skull_x + jx, skull_y + 22), (skull_x + jx, skull_y + 28), 1)

        if self.player:
            stats = [
                (f"Level: {self.player.level}", GOLD),
                (f"Floor: {self.floor}", PURPLE),
                (f"Kills: {self.kills_total}", RED),
                (f"Coins: {self.player.coins}", YELLOW),
                (f"Time: {int(self.game_time) // 60}m {int(self.game_time) % 60}s", GRAY),
            ]
            for i, (line, col) in enumerate(stats):
                st = self.font_sm.render(line, True, col)
                self.screen.blit(st, (SW // 2 - st.get_width() // 2, SH // 2 + 70 + i * 28))

        pulse = clamp(100 + 155 * abs(math.sin(self.menu_anim * 2)))
        ret = self.font_md.render("[ENTER] Return to Menu", True, (pulse, max(0, pulse - 50), max(0, pulse - 50)))
        self.screen.blit(ret, (SW // 2 - ret.get_width() // 2, SH - 70))
    def draw_boss_intro(self):
        overlay = pygame.Surface((SW, SH), pygame.SRCALPHA)
        t = self.boss_intro_timer
        overlay.fill((0, 0, 0, min(200, int(t * 300))))
        self.screen.blit(overlay, (0, 0))
        if t > 0.5:
            boss_name = self.boss_intro_name or "BOSS"
            txt = self.font_big.render(boss_name, True, RED)
            txt.set_alpha(min(255, int((t - 0.5) * 300)))
            self.screen.blit(txt, (SW // 2 - txt.get_width() // 2, SH // 2 - 40))
        if t > 1.2:
            sub = self.font_md.render("Prepare yourself!", True, GOLD)
            sub.set_alpha(min(255, int((t - 1.2) * 300)))
            self.screen.blit(sub, (SW // 2 - sub.get_width() // 2, SH // 2 + 30))
        if t > 2.5:
            enter = self.font_sm.render("[ENTER] Fight!", True, WHITE)
            enter.set_alpha(clamp(100 + 155 * abs(math.sin(t * 3))))
            self.screen.blit(enter, (SW // 2 - enter.get_width() // 2, SH // 2 + 80))

    def draw_shop_overlay(self):
        overlay = pygame.Surface((SW, SH), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        self.screen.blit(overlay, (0, 0))
        title = self.font_big.render("MERCHANT SHOP", True, GOLD)
        self.screen.blit(title, (SW // 2 - title.get_width() // 2, 60))
        for i, item in enumerate(self.shop_items):
            col = item.get("color", WHITE)
            affordable = self.player.coins >= item["cost"]
            text_col = col if affordable else GRAY
            line = self.font_md.render(
                f"[{i+1}]  {item['name']}  —  {item['cost']} coins", True, text_col)
            self.screen.blit(line, (SW // 2 - line.get_width() // 2, 160 + i * 50))
        coins_txt = self.font_sm.render(
            f"Your Coins: {self.player.coins}", True, YELLOW)
        self.screen.blit(coins_txt, (SW // 2 - coins_txt.get_width() // 2, SH - 100))
        esc_txt = self.font_sm.render("[ESC] Leave Shop", True, GRAY)
        self.screen.blit(esc_txt, (SW // 2 - esc_txt.get_width() // 2, SH - 60))
           
game = Game()
game.run()
