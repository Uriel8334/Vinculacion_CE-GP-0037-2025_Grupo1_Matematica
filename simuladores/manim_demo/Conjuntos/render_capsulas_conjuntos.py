"""Render the Conjuntos capsules using the palette and examples of the simulator.

Run from any directory with Node.js, Pillow, NumPy and FFmpeg (or imageio-ffmpeg).
Pass a capsule number (1–4) to render just that capsule.
Narration uses a Spanish Windows desktop voice through System.Speech.
"""
import io
import json
import math
from functools import lru_cache
from itertools import chain
from tempfile import TemporaryDirectory
import re
import wave
import os
from pathlib import Path
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
SIMULATOR = next(
    (parent / "simulador_1_2_conjuntos_venn.html" for parent in HERE.parents
     if (parent / "simulador_1_2_conjuntos_venn.html").is_file()),
    HERE.parent / "simulador_1_2_conjuntos_venn.html",
)
WIDTH, HEIGHT, FPS = 1280, 720, 30
VERSION = "v2.1"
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
    image.info["narration"] = caption
    draw = ImageDraw.Draw(image)
    for x in range(0, WIDTH, 40):
        draw.line((x, 0, x, 560), fill="#111c2d")
    for y in range(0, 560, 40):
        draw.line((0, y, WIDTH, y), fill="#111c2d")
    text(draw, (48, 32), f"ESPE  ·  CONJUNTOS  ·  {section}  ·  {VERSION}", 23, COLORS[0], "segoeuib")
    text(draw, (48, 77), title, 48, TEXT, "segoeuib")
    draw.rounded_rectangle((45, 567, 1235, 668), 15, fill=PANEL, outline="#304963", width=2)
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


def draw_venn(image, xy, data, count, masks, width=510, *, names=None, stage=None):
    image.info.setdefault("venn", []).append((xy, data, count, masks, width, names, stage))
    paint_venn(image, xy, data, count, masks, width, names, stage, 1)


@lru_cache(maxsize=8)
def venn_atoms(width, circles):
    scale = width / 500
    height = round(260 * scale)
    xx, yy = np.meshgrid(np.arange(width) / scale, np.arange(height) / scale)
    atoms = np.zeros((height, width), dtype=np.uint8)
    for i, (x, y, radius) in enumerate(circles):
        atoms |= (((xx - x) ** 2 + (yy - y) ** 2 <= radius ** 2).astype(np.uint8) << i)
    bounds = (xx > 32) & (xx < 494) & (yy > 6) & (yy < 254)
    return atoms, bounds, xx, yy


def paint_venn(image, xy, data, count, masks, width, names, stage, progress, previous=None):
    origin_x, origin_y = xy
    geometry = data["geometry"].get(str(count), {"circles": [], "labels": [], "points": [[250, 130]]})
    scale = width / 500
    atoms, bounds, xx, yy = venn_atoms(width, tuple(map(tuple, geometry["circles"])))
    names = names or "ABC"[:count]
    paint_colors = [COLORS["ABC".index(name)] for name in names]
    visible = stage["visible"] if stage else count
    paint = stage["paint"] if stage else range(count)
    old_stage=previous[-1] if previous else None
    old_visible=(old_stage["visible"] if old_stage else count) if previous else 0
    old_paint=(old_stage["paint"] if old_stage else range(count)) if previous else ()
    old_masks=previous[3] if previous else []
    hatch = (xx + yy * 1.18) % 13 < 2.5
    pixels = np.full((*atoms.shape, 3), (10, 19, 34), dtype=np.uint8)
    # Each outline closes before its fichas appear, then its hatching begins.
    def timing(index):
        return .15 + index * .21
    for i in paint:
        start=timing(i)+.13 if not previous else .57
        amount=1 if i in old_paint else min(1,max(0,(progress-start)/(.26 if previous else .08)))
        members = ((atoms & (1 << i)) != 0) & bounds
        strokes = ((xx + yy * 1.18 + i * 4) % 13 < 2.5) & (xx < 500 * amount)
        accent = tuple(int(paint_colors[i][j:j+2],16) for j in (1,3,5))
        pixels[members & strokes] = tuple(int(16 + v * .52) for v in accent)
    result = np.isin(atoms, masks) & bounds
    frontier=500*min(1,max(0,(progress-(.24 if previous else .74))/(.56 if previous else .24)))
    painted=(xx<frontier)&result
    if previous:
        painted |= (xx>=frontier)&np.isin(atoms,old_masks)&bounds
    pixels[painted] = (16,75,57)
    pixels[painted & hatch] = (31,155,111)
    image.paste(Image.fromarray(pixels), xy)
    draw = ImageDraw.Draw(image)

    def pos(x, y):
        return origin_x + x * scale, origin_y + y * scale

    corners = [(32, 6), (494, 6), (494, 254), (32, 254), (32, 6)]
    for i, (a, b) in enumerate(zip(corners, corners[1:])):
        amount=1 if previous else min(1,max(0,progress*35-i))
        if amount:
            endpoint = tuple(start + (end - start) * amount for start, end in zip(a, b))
            draw.line((pos(*a), pos(*endpoint)), fill="#7191b2", width=2)
    if previous or progress >= .115:
        formula(draw, pos(9, 32), "U", 24)
    for i, (x, y, r) in enumerate(geometry["circles"][:visible]):
        amount=1 if i<old_visible else min(1,max(0,(progress-(.07 if previous else timing(i)))/(.35 if previous else .10)))
        if amount:
            draw.arc((*pos(x - r, y - r), *pos(x + r, y + r)), -90, -90 + 360 * amount, fill=paint_colors[i], width=4)
        if amount >= .5:
            text(draw, pos(*geometry["labels"][i]), names[i], 24, paint_colors[i], "cambriai", "mm")
    if masks and progress >= .98:
        # Inner edge of the selected region, clipped to U.
        interior = result.copy()
        padded = np.pad(result, 2)
        height, wide = result.shape
        for dy, dx in ((0,2),(4,2),(2,0),(2,4)):
            interior &= padded[dy:dy+height,dx:dx+wide]
        outline = np.zeros((*atoms.shape,4), dtype=np.uint8)
        outline[result & ~interior] = (35,244,85,255)
        layer = Image.fromarray(outline)
        image.paste(layer, xy, layer)
        draw = ImageDraw.Draw(image)
    for mask, point in enumerate(geometry["points"]):
        needed = mask.bit_length() if mask else count
        appears=0 if previous and needed<=old_visible else .45 if previous else timing(needed-1)+.11 if needed else .12
        if needed>visible or progress<appears:
            continue
        values = [n for n in data["universe"] if data["memberships"][n-1] & ((1 << count)-1) == mask]
        for i in range(0,len(values),3):
            px,py=pos(*point)
            label = "    ".join(map(str,values[i:i+3]))
            color = OK if mask in masks and progress >= .89 else TEXT
            draw.text((px,py+17*(i//3-(len(values)-1)//6)),label,font=font(17),fill=color,
                      stroke_width=2,stroke_fill="#0a1322",anchor="mm")


def simulator_data():
    script = SIMULATOR.read_text(encoding="utf-8").split("<script>", 1)[1].split("</script>", 1)[0]
    script += """
    const spoken = expr => {
      if(typeof expr==="string") return {U:"el universo", "∅":"el conjunto vacío"}[expr] || expr;
      if(expr[0]==="not") return "el complemento de "+spoken(expr[1]);
      return {and:"la intersección de ",or:"la unión de ",diff:"la diferencia entre "}[expr[0]]+spoken(expr[1])+" y "+spoken(expr[2]);
    };
    const getStage = expr => ({
      label:notation(expr),spoken:spoken(expr),
      masks:Array.from({length:8},(_,r)=>r).filter(r=>evaluate(expr,r)),
    });
    process.stdout.write(JSON.stringify({
      universe:labUniverse,geometry,memberships:labUniverse.map(x=>signature(x,groups)),
      ops:operations.map(([id,title,formula,description])=>({id,title,formula,description,...getStage(expressions[id])})),
      laws:laws.map(([family,title,left,right,summary])=>({
        family,title,summary,sides:[left,right].map(expr=>{
          const count=expressionCount(expr,expr);
          return {count,steps:lawTimeline(expr,count).map((stage,i)=>({...stage,...getStage(stage.expr),action:stage.label,paint:i>=1+2*count?Array.from({length:count},(_,j)=>j):stage.paint}))};
        })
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
        image = slide("1.4", "Del universo a un conjunto", {2:"Incluye el dos.",4:"Ahora agrega el cuatro.",6:"El seis también cumple la regla.",8:"Y el ocho completa los pares de este universo."}[n])
        selected = list(range(2,n+1,2))
        strip(image, u, selected, "U = {1, 2, 3, 4, 5, 6, 7, 8}")
        statement(image, "A = {" + ", ".join(map(str,selected)) + "}")
        yield image, 1.5 if n < 8 else 6
    image = slide("1.4", "¿Dónde está cada ficha?", "Este rectángulo es nuestro universo. Dentro del círculo A queda el dos. El tres sigue en el universo, fuera de A.")
    draw_venn(image,(66,173),{**data,"universe":list(u)},1,[1],650)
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
    image = slide("1.4", "Vacío y cero", "El conjunto vacío no contiene fichas. El conjunto que contiene el número cero sí tiene una ficha. El cero del recuento indica cuántos elementos hay.")
    statement(image, "∅", 240)
    statement(image, "{0}", 400)
    text(ImageDraw.Draw(image),(220,217),"0 elementos: sin fichas",35,OK)
    text(ImageDraw.Draw(image),(220,377),"1 elemento: ficha de valor 0",35,COLORS[0])
    yield image, 8
    image = slide("1.4","Una regla distinta","Prueba ahora la regla de los impares. En el universo del uno al ocho, quedan uno, tres, cinco y siete. Cada regla produce su propia lista.")
    strip(image,u,{1,3,5,7},"U = {1, 2, 3, 4, 5, 6, 7, 8}")
    statement(image,"A = {1, 3, 5, 7}")
    yield image, 6
    image = slide("1.4", "Todos los subconjuntos", "Para dos y cuatro, cada ficha se puede incluir o quedar fuera. El conjunto vacío siempre es subconjunto: no hay una ficha que contravenga la inclusión.")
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
        image = slide("1.5", ("Igualdad" if i<2 else "Inclusión"), caption)
        strip(image, a, {2} if i==3 else set(a)&set(b), "A", y=208)
        strip(image, b, set(a)&set(b), "B", y=360)
        draw = ImageDraw.Draw(image)
        for value in b:
            x1 = 127 + a.index(value)*138
            x2 = 127 + b.index(value)*138
            draw.line((x1,298,x2,354),fill=COLORS[0],width=3)
        if i==3:
            draw.line((85,295,170,295),fill="#fb7185",width=4)
        statement(image, result, 518)
        yield image, 7
    image = slide("1.5", "El contraejemplo en Venn", "El 2 queda en la zona cian exclusiva de A. Se necesita una sola ficha de A que quede fuera de B para descartar A como subconjunto de B.")
    nested={"circles":[[250,128,96],[251,137,48]],"labels":[[250,22],[315,96]],"points":[[52,205],[189,132],[250,137],[251,144]]}
    nested_data={**data,"geometry":{**data["geometry"],"2":nested},"universe":[2,4,6,8],"memberships":[0,1,0,3,0,3,0,3]}
    included=slide("1.5","Inclusión · B dentro de A","Cada ficha de B está en A. Dibujamos B dentro de A y señalamos sus fichas. El dos queda dentro del círculo grande, fuera de B.")
    draw_venn(included,(66,173),nested_data,2,[3],650)
    formula(ImageDraw.Draw(included),(770,320),"B ⊆ A",48)
    yield included, 8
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

    image=slide("1.5","El vacío y la inclusión","El conjunto vacío está incluido en cualquier conjunto, porque no hay fichas que puedan quedar fuera. Solo es igual a A si A tampoco tiene fichas.")
    statement(image,"∅ ⊆ A  para cualquier A",268)
    statement(image,"∅ = A  solo si A = ∅",399)
    yield image, 7


def operation_frames(data):
    for op in data["ops"]:
        single = op["id"].startswith("complement")
        names = op["id"][-1] if single else "AB"
        count = len(names)
        example = data
        if names == "B":
            example = {**data, "memberships": [mask >> 1 & 1 for mask in data["memberships"]]}
        masks = [r for r in range(1 << count) if (r << 1 if names == "B" else r) in op["masks"]]
        prep = ("En este laboratorio, el universo va del uno al nueve. " if op["id"]=="union" else "Mira el universo. ")+("Sigue el contorno de "+names+" y luego sus fichas y sus rayones." if single else "Primero aparece A y después B. Fíjate en la zona que comparten.")
        image = slide("1.6", op["title"], prep)
        draw_venn(image, (65,168), example, count, [], 650, names=names)
        formula(ImageDraw.Draw(image), (765,305), op["formula"], 47)
        yield image, 5
        explanations={
            "union":"La unión reúne las fichas de A, de B y de su zona común.",
            "intersection":"La intersección conserva las fichas que están dentro de A y B a la vez.",
            "difference":"En la diferencia de A menos B, partimos de A y dejamos fuera las fichas que también están en B.",
            "reverse":"Si partimos de B, conservamos solo las fichas de B que no están en A.",
            "complementA":"El complemento de A reúne las fichas del universo que quedan fuera de A.",
            "complementB":"El complemento de B reúne las fichas del universo que quedan fuera de B.",
        }
        image = slide("1.6", op["title"], explanations[op["id"]])
        draw_venn(image, (65,168), example, count, masks, 650, names=names)
        members = [str(n) for n in example["universe"] if example["memberships"][n-1] & ((1 << count)-1) in masks]
        formula(ImageDraw.Draw(image), (760,294), op["formula"]+" =", 45)
        formula(ImageDraw.Draw(image), (760,380), "{"+", ".join(members)+"}" if members else "∅", 37)
        image.info["keep_venn"]=True
        yield image, 6


def law_frames(data):
    for law in data["laws"]:
        sides = law["sides"]
        last = max(len(side["steps"]) for side in sides)-1
        for i in range(last+1):
            steps = [side["steps"][min(i,len(side["steps"])-1)] for side in sides]
            labels = [stage["action"] for stage in steps]
            if i == last:
                caption = law["summary"]
            elif labels[0] == labels[1]:
                caption = labels[0]+"."
            else:
                caption = "Izquierda: "+labels[0]+". Derecha: "+labels[1]+"."
            image = slide("1.6 · PROPIEDADES", law["family"], caption)
            image.info["keep_venn"]=i>0
            draw = ImageDraw.Draw(image)
            title=law["title"]
            if title.startswith("¿"):
                title="A ∖ B ≠ B ∖ A en este ejemplo"
            formula(draw, (48,170), title, 31)
            if i==last and law["title"].startswith("¿"):
                image.info["narration"]="En este ejemplo, de A quedan el dos y el cuatro. De B quedan el tres y el siete. Cambiar el orden cambió el resultado."
            if i==0:
                image.info["narration"] = law["family"]+". Empecemos por el universo."
            elif i!=last:
                parts=[]
                for name,stage,side in zip(("izquierda","derecha"),steps,sides):
                    if i>=len(side["steps"]):
                        continue
                    action=stage["action"]
                    if action=="Pinta el resultado de este paso":
                        action="Ahora queda "+stage["spoken"]
                    elif action=="Resultado de este lado":
                        continue
                    parts.append((name,action))
                if len(parts)==2 and parts[0][1]==parts[1][1]:
                    phrase=parts[0][1]+"."
                elif len(parts)==2:
                    phrase=f"A la {parts[0][0]}, {parts[0][1].lower()}. A la {parts[1][0]}, {parts[1][1].lower()}."
                else:
                    phrase=(parts[0][1]+".") if parts else "Compara las fichas que quedan."
                image.info["narration"]=phrase
            for x, label, stage, side in zip((58,654),("Lado izquierdo","Lado derecho"),steps,sides):
                count=side["count"]
                text(draw, (x, 206), label, 21, MUTED)
                image.info.setdefault("math_motion", []).append((x,263,stage["label"]))
                formula(draw, (x,263), stage["label"], 30)
                masks=[r for r in stage["masks"] if r<1<<count] if stage["shaded"] else []
                draw_venn(image, (x,278), data, count, masks, 512, stage=stage)
            yield image, .9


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
    image = slide(section, "Ahora te toca a ti", "¿Te animas a probarlo? "+action+" Abre el simulador de diagramas de Venn y comprueba tu idea.")
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((96,210,1184,422),22,fill=PANEL,outline=OK,width=3)
    arrow(draw,(170,280),(297,280),OK)
    text(draw,(316,254),"Prueba en el simulador",40,OK,"segoeuib")
    paragraph(draw,(170,348),action,910,31)
    return image, .9


def narration_text(value):
    for symbol, word in {"∅":"el conjunto vacío","⊆":"está incluido en","⊈":"no está incluido en",
                         "≠":"es distinto de","·":", ",";":".","{":"", "}":""}.items():
        value=value.replace(symbol,word)
    return re.sub(r"\s+"," ",value).strip()


def prepare_audio(directory, cues):
    manifest=directory/"narracion.json"
    scripts=[narration_text(narration) for narration,_ in cues]
    manifest.write_text(json.dumps([
        {"text":text,"path":str(directory/f"{i}.wav")} for i,text in enumerate(scripts)
    ],ensure_ascii=False),encoding="utf-8")
    helper=directory/"narrar.ps1"
    helper.write_text(r"""
param([string]$Manifest)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Speech
Add-Type -ReferencedAssemblies ([System.Speech.Synthesis.SpeechSynthesizer].Assembly.Location) -TypeDefinition @"
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Speech.Synthesis;
using System.Speech.AudioFormat;
public static class Narration {
    public static void Render(SpeechSynthesizer voice, string text, string path) {
        var marks = new List<string>();
        EventHandler<SpeakProgressEventArgs> progress = (o,e) =>
            marks.Add(e.CharacterPosition + "," + e.AudioPosition.TotalSeconds.ToString("F4", CultureInfo.InvariantCulture));
        voice.SpeakProgress += progress;
        try {
            voice.SetOutputToWaveFile(path,new SpeechAudioFormatInfo(24000,AudioBitsPerSample.Sixteen,AudioChannel.Mono));
            voice.Speak(text);
            voice.SetOutputToNull();
            File.WriteAllLines(path + ".marks", marks);
        } finally { voice.SpeakProgress -= progress; }
    }
}
"@
$voice=New-Object System.Speech.Synthesis.SpeechSynthesizer
$voices=$voice.GetInstalledVoices()
$spanish=$voices | Where-Object {$_.Enabled -and $_.VoiceInfo.Culture.Name -eq 'es-MX'} | Select-Object -First 1
if (!$spanish) { $spanish=$voices | Where-Object {$_.Enabled -and $_.VoiceInfo.Culture.Name -like 'es-*'} | Select-Object -First 1 }
if (!$spanish) { throw 'Instala una voz de escritorio en español para generar las cápsulas.' }
$voice.SelectVoice($spanish.VoiceInfo.Name)
$voice.Rate=1
foreach($scene in (Get-Content -LiteralPath $Manifest -Raw -Encoding UTF8 | ConvertFrom-Json)){
    [Narration]::Render($voice,$scene.text,$scene.path)
}
$voice.Dispose()
""",encoding="utf-8-sig")
    subprocess.run(["powershell.exe","-NoProfile","-File",str(helper),str(manifest)],check=True)
    track=directory/"narracion.wav"
    timeline=[]
    with wave.open(str(track),"wb") as audio:
        audio.setparams((1,2,24000,0,"NONE","not compressed"))
        for index,script in enumerate(scripts):
            wav=directory/f"{index}.wav"
            with wave.open(str(wav),"rb") as speech:
                assert (speech.getnchannels(),speech.getsampwidth(),speech.getframerate())==(1,2,24000)
                samples=np.frombuffer(speech.readframes(speech.getnframes()),dtype="<i2")
            audible=np.flatnonzero(np.abs(samples.astype(np.int32))>120)
            if not audible.size:
                raise ValueError(f"Narración vacía en escena {index+1}")
            start=max(0,int(audible[0])-960)
            stop=min(len(samples),int(audible[-1])+1920)
            lead=1920
            # Quantize audio and video to the exact same number of frames.
            frames=math.ceil((lead+stop-start+2880)/800)
            audio.writeframes(bytes(lead*2)+samples[start:stop].tobytes()+bytes((frames*800-lead-(stop-start))*2))
            marks={}
            for line in wav.with_suffix(".wav.marks").read_text(encoding="utf-8-sig").splitlines():
                char, seconds=line.split(",")
                frame=max(0,round((float(seconds)+(lead-start)/24000)*FPS))
                marks[int(char)]=min(frames-1,frame)
            if not marks:
                raise ValueError(f"Sin marcas de narración en escena {index+1}")
            timeline.append((frames,script,marks))
    return track,timeline


def spoken_lines(script,marks):
    words=list(re.finditer(r"\S+",script))
    lines=[]
    line=[]
    face=font(29)
    for word in words:
        if line and face.getlength(" ".join(item.group() for item in [*line,word]))>1125:
            lines.append(line)
            line=[]
        line.append(word)
    if line:
        lines.append(line)
    groups=[]
    for first in range(0,len(lines),2):
        group=[]
        for row,line in enumerate(lines[first:first+2]):
            x=66
            for word in line:
                offset=max((key for key in marks if key<=word.start()),default=min(marks))
                group.append((marks[offset],x,588+row*34,word.group()))
                x+=face.getlength(word.group()+" ")
        groups.append(group)
    return groups


def write_spoken(image,lines,frame):
    active=next((group for group in reversed(lines) if group[0][0]<=frame),[])
    draw=ImageDraw.Draw(image)
    for reveal,x,y,word in active:
        if reveal<=frame:
            text(draw,(x,y),word,29,TEXT)


def jpeg_frame(image):
    buffer=io.BytesIO()
    image.save(buffer,format="JPEG",quality=96,subsampling=0)
    return buffer.getvalue()


def render(number, filename, make_frames):
    # Recreate scenes after scheduling so long capsules do not hold all images in memory.
    scenes=lambda:chain(make_frames(),[closing(number)])
    cues=[]
    for image,seconds in scenes():
        cues.append((image.info["narration"],seconds))
    with TemporaryDirectory(prefix="espe-conjuntos-") as working:
        directory=Path(working)
        track,timeline=prepare_audio(directory,cues)
        output=directory/filename
        manifest=directory/"escenas.ffconcat"
        duration=sum(frames for frames,_,_ in timeline)/FPS
        print(f"{number} · {filename} · {duration:.1f} s con narración",flush=True)
        serial=0
        previous_specs=[]
        with manifest.open("w",encoding="ascii") as track_list:
            track_list.write("ffconcat version 1.0\n")

            def hold(image,frame_count):
                nonlocal serial
                name=f"{serial:06d}.jpg"
                (directory/name).write_bytes(jpeg_frame(image))
                track_list.write(f"file '{name}'\noption framerate {FPS}\nduration {frame_count/FPS:.9f}\n")
                serial+=1

            for index,((image,_),(scene_frames,script,marks)) in enumerate(zip(scenes(),timeline,strict=True),1):
                specs=image.info.get("venn",[])
                keep=image.info.get("keep_venn",False)
                old=previous_specs if keep and len(previous_specs)==len(specs) else [None]*len(specs)
                changed=any(not prior or (prior[3],prior[-1])!=(spec[3],spec[-1]) for spec,prior in zip(specs,old))
                transitions=min(36 if keep else 54,scene_frames) if changed else 0
                lines=spoken_lines(script,marks)
                stops=sorted({0,scene_frames,*marks.values(),*range(0,transitions,3),transitions})
                for i,end in zip(stops,stops[1:]):
                    preview=image.copy()
                    if transitions and i<transitions:
                        progress=i/transitions
                        for spec,prior in zip(specs,old):
                            paint_venn(preview,*spec,progress,prior)
                    write_spoken(preview,lines,i)
                    hold(preview,end-i)
                previous_specs=specs
                if index%40==0:
                    print(f"  {index}/{len(timeline)} escenas dibujadas",flush=True)
            track_list.write(f"file '{serial-1:06d}.jpg'\noption framerate {FPS}\n")
        subprocess.run([
            ffmpeg_path(),"-hide_banner","-loglevel","error","-y",
            "-f","concat","-safe","0","-i",str(manifest),"-i",str(track),
            "-vf",f"fps={FPS}","-t",f"{duration:.9f}","-c:v","libx264","-preset","ultrafast","-crf","22",
            "-pix_fmt","yuv420p","-af","loudnorm=I=-17:TP=-2:LRA=6","-ar","48000","-c:a","aac","-b:a","96k","-metadata:s:a:0","language=spa",
            "-metadata",f"title=Conjuntos ESPE {VERSION} — {filename}",
            "-metadata","comment=Proyecto CE-GP-0037-2025","-movflags","+faststart",str(output),
        ],check=True)
        # A failed render leaves the prior capsule intact.
        staged=(HERE/filename).with_suffix(".mp4.tmp")
        shutil.copyfile(output,staged)
        os.replace(staged,HERE/filename)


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
            render(i,filename,frames)
