"""Render the Conjuntos capsules using the palette and examples of the simulator.

Run from any directory with Node.js, Pillow, NumPy and FFmpeg (or imageio-ffmpeg).
Pass a capsule number (1–4) to render just that capsule.
"""
import json
import math
from functools import lru_cache
from itertools import chain
import os
from pathlib import Path
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
SIMULATOR = HERE.parent / "simulador_1_2_conjuntos_venn.html"
WIDTH, HEIGHT, FPS = 1280, 720, 30
VERSION = "v2.0"
AUTHOR = "@ Desarrollado por: Uriel Andrade & Leidy Saraguro • Ing. en Software ESPE • Proyecto CE-GP-0037-2025"
BG, PANEL, TEXT, MUTED = "#070b14", "#101a2b", "#f1f5ff", "#afc1da"
COLORS = ("#38bdf8", "#fbbf24", "#a78bfa")
OK = "#34d399"
FONT_DIR = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"


@lru_cache(maxsize=None)
def font(size, name="segoeui"):
    path = FONT_DIR / ("cambria.ttc" if name == "cambria" else f"{name}.ttf")
    fallback = {"cambriai": "DejaVuSerif-Italic.ttf", "cambria": "DejaVuSerif.ttf", "segoeuib": "DejaVuSans-Bold.ttf"}
    return ImageFont.truetype(str(path) if path.exists() else fallback.get(name, "DejaVuSans.ttf"), size)


def text(draw, position, value, size=30, color=TEXT, face="segoeui", anchor="lt"):
    if any(ord(char) in {0x2205, 0x2208, 0x2286, 0x2288, 0x222A, 0x2216} for char in value):
        face = "cambria"
    draw.text(position, value, font=font(size, face), fill=color, anchor=anchor)


def formula(draw, position, value, size=35):
    x, y = position
    for i, char in enumerate(value):
        isolated = (i == 0 or not value[i - 1].isalpha()) and (i == len(value) - 1 or not value[i + 1].isalpha() or ord(value[i + 1]) == 0x1D9C)
        face = "cambriai" if char in "ABCDUx" and isolated else "cambria"
        glyph = font(size, face)
        color = COLORS["ABC".index(char)] if isolated and char in "ABC" else TEXT
        draw.text((x, y), char, fill=color, font=glyph, anchor="ls")
        x += glyph.getlength(char)


def paragraph(draw, xy, value, width, size=28):
    x, y = xy
    line = ""
    for word in value.split():
        candidate = (line + " " + word).strip()
        if font(size).getlength(candidate) > width and line:
            text(draw, (x, y), line, size, MUTED)
            y += size + 8
            line = word
        else:
            line = candidate
    text(draw, (x, y), line, size, MUTED)


def slide(section, title, caption):
    image = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(image)
    for x in range(0, WIDTH, 40):
        draw.line((x, 0, x, 560), fill="#111c2d")
    for y in range(0, 560, 40):
        draw.line((0, y, WIDTH, y), fill="#111c2d")
    text(draw, (48, 32), f"ESPE  ·  CONJUNTOS  ·  {section}  ·  {VERSION}", 23, COLORS[0], "segoeuib")
    text(draw, (48, 77), title, 48, TEXT, "segoeuib")
    draw.rounded_rectangle((45, 567, 1235, 668), 15, fill=PANEL, outline="#304963", width=2)
    paragraph(draw, (66, 585), caption, 1135)
    text(draw, (1232, 702), AUTHOR, 14, MUTED, anchor="rs")
    return image


def arrow(draw, start, end, color=COLORS[0], fraction=1):
    x, y = start
    dx, dy = end[0] - x, end[1] - y
    length = math.hypot(dx, dy)
    tip = (x + dx * fraction, y + dy * fraction)
    ux, uy = dx / length, dy / length
    draw.line((start, tip), fill=color, width=5)
    if length * fraction > 18:
        a = (tip[0] - ux * 16 - uy * 8, tip[1] - uy * 16 + ux * 8)
        b = (tip[0] - ux * 16 + uy * 8, tip[1] - uy * 16 - ux * 8)
        draw.polygon((tip, a, b), fill=color)


def strip(image, values, selected, label, y=234):
    draw = ImageDraw.Draw(image)
    formula(draw, (76, y - 27), label, 35)
    for i, value in enumerate(values):
        x = 76 + i * 138
        color = OK if value in selected else "#526c8b"
        fill = "#154735" if value in selected else PANEL
        draw.rounded_rectangle((x, y, x + 103, y + 83), 15, fill=fill, outline=color, width=3)
        text(draw, (x + 51, y + 42), str(value), 40, TEXT, anchor="mm")
        if value in selected:
            draw.arc((x + 30, y + 19, x + 72, y + 64), 8, 346, fill=OK, width=2)
    if selected:
        index = max(i for i, value in enumerate(values) if value in selected)
        center = 127 + 138 * index
        arrow(draw, (center, y + 119), (center, y + 88), OK)


def statement(image, value, y=475):
    formula(ImageDraw.Draw(image), (76, y), value, 36)


def draw_venn(image, xy, data, count, masks, width=510):
    image.info.setdefault("venn", []).append((xy, data, count, masks, width))
    paint_venn(image, xy, data, count, masks, width, 1)


@lru_cache(maxsize=8)
def venn_atoms(width, circles):
    scale = width / 500
    height = round(260 * scale)
    xx, yy = np.meshgrid(np.arange(width) / scale, np.arange(height) / scale)
    atoms = np.zeros((height, width), dtype=np.uint8)
    for i, (x, y, radius) in enumerate(circles):
        atoms |= (((xx - x) ** 2 + (yy - y) ** 2 <= radius ** 2).astype(np.uint8) << i)
    bounds = (xx > 6) & (xx < 494) & (yy > 6) & (yy < 254)
    return atoms, bounds


def paint_venn(image, xy, data, count, masks, width, progress):
    origin_x, origin_y = xy
    geometry = data["geometry"].get(str(count), {"circles": [], "labels": [], "points": [[250, 130]]})
    scale = width / 500
    atoms, bounds = venn_atoms(width, tuple(map(tuple, geometry["circles"])))
    pixels = np.full((*atoms.shape, 3), (10, 19, 34), dtype=np.uint8)
    shade = min(1, max(0, (progress - .65) / .27))
    pixels[np.isin(atoms, masks) & bounds] = (
        int(10 + 11 * shade), int(19 + 98 * shade), int(34 + 51 * shade)
    )
    image.paste(Image.fromarray(pixels), xy)
    draw = ImageDraw.Draw(image)

    def pos(x, y):
        return origin_x + x * scale, origin_y + y * scale

    corners = [(6, 6), (494, 6), (494, 254), (6, 254), (6, 6)]
    for i, (a, b) in enumerate(zip(corners, corners[1:])):
        amount = min(1, max(0, progress * 18 - i))
        if amount:
            endpoint = tuple(start + (end - start) * amount for start, end in zip(a, b))
            draw.line((pos(*a), pos(*endpoint)), fill="#7191b2", width=2)
    if progress >= .18:
        formula(draw, pos(22, 32), "U", 24)
    for i, (x, y, r) in enumerate(geometry["circles"]):
        amount = min(1, max(0, (progress - .19 - i * .13) / .2))
        if amount:
            draw.arc((*pos(x - r, y - r), *pos(x + r, y + r)), -90, -90 + 360 * amount, fill=COLORS[i], width=4)
        if amount >= .5:
            text(draw, pos(*geometry["labels"][i]), "ABC"[i], 24, COLORS[i], "cambriai", "mm")
    if progress >= .63:
        for mask, (x, y) in enumerate(geometry["points"]):
            values = [n for n in data["universe"] if data["memberships"][n - 1] & ((1 << count) - 1) == mask]
            label = " · ".join(map(str, values)) or "·"
            px, py = pos(x, y)
            highlight = mask in masks and progress > .80
            if highlight:
                w = font(18).getlength(label) / 2 + 8
                draw.rounded_rectangle((px-w,py-12,px+w,py+12), 9, fill="#0d3d32", outline=OK, width=2)
            group_color = COLORS[mask.bit_length()-1] if mask in (1,2,4) else TEXT
            text(draw, (px,py), label, 18, OK if highlight else group_color, anchor="mm")
    if masks and width >= 600 and progress >= .81:
        available = [r for r in masks if any(m & ((1 << count)-1) == r for m in data["memberships"])]
        target = (available or masks)[0]
        x,y = geometry["points"][target]
        direction = 1 if x < 250 else -1
        start_x = x - 50 * direction if x > 65 else x + 45
        arrow(draw, pos(start_x, y+44), pos(x,y+17), OK, min(1,(progress-.81)/.19))


def simulator_data():
    script = SIMULATOR.read_text(encoding="utf-8").split("<script>", 1)[1].split("</script>", 1)[0]
    script += """
    const getStage = expr => ({
      label:notation(expr),
      masks:Array.from({length:8},(_,r)=>r).filter(r=>evaluate(expr,r)),
    });
    process.stdout.write(JSON.stringify({
      universe,geometry,memberships:universe.map(x=>signature(x,groups)),
      ops:operations.map(([id,title,formula,description])=>({title,formula,description,...getStage(expressions[id])})),
      laws:laws.map(([family,title,left,right,summary])=>({
        family,title,summary,count:JSON.stringify([left,right]).includes('"C"')?3:JSON.stringify([left,right]).includes('"B"')?2:JSON.stringify([left,right]).includes('"A"')?1:0,
        left:stages(left).map(getStage),right:stages(right).map(getStage)
      }))
    }));
    """
    raw = subprocess.run(["node", "-"], input=script.encode("utf-8"), capture_output=True, check=True)
    return json.loads(raw.stdout)


def notation_frames(data):
    u = range(1, 9)
    image = slide("1.4", "Del universo a un conjunto", "El universo contiene las fichas con las que vamos a trabajar. Selecciona los números pares.")
    strip(image, u, [], "U = {1, 2, 3, 4, 5, 6, 7, 8}")
    statement(image, "A = ∅")
    yield image, 6
    for n in (2,4,6,8):
        image = slide("1.4", "Del universo a un conjunto", "Cada ficha par se añade a A. Por extensión escribimos, entre llaves, las fichas que elegimos.")
        selected = list(range(2,n+1,2))
        strip(image, u, selected, "U = {1, 2, 3, 4, 5, 6, 7, 8}")
        statement(image, "A = {" + ", ".join(map(str,selected)) + "}")
        yield image, 1.5 if n < 8 else 6
    image = slide("1.4", "¿Dónde está cada ficha?", "El rectángulo encierra el universo. El círculo cian contiene las fichas pares de U. El 2 está dentro de A; el 3 queda fuera.")
    draw_venn(image,(66,173),data,1,[1],650)
    formula(ImageDraw.Draw(image),(770,296),"2 \u2208 A",48)
    formula(ImageDraw.Draw(image),(770,388),"3 \u2209 A",48)
    yield image, 8
    image = slide("1.4", "La regla describe el mismo conjunto", "Por comprensión describimos la condición que cumple cada elemento de A. Aquí solo miramos los pares que pertenecen a U.")
    strip(image, u, {2,4,6,8}, "Por extensión: A = {2, 4, 6, 8}")
    statement(image, "Por comprensión: A = {x ∈ U | x es par}")
    yield image, 8
    image = slide("1.4", "Finito e infinito", "Los pares de U son cuatro. Los enteros positivos pares siguen sin fin: siempre puedes sumar 2.")
    strip(image, [2,4,6,8], {2,4,6,8}, "Pares de U")
    strip(image, [2,4,6,8,10,12,14,"…"], set(), "Enteros positivos pares", y=418)
    yield image, 8
    image = slide("1.4", "Todos los subconjuntos", "Para {2, 4}, cada ficha se puede incluir o quedar fuera.")
    statement(image, "D = {2, 4}", 245)
    strip(image, ["∅","{2}","{4}","{2, 4}"], {"∅","{2}","{4}","{2, 4}"}, "Conjunto de partes", y=355)
    statement(image, "𝒫(D) = {∅, {2}, {4}, {2, 4}}", 510)
    yield image, 9


def relation_frames(data):
    cases = [
        ([2,4,6,8],[2,4,6,8],"A = B", "Compara los elementos. Cada ficha de A también está en B y cada ficha de B está en A."),
        ([2,4,6,8],[8,6,4,2],"A = B", "Cambiamos el orden de las fichas en B. Sus elementos siguen siendo los mismos."),
        ([2,4,6,8],[8,6,4],"B ⊆ A", "Quitamos el 2 de B. Cada ficha de B aún aparece en A, así que B está incluido en A."),
        ([2,4,6,8],[8,6,4],"A ⊈ B", "Para probar que A no está incluido en B basta señalar una ficha: 2 pertenece a A y queda fuera de B."),
    ]
    for i,(a,b,result,caption) in enumerate(cases):
        image = slide("1.5", "Igualdad e inclusión", caption)
        strip(image, a, {2} if i==3 else set(a)&set(b), "A", y=208)
        strip(image, b, set(a)&set(b), "B", y=360)
        draw = ImageDraw.Draw(image)
        for value in b:
            x1 = 127 + a.index(value)*138
            x2 = 127 + b.index(value)*138
            arrow(draw, (x1, 298), (x2, 354), COLORS[0])
        if i==3:
            draw.ellipse((76,208,179,290),outline="#fb7185",width=5)
            arrow(draw,(38,330),(80,276),"#fb7185")
        statement(image, result, 518)
        yield image, 7
    image = slide("1.5", "El contraejemplo en Venn", "El 2 queda en la zona cian exclusiva de A. Se necesita una sola ficha de A que quede fuera de B para descartar A como subconjunto de B.")
    relation_data = {**data, "universe": [2,4,6,8], "memberships": [0,1,0,3,0,3,0,3]}
    draw_venn(image,(66,173),relation_data,2,[1],650)
    formula(ImageDraw.Draw(image),(770,290),"2 \u2208 A",45)
    formula(ImageDraw.Draw(image),(770,365),"2 \u2209 B",45)
    formula(ImageDraw.Draw(image),(770,440),"A \u2288 B",45)
    yield image, 8
    image = slide("1.5", "Un elemento y un subconjunto", "El número 2 es un elemento de A. El conjunto que contiene únicamente al 2 es un subconjunto de A.")
    statement(image, "A = {2, 4, 6, 8}", 237)
    statement(image, "2 ∈ A", 348)
    statement(image, "{2} ⊆ A", 459)
    yield image, 9


def operation_frames(data):
    for op in data["ops"]:
        image = slide("1.6", op["title"], "Predice dónde deben quedar las fichas. Fíjate en la operación antes de ver la respuesta.")
        draw_venn(image, (65,168), data, 2, [], 650)
        formula(ImageDraw.Draw(image), (765,305), op["formula"], 47)
        yield image, 4
        image = slide("1.6", op["title"], op["description"])
        masks = [r for r in op["masks"] if r<4]
        draw_venn(image, (65,168), data, 2, masks, 650)
        members = [str(n) for n in data["universe"] if data["memberships"][n-1] & 3 in masks]
        formula(ImageDraw.Draw(image), (760,294), op["formula"]+" =", 45)
        formula(ImageDraw.Draw(image), (760,380), "{"+", ".join(members)+"}", 37)
        yield image, 6


def law_frames(data):
    for law in data["laws"]:
        count = law["count"]
        pairs = [law["left"], law["right"]]
        last = max(map(len,pairs))-1
        for i in range(last+1):
            caption = law["summary"] if i==last else "Observa cómo se forma cada lado. Los paréntesis indican qué operación se resuelve primero."
            image = slide("1.6 · PROPIEDADES", law["family"], caption)
            draw = ImageDraw.Draw(image)
            formula(draw, (48,170), law["title"], 31)
            for x, label, stages in zip((58,654),("Lado izquierdo","Lado derecho"),pairs):
                stage = stages[min(i,len(stages)-1)]
                text(draw, (x, 206), label, 21, MUTED)
                image.info.setdefault("math_motion", []).append((x,263,stage["label"]))
                formula(draw, (x,263), stage["label"], 30)
                draw_venn(image, (x,278), data, count, [r for r in stage["masks"] if r < 1<<count], 512)
            yield image, 5 if i==last else 1.15


def ffmpeg_path():
    executable = shutil.which("ffmpeg")
    if executable:
        return executable
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def closing(number):
    section, action = [
        ("1.4", "Forma el conjunto de los pares y construye sus subconjuntos."),
        ("1.5", "Quita una ficha y localiza el contraejemplo de inclusión."),
        ("1.6", "Elige una operación y sombrea tu respuesta."),
        ("1.6 · PROPIEDADES", "Elige una ley y comprueba si sus dos lados coinciden."),
    ][number-1]
    image = slide(section, "Ahora te toca a ti", "Abre el Simulador 1.2 · Diagramas de Venn interactivos y prueba el ejemplo.")
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((96,210,1184,422),22,fill=PANEL,outline=OK,width=3)
    arrow(draw,(170,280),(297,280),OK)
    text(draw,(316,254),"Prueba en el simulador",40,OK,"segoeuib")
    paragraph(draw,(170,348),action,910,31)
    return image, 7


def render(number, filename, frames):
    command = [
        ffmpeg_path(), "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo",
        "-pixel_format", "rgb24", "-video_size", f"{WIDTH}x{HEIGHT}", "-framerate",
        str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
        "-crf", "22", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(HERE / filename),
    ]
    print(f"{number} · {filename}", flush=True)
    with subprocess.Popen(command, stdin=subprocess.PIPE) as process:
        previous = None
        for image, seconds in chain(frames, [closing(number)]):
            specs = image.info.get("venn", [])
            scene_frames = round(seconds * FPS)
            transitions = min(38, scene_frames // 2) if specs else (9 if previous else 0)
            for i in range(1,transitions+1):
                progress = i / transitions
                if specs:
                    preview = image.copy()
                    for spec in specs:
                        paint_venn(preview, *spec, progress)
                    if image.info.get("math_motion"):
                        draw = ImageDraw.Draw(preview)
                        for x, y, value in image.info["math_motion"]:
                            draw.rectangle((x-4,y-32,x+520,y+2),fill=BG)
                            dx=round((1-progress)**2*32)
                            formula(draw,(x+dx,y),value,30)
                            if 0<dx<22:
                                draw.line((x+dx,y+3,x+dx+48,y+3),fill=OK,width=3)
                else:
                    preview = Image.blend(previous,image,progress)
                process.stdin.write(preview.tobytes())
            frame = image.tobytes()
            for _ in range(round(seconds*FPS)-transitions):
                process.stdin.write(frame)
            previous = image
        process.stdin.close()
        if process.wait():
            raise RuntimeError(f"Falló el renderizado de {filename}")


if __name__ == "__main__":
    data = simulator_data()
    videos = [
        ("conjuntos_1_4_notacion.mp4", lambda: notation_frames(data)),
        ("conjuntos_1_5_relaciones.mp4", lambda: relation_frames(data)),
        ("conjuntos_1_6_operaciones.mp4", lambda: operation_frames(data)),
        ("conjuntos_1_6_propiedades.mp4", lambda: law_frames(data)),
    ]
    for i,(filename, frames) in enumerate(videos,1):
        if len(sys.argv)==1 or int(sys.argv[1])==i:
            render(i,filename,frames())
