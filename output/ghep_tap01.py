# Ghép Tập 01 từ các clip trong docx/tham_chieu/tap01_clips
import subprocess, pathlib, tempfile, imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont
F = imageio_ffmpeg.get_ffmpeg_exe()
OUT = pathlib.Path(__file__).resolve().parent
SRC = OUT.parent / "docx/tham_chieu/tap01_clips"
FADE = 0.12
# (hình, tiếng, từ giây, đến giây)
SHOTS = [("s0a","s0a",0.5,2.5),("s0b","s0b",0.8,5.3),("s1","s1",0.8,4.4),("s2","s2",0.9,4.5),
         ("s3","s3",1.2,4.6),("s4","s4",0.0,5.166),("s5","s5",0.4,4.0),("s6","s6",0.9,3.5),
         ("s7","s7",0.7,3.7),("s8","s8",0.2,4.0),("s8b","s8b",0.5,3.7),("s9b","s9b",0.9,4.4),
         ("s11","s11audio",0.5,7.6)]

# chữ tiêu đề và hook 2 giây đầu
card = Image.new("RGBA", (720, 1280), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
def line(text, y, size, color):
    font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", size)
    d.text((360, y), text, font=font, fill=color, anchor="mm", stroke_width=5, stroke_fill="black")
line("TẬP 1", 130, 60, "white")
line("Gái Lạng Sơn có gia phả", 200, 46, "white")
line("Chó Lạng Sơn về Bắc Ninh", 300, 50, "#ffe14d")
tmp = pathlib.Path(tempfile.mkdtemp()); card.save(tmp / "card.png")

args, fc = [F, "-y", "-v", "error"], []
for i, (v, a, s, e) in enumerate(SHOTS):
    may = v == "s4"  # cảnh 4 đã ghép mây và cúp sẵn (may_canh4.py)
    args += ["-i", str(OUT / "canh4_may.mp4" if may else SRC / f"{v}.mp4"), "-i", str(OUT / "canh4_may.mp4" if may else SRC / f"{a}.mp4")]
    cup = "" if may else "crop=324:576:18:0,"
    # cúp 10% (bỏ dấu ở góc dưới phải) rồi phóng lên 720x1280
    fc.append(f"[{2*i}:v]trim={s}:{e},setpts=PTS-STARTPTS,{cup}scale=720:1280:flags=lanczos,fps=24,format=yuv420p,settb=AVTB[v{i}]")
    fc.append(f"[{2*i+1}:a]atrim={s}:{e},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{e-s}[a{i}]")
args += ["-i", str(tmp / "card.png")]
v, a, total = "v0", "a0", SHOTS[0][3] - SHOTS[0][2]
for i in range(1, len(SHOTS)):
    fc.append(f"[{v}][v{i}]xfade=transition=fade:duration={FADE}:offset={total-FADE:.3f}[x{i}]")
    fc.append(f"[{a}][a{i}]acrossfade=d={FADE}[y{i}]")
    v, a = f"x{i}", f"y{i}"
    total += SHOTS[i][3] - SHOTS[i][2] - FADE
fc.append(f"[{v}][{2*len(SHOTS)}:v]overlay=enable='lt(t,2.0)'[vout]")
fc.append(f"[{a}]loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[aout]")
args += ["-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "[aout]", "-c:v", "libx264",
         "-crf", "19", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(OUT / "Tap01_v2.mp4")]
subprocess.run(args, check=True)
print(f"xong, {total:.1f}s")
