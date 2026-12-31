# Cảnh 4 với bóng mây hồi ức về Gè mẹ -> canh4_may.mp4
import subprocess, pathlib, wave, tempfile, numpy as np, imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFilter
F = imageio_ffmpeg.get_ffmpeg_exe()
OUT = pathlib.Path(__file__).resolve().parent
REF = OUT.parent / "docx/tham_chieu"
SRC = REF / "tap01_clips/s4.mp4"
S, E, FPS, W, H = 0.5, 5.7, 24, 720, 1280
T = E - S

def cloud(photo, box):
    cw, ch, k = 660, 480, 3
    mask = Image.new("L", (cw*k, ch*k), 0); d = ImageDraw.Draw(mask)
    def ell(x, y, rx, ry): d.ellipse([(x-rx)*k, (y-ry)*k, (x+rx)*k, (y+ry)*k], fill=255)
    ell(330, 240, 250, 180)
    for i in range(12):  # viền lượn như đám mây
        a = 2*np.pi*i/12
        ell(330+232*np.cos(a), 240+160*np.sin(a), 82, 72)
    mask = mask.resize((cw, ch), Image.LANCZOS)
    im = Image.open(REF / "ge_me" / photo).convert("RGB").crop(box)
    r = max(cw/im.width, ch/im.height)
    im = im.resize((round(im.width*r), round(im.height*r)), Image.LANCZOS)
    im = im.crop(((im.width-cw)//2, (im.height-ch)//2, (im.width-cw)//2+cw, (im.height-ch)//2+ch))
    pad = 30
    big = Image.new("L", (cw+2*pad, ch+2*pad), 0); big.paste(mask, (pad, pad))
    edge = big.filter(ImageFilter.MaxFilter(25))
    out = Image.new("RGBA", big.size, (0, 0, 0, 0))
    out.paste((0, 0, 0, 90), (0, 0), edge.filter(ImageFilter.GaussianBlur(10)))  # bóng đổ
    out.paste((255, 255, 255, 255), (0, 0), edge)
    pic = Image.new("RGB", big.size); pic.paste(im, (pad, pad))
    out.paste(pic, (0, 0), big.filter(ImageFilter.GaussianBlur(5)))
    return out

H1 = cloud("ge_dep.jpg", (90, 20, 830, 620))
H2 = cloud("ge_ngu.jpg", (0, 330, 670, 1100))

def put(base, img, cx, cy, scale=1.0, alpha=1.0):
    if scale <= 0 or alpha <= 0: return
    im = img.resize((max(1, int(img.width*scale)), max(1, int(img.height*scale))), Image.LANCZOS)
    if alpha < 1: im.putalpha(im.getchannel("A").point(lambda v: int(v*alpha)))
    base.alpha_composite(im, (int(cx-im.width/2), int(cy-im.height/2)))

def bubble(r):
    im = Image.new("RGBA", (2*r+8, 2*r+8), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse([4, 4, 2*r+4, 2*r+4], fill="white", outline=(150, 150, 150, 255), width=2)
    return im

clamp = lambda v: min(1.0, max(0.0, v))
raw = subprocess.run([F, "-v", "error", "-ss", str(S), "-t", str(T), "-i", str(SRC), "-vf",
    f"crop=324:576:18:0,scale={W}:{H}:flags=lanczos,fps={FPS}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
    capture_output=True, check=True).stdout
n = len(raw)//(W*H*3)

# tiếng: ting, ngáy, bụp
R = 48000; fx = np.zeros(int(T*R))
def add(at, sig):
    i = int(at*R); sig = sig[:len(fx)-i]; fx[i:i+len(sig)] += sig
t = np.arange(int(.6*R))/R
add(2.2, .25*np.sin(2*np.pi*1568*t)*np.exp(-6*t))
t = np.arange(int(.75*R))/R
noise = np.convolve(np.random.default_rng(1).standard_normal(len(t)), np.ones(120)/120, "same")
add(3.6, 2.2*noise*(0.5+0.5*np.sin(2*np.pi*28*t))*np.sin(np.pi*t/.75))
t = np.arange(int(.25*R))/R
add(4.5, .8*np.sin(2*np.pi*(180*t-280*t*t))*np.exp(-14*t))
tmp = pathlib.Path(tempfile.mkdtemp())
with wave.open(str(tmp/"fx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(R)
    w.writeframes((np.clip(fx, -1, 1)*32767).astype("<i2").tobytes())

enc = subprocess.Popen([F, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
    "-i", "-", "-ss", str(S), "-t", str(T), "-i", str(SRC), "-i", str(tmp/"fx.wav"),
    "-filter_complex", "[1:a]aresample=48000,aformat=channel_layouts=stereo[a];[2:a]aformat=channel_layouts=stereo[b];[a][b]amix=inputs=2:duration=first:normalize=0[out]",
    "-map", "0:v", "-map", "[out]", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
    str(OUT/"canh4_may.mp4")], stdin=subprocess.PIPE)
for i in range(n):
    s = i/FPS
    fr = Image.frombytes("RGB", (W, H), raw[i*W*H*3:(i+1)*W*H*3]).convert("RGBA")
    if s >= 4.5:  # mây vỡ, phóng nhanh vào mặt Vèng
        z = 1 + .4*clamp((s-4.5)/.2)
        cw, ch = W/z, H/z
        x = min(W-cw, max(0, 390-cw/2)); y = min(H-ch, max(0, 730-ch/2))
        fr = fr.resize((W, H), Image.LANCZOS, box=(x, y, x+cw, y+ch))
    for at, r, x, y in ((1.8, 14, 500, 645), (1.95, 22, 540, 590), (2.1, 32, 525, 525)):
        if at <= s < 4.5: put(fr, bubble(r), x, y + 3*np.sin(6*s))
    if 2.2 <= s < 4.65:
        p = clamp((s-2.2)/.35); grow = p + .12*np.sin(np.pi*p)  # nảy nhẹ
        pop = clamp((s-4.5)/.15)
        cy = 285 + 6*np.sin(2.5*s); fade2 = clamp((s-3.5)/.35)
        put(fr, H1, 360, cy, grow*(1+.35*pop), 1-pop)
        if fade2: put(fr, H2, 360, cy, grow*(1+.35*pop), fade2*(1-pop))
    enc.stdin.write(fr.convert("RGB").tobytes())
enc.stdin.close(); assert enc.wait() == 0
print("xong", n/FPS)
