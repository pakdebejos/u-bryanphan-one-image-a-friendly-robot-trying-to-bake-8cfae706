import math, os, random, struct, zlib
W = H = 1024
def lerp(a, b, t): return tuple(int(a[i] + (b[i]-a[i])*t) for i in range(3))
class C:
    def __init__(self): self.buf = bytearray(W*H*3)
    def px(self, x, y, c, a=1.0):
        if 0 <= x < W and 0 <= y < H:
            i = (y*W+x)*3
            if a >= 1: self.buf[i:i+3] = bytes(c)
            else:
                for k in range(3): self.buf[i+k] = int(self.buf[i+k]*(1-a)+c[k]*a)
    def hline(self, x0, x1, y, c, a=1.0):
        x0 = max(0, int(x0)); x1 = min(W-1, int(x1)); y = int(y)
        if x1 < x0 or not (0 <= y < H): return
        if a >= 1:
            i = (y*W+x0)*3; self.buf[i:i+(x1-x0+1)*3] = bytes(c)*(x1-x0+1)
        else:
            for x in range(x0, x1+1): self.px(x, y, c, a)
    def vgrad(self, y0, y1, top, bot):
        for y in range(y0, y1+1): self.hline(0, W-1, y, lerp(top, bot, (y-y0)/max(1, y1-y0)))
    def rect(self, x0, y0, x1, y1, c, a=1.0):
        for y in range(int(y0), int(y1)+1): self.hline(x0, x1, y, c, a)
    def ellipse(self, cx, cy, rx, ry, c, a=1.0):
        for y in range(int(cy-ry), int(cy+ry)+1):
            t = (y-cy)/ry
            if abs(t) > 1: continue
            dx = rx*math.sqrt(1-t*t); self.hline(cx-dx, cx+dx, y, c, a)
    def rellipse(self, cx, cy, rx, ry, ang, c, a=1.0):
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        R = int(max(rx, ry))+2
        for y in range(int(cy-R), int(cy+R)+1):
            for x in range(int(cx-R), int(cx+R)+1):
                dx, dy = x-cx, y-cy
                u = (dx*ca+dy*sa)/rx; v = (-dx*sa+dy*ca)/ry
                if u*u+v*v <= 1.0: self.px(x, y, c, a)
    def rrect(self, x0, y0, x1, y1, r, c, a=1.0):
        self.rect(x0+r, y0, x1-r, y1, c, a); self.rect(x0, y0+r, x1, y1-r, c, a)
        for cx, cy in ((x0+r,y0+r),(x1-r,y0+r),(x0+r,y1-r),(x1-r,y1-r)):
            self.ellipse(cx, cy, r, r, c, a)
    def line(self, x0, y0, x1, y1, w, c, a=1.0):
        n = int(max(abs(x1-x0), abs(y1-y0)))+1
        for i in range(n+1):
            t = i/n; self.ellipse(x0+(x1-x0)*t, y0+(y1-y0)*t, w, w, c, a)
    def save(self, path):
        raw = b"".join(b"\x00"+bytes(self.buf[y*W*3:(y+1)*W*3]) for y in range(H))
        def chunk(t, d):
            return struct.pack(">I", len(d))+t+d+struct.pack(">I", zlib.crc32(t+d) & 0xffffffff)
        png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
               + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
        with open(path, "wb") as f: f.write(png)
        return len(png)

PAL = {'wall_top': (255, 232, 205), 'wall_bot': (250, 205, 160), 'window': (150, 96, 64), 'sky': (190, 225, 245), 'sun': (255, 205, 80), 'shelf': (150, 96, 64), 'ink': (90, 60, 45), 'pan': (105, 115, 130), 'pan_in': (70, 80, 95), 'counter': (170, 110, 72), 'counter_top': (205, 145, 95), 'sack': (215, 190, 150), 'sack_in': (245, 235, 215), 'flour': (255, 252, 245), 'metal': (205, 220, 228), 'metal_dark': (130, 150, 165), 'accent': (235, 105, 80), 'belly': (250, 244, 230), 'heart': (235, 105, 80), 'tray': (150, 160, 172), 'tray_in': (185, 195, 205), 'crust': (190, 120, 55), 'crust_hi': (225, 165, 90), 'score': (250, 225, 180), 'screen': (38, 52, 66), 'eye': (140, 235, 220), 'blush': (255, 150, 140), 'shade': (210, 195, 175)}
c = C()
c.vgrad(0, 1023, PAL["wall_top"], PAL["wall_bot"])
# window with morning light, shelf, hanging pans
c.rrect(70, 80, 330, 380, 24, PAL["window"])
c.rrect(92, 102, 308, 358, 16, PAL["sky"])
c.ellipse(250, 170, 42, 42, PAL["sun"])
c.rect(192, 102, 208, 358, PAL["window"]); c.rect(92, 222, 308, 238, PAL["window"])
c.rect(660, 150, 970, 172, PAL["shelf"])
for i, x in enumerate((700, 790, 880)):
    c.line(x, 172, x, 205, 5, PAL["ink"])
    c.ellipse(x, 245, 38, 40, PAL["pan"])
    c.ellipse(x, 245, 26, 28, PAL["pan_in"])
# counter
c.rect(0, 800, 1023, 1023, PAL["counter"])
c.rect(0, 800, 1023, 826, PAL["counter_top"])
# flour sack tipped over, flour piles
c.rellipse(180, 845, 105, 62, -18, PAL["sack"])
c.rellipse(180, 830, 88, 46, -18, PAL["sack_in"])
c.ellipse(300, 885, 120, 26, PAL["flour"])
c.ellipse(760, 895, 150, 28, PAL["flour"], 0.9)
c.ellipse(512, 905, 210, 30, PAL["flour"], 0.85)
# robot shadow
c.ellipse(512, 905, 230, 34, (0,0,0), 0.18)
# legs / feet
c.rrect(440, 760, 492, 880, 20, PAL["metal_dark"])
c.rrect(532, 760, 584, 880, 20, PAL["metal_dark"])
c.rrect(415, 868, 505, 905, 16, PAL["accent"])
c.rrect(519, 868, 609, 905, 16, PAL["accent"])
# body
c.rrect(392, 520, 632, 790, 70, PAL["metal"])
c.rrect(392, 520, 632, 790, 70, PAL["flour"], 0.16)
c.rrect(452, 600, 572, 712, 28, PAL["belly"])
c.ellipse(512, 640, 26, 26, PAL["heart"])
c.line(512, 622, 512, 658, 7, PAL["belly"])
for i, x in enumerate((478, 512, 546)):
    c.ellipse(x, 690, 11, 11, PAL["accent"] if i != 1 else PAL["sun"])
# arms forward holding tray at chest height, proud serving pose
c.line(405, 600, 295, 625, 30, PAL["metal"])
c.line(619, 600, 729, 625, 30, PAL["metal"])
# head drawn before tray so the loaf sits in front of the body
# head
c.rrect(402, 235, 622, 520, 85, PAL["metal"])
c.rrect(402, 235, 622, 520, 85, PAL["flour"], 0.14)
c.line(512, 235, 512, 168, 9, PAL["metal_dark"])
c.ellipse(512, 152, 24, 24, PAL["accent"])
c.ellipse(512, 152, 11, 11, PAL["sun"])
c.rrect(372, 330, 408, 425, 16, PAL["accent"])
c.rrect(616, 330, 652, 425, 16, PAL["accent"])
# face screen, proud happy eyes looking up at loaf
c.rrect(438, 290, 586, 468, 55, PAL["screen"])
c.ellipse(482, 362, 17, 24, PAL["eye"])
c.ellipse(542, 362, 17, 24, PAL["eye"])
c.ellipse(487, 352, 6, 8, (255,255,255))
c.ellipse(547, 352, 6, 8, (255,255,255))
for i in range(41):  # smile arc
    t = i/40; ang = math.radians(20+140*t)
    c.ellipse(512+44*math.cos(ang), 398+30*math.sin(ang), 6, 6, PAL["eye"])
c.ellipse(455, 408, 20, 12, PAL["blush"], 0.75)
c.ellipse(569, 408, 20, 12, PAL["blush"], 0.75)
# chef hat, flour-dusted, tilted
c.rellipse(512, 232, 118, 34, -7, PAL["flour"])
c.ellipse(448, 190, 58, 52, PAL["flour"])
c.ellipse(512, 168, 66, 60, PAL["flour"])
c.ellipse(576, 192, 56, 50, PAL["flour"])
c.ellipse(448, 190, 58, 52, PAL["shade"], 0.25)
# tray + hilariously lopsided loaf in front of chest
c.rellipse(512, 625, 270, 34, -3, PAL["tray"])
c.rellipse(512, 618, 250, 26, -3, PAL["tray_in"])
c.rellipse(440, 530, 165, 92, -3-4, PAL["crust"])
c.rellipse(625, 568, 100, 56, -3+14, PAL["crust"])
c.rellipse(435, 512, 142, 70, -3-4, PAL["crust_hi"])
c.rellipse(620, 555, 80, 40, -3+14, PAL["crust_hi"])
for dx, dy in ((-90,-30),(-28,-48),(36,-42)):
    c.line(440+dx, 520+dy, 485+dx, 494+dy, 9, PAL["score"])
c.ellipse(700, 600, 20, 13, PAL["crust"])
c.ellipse(295, 618, 34, 30, PAL["metal_dark"])
c.ellipse(729, 618, 34, 30, PAL["metal_dark"])
# flour dust everywhere: head, shoulders, air
rng = random.Random(7)
for _ in range(420):
    x = rng.gauss(512, 230); y = rng.gauss(430, 260)
    r = rng.uniform(2, 7)
    c.ellipse(x, y, r, r*0.7, PAL["flour"], rng.uniform(0.35, 0.95))
for _ in range(90):
    c.ellipse(rng.uniform(60, 964), rng.uniform(60, 780), rng.uniform(1.5, 4), 2, PAL["flour"], 0.5)
# paw prints in flour on counter
for x, y in ((350, 940), (430, 962), (610, 955), (690, 935)):
    c.ellipse(x, y, 20, 12, PAL["shade"], 0.35)
os.makedirs("/output", exist_ok=True)
print(c.save("/output/entry.png"))
