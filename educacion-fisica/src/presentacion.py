"""Genera diagrama cenital + presentación PPTX con el vídeo incrustado."""
import math, os, sys
from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
sys.path.insert(0, os.path.dirname(__file__))
import video as V

ROOT = os.path.join(os.path.dirname(__file__), "..")
FB, FR = V.FB, V.FR

# ---------- diagrama cenital ----------
def diagrama(path):
    S, M = 44, 60  # px por metro, margen
    Wd, Hd = int(40 * S + 2 * M), int(20 * S + 2 * M)
    im = Image.new("RGB", (Wd * 2, Hd * 2), (186, 182, 172)); d = ImageDraw.Draw(im)
    T = lambda x, y: ((M + x * S) * 2, (M + (20 - y) * S) * 2)
    d.rectangle([*T(-1.3, 21.3), *T(41.3, -1.3)], fill=(182, 104, 92))
    d.rectangle([*T(0, 20), *T(40, 0)], fill=(196, 112, 98))
    wl = dict(fill=(245, 240, 235), width=6)
    d.rectangle([*T(0, 20), *T(40, 0)], outline=(245, 240, 235), width=6)
    d.line([T(20, 0), T(20, 20)], **wl)
    d.ellipse([*T(17, 13), *T(23, 7)], outline=(245, 240, 235), width=6)
    for gx, sg in ((0, 1), (40, -1)):
        pts = (V.arc(gx, 8.5, 6, -math.pi / 2, 0) + V.arc(gx, 11.5, 6, 0, math.pi / 2)) if sg > 0 else \
              (V.arc(gx, 8.5, 6, -math.pi / 2, -math.pi) + V.arc(gx, 11.5, 6, math.pi, math.pi / 2))
        d.line([T(*p) for p in pts], **wl)
        d.rectangle([*T(gx - (1 if sg > 0 else 0), 11.5), *T(gx + (0 if sg > 0 else 1), 8.5)], outline=(255, 255, 255), width=8)
    f = ImageFont.truetype(FB, 40); fs = ImageFont.truetype(FB, 30)
    for s in V.SECTIONS:
        pts = [T(*p) for p in s["arr"]]
        if s["mode"] == "run": d.line(pts, fill=s["col"], width=12, joint="curve")
        else:
            for i in range(0, len(pts) - 1, 2):
                if (i // 2) % 2 == 0: d.line(pts[i:i + 3], fill=s["col"], width=12)
        (x2, y2), (x1, y1) = pts[-1], pts[-4]
        a = math.atan2(y2 - y1, x2 - x1)
        d.polygon([(x2 + 30 * math.cos(a), y2 + 30 * math.sin(a)), (x2 + 26 * math.cos(a + 2.4), y2 + 26 * math.sin(a + 2.4)),
                   (x2 + 26 * math.cos(a - 2.4), y2 + 26 * math.sin(a - 2.4))], fill=s["col"])
    for x, y in V.POLES:
        cx, cy = T(x, y); d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=(250, 210, 30), outline=(20, 20, 20), width=5)
    for x, y in V.CONES:
        cx, cy = T(x, y); d.polygon([(cx, cy - 18), (cx - 15, cy + 12), (cx + 15, cy + 12)], fill=(255, 120, 20), outline=(120, 50, 0))
    pos = {1: (10, 3.6), 2: (22.6, 10.0), 3: (24, 16.6), 4: (33.2, 15.6), 5: (32, 12.6), 6: (34.8, 7.2)}
    for s in V.SECTIONS:
        cx, cy = T(*pos[s["n"]]); r = 34
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=s["col"], outline=(255, 255, 255), width=5)
        d.text((cx, cy), str(s["n"]), font=f, fill=(255, 255, 255), anchor="mm")
    for (x, y), t in (((2, -0.75), "SALIDA"), ((38, -0.75), "META")):
        cx, cy = T(x, y); d.text((cx, cy), t, font=fs, fill=(255, 255, 255), anchor="mm", stroke_width=4, stroke_fill=(40, 30, 30))
    for k in range(8):
        for j in range(2):
            c = (20, 20, 20) if (k + j) % 2 else (250, 250, 250)
            d.rectangle([*T(37.85 + j * .15, 0.7 + (k + 1) * .325), *T(38 + j * .15, 0.7 + k * .325)], fill=c)
    d.line([T(2, 0.8), T(2, 3.2)], fill=(255, 255, 255), width=10)
    im.resize((Wd, Hd), Image.LANCZOS).save(path)

# ---------- PPTX ----------
BG = RGBColor(0x0F, 0x14, 0x23); CARD = RGBColor(0x1A, 0x21, 0x38); WHITE = RGBColor(255, 255, 255)
MUTED = RGBColor(0xB8, 0xBD, 0xCC); RED = RGBColor(230, 57, 70); YEL = RGBColor(250, 210, 40); BLUE = RGBColor(40, 160, 230)
GREEN = RGBColor(60, 190, 90)
SEC_COLS = [RGBColor(*s["col"]) for s in V.SECTIONS]
AUT = "José Ángel Arce · Alejandro Bermejo · Jia Xiang Chen"

prs = Presentation(); prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BL = prs.slide_layouts[6]

def rect(sl, x, y, w, h, col, shape=MSO_SHAPE.RECTANGLE):
    s = sl.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid(); s.fill.fore_color.rgb = col; s.line.fill.background(); s.shadow.inherit = False
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE: s.adjustments[0] = 0.08
    return s
def text(sl, x, y, w, h, t, sz=18, col=WHITE, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    tb = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf = tb.text_frame; tf.word_wrap = True
    tf.vertical_anchor = anchor; tf.margin_left = tf.margin_right = Inches(0.05)
    lines = t if isinstance(t, list) else [t]
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); p.alignment = align
        segs = ln if isinstance(ln, list) else [(ln, col, bold)]
        for s, c, b in segs:
            r = p.add_run(); r.text = s; r.font.size = Pt(sz); r.font.color.rgb = c; r.font.bold = b; r.font.name = "Calibri"
        p.space_after = Pt(sz * 0.45)
    return tb
def slide(title=None, kicker=None, num=None, notes=None):
    sl = prs.slides.add_slide(BL)
    sl.background.fill.solid(); sl.background.fill.fore_color.rgb = BG
    if title:
        rect(sl, 0.6, 0.55, 0.12, 0.85, RED)
        if kicker: text(sl, 0.9, 0.42, 11, 0.4, kicker.upper(), 13, YEL, True)
        text(sl, 0.9, 0.72, 11.5, 0.8, title, 32, WHITE, True)
    text(sl, 0.6, 7.0, 9, 0.35, AUT, 10, MUTED)
    if num: text(sl, 11.8, 7.0, 1, 0.35, str(num), 10, MUTED, align=PP_ALIGN.RIGHT)
    if notes: sl.notes_slide.notes_text_frame.text = notes
    return sl
def card(sl, x, y, w, h, head, body, accent=RED, sz=15):
    rect(sl, x, y, w, h, CARD, MSO_SHAPE.ROUNDED_RECTANGLE)
    rect(sl, x, y + 0.2, 0.08, h - 0.4, accent)
    text(sl, x + 0.25, y + 0.15, w - 0.4, 0.5, head, 18, WHITE, True)
    text(sl, x + 0.25, y + 0.65, w - 0.4, h - 0.8, body, sz, MUTED)

def build():
    diag = os.path.join(ROOT, "diagrama_circuito.png"); diagrama(diag)
    vid = os.path.join(ROOT, "video_circuito_velocidad.mp4")
    poster = os.path.join(ROOT, "src", "frames", "still_017.0.png")
    tit = os.path.join(ROOT, "src", "frames", "still_009.8.png")

    # 1 Portada
    sl = slide(notes="Presentación de la prueba: circuito de velocidad y agilidad como alternativa al test de velocidad en línea recta.")
    from PIL import ImageFilter
    cov = os.path.join(ROOT, "src", "frames", "cover.png")
    Image.open(tit).filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * .28)).save(cov)
    sl.shapes.add_picture(cov, 0, 0, prs.slide_width, prs.slide_height)
    text(sl, 0.9, 1.5, 11.5, 0.5, "EDUCACIÓN FÍSICA · PRUEBA DE EVALUACIÓN", 18, YEL, True)
    rect(sl, 0.9, 2.15, 2.2, 0.08, RED)
    text(sl, 0.9, 2.4, 11.5, 2.0, [[("CIRCUITO DE VELOCIDAD", WHITE, True)], [("Y AGILIDAD", RED, True)]], 54)
    text(sl, 0.9, 4.75, 11, 0.6, "Una alternativa al sprint en línea recta: quien lo complete más rápido, más nota.", 20, MUTED)
    rect(sl, 0.9, 5.45, 11.5, 1.0, CARD, MSO_SHAPE.ROUNDED_RECTANGLE)
    text(sl, 1.2, 5.45, 11, 1.0, [[("Autores:  ", YEL, True), (AUT, WHITE, True)]], 20, anchor=MSO_ANCHOR.MIDDLE)

    # 2 Qué es
    sl = slide("¿En qué consiste la prueba?", "Introducción", 2,
               "Explicar que sustituye al clásico test de 30/50 m lisos. Mismo principio de evaluación (cuanto menos tiempo, más nota), pero midiendo más capacidades.")
    text(sl, 0.9, 1.75, 11.6, 1.2, "Sustituimos el clásico test de velocidad en línea recta (30–50 m) por un circuito cronometrado de ≈76 m en una pista de futsal. "
         "La regla es la misma: quien lo completa en menos tiempo obtiene más nota.", 19, MUTED)
    cs = [("Velocidad", "Sprints de 16 m y 12,7 m con salida desde parado.", RED),
          ("Agilidad", "5 cambios de dirección, slalom y frenada para tocar un cono.", YEL),
          ("Coordinación", "Desplazamiento lateral y carrera de espaldas sin cruzar los pies.", GREEN),
          ("Evaluación objetiva", "Tiempo + penalizaciones → baremo por sexo. Sin subjetividad.", BLUE)]
    for i, (h, b, c) in enumerate(cs):
        card(sl, 0.9 + i * 2.95, 3.25, 2.75, 2.6, h, b, c, 16)

    # 3 Material
    sl = slide("Instalación y material", "Organización", 3, "Montaje en 10 minutos. Las picas del slalom van sobre la línea de medio campo, cada 2,5 m.")
    card(sl, 0.9, 1.8, 5.6, 3.8, "Instalación", [
        "• Pista de futsal reglamentaria (40 × 20 m).",
        "• Superficie seca y sin obstáculos.",
        "• Salida: esquina izquierda, a 2 m de la línea de fondo.",
        "• Meta: junto a la esquina contraria (x = 38 m), señalizada con línea de cuadros y 2 conos."], RED, 18)
    card(sl, 6.8, 1.8, 5.6, 3.8, "Material", [
        "• 6 picas verticales (slalom, separación 2,5 m).",
        "• 8 conos (salida, lateral, cono de toque, giro y meta).",
        "• 2 cronómetros (se toma la media de ambos).",
        "• Cinta métrica de 50 m.",
        "• Hoja de registro con baremo."], YEL, 18)

    # 4 Diagrama
    sl = slide("El circuito", "Recorrido ≈ 76 m · 6 tramos · 5 cambios de dirección", 4,
               "Recorrer el diagrama tramo a tramo. Las líneas discontinuas indican desplazamientos que no son de frente (lateral y de espaldas).")
    sl.shapes.add_picture(diag, Inches(0.9), Inches(1.75), height=Inches(4.95))
    leg = [f"{s['n']}. {s['name']}" for s in V.SECTIONS]
    for i, (l, c) in enumerate(zip(leg, SEC_COLS)):
        rect(sl, 10.65, 1.9 + i * 0.78, 0.22, 0.22, c, MSO_SHAPE.OVAL)
        text(sl, 10.95, 1.78 + i * 0.78, 2.3, 0.7, l, 13, WHITE, True)

    # 5 Tramos
    sl = slide("Descripción tramo a tramo", "Técnica", 5, "Hacer hincapié en las claves técnicas: son las que más tiempo ahorran.")
    rows = [("1", "Sprint", "16 m", "Salida de pie, sin apoyos de manos. Aceleración máxima."),
            ("2", "Slalom 6 picas", "≈ 23 m", "Zigzag por la línea de medio campo. Pasos cortos, centro de gravedad bajo."),
            ("3", "Lateral", "8 m", "Mirando al frente, sin cruzar los pies."),
            ("4", "Diagonal + toque", "≈ 10 m", "Frenar y tocar el cono con la mano."),
            ("5", "Espaldas", "6 m", "Carrera de espaldas hasta el cono de giro."),
            ("6", "Sprint final", "≈ 12,7 m", "Giro de 135° y sprint hasta cruzar la META con el pecho.")]
    tbl = sl.shapes.add_table(7, 4, Inches(0.9), Inches(1.8), Inches(11.6), Inches(4.8)).table
    for j, (w, h) in enumerate(zip((0.7, 2.6, 1.4, 6.9), ("#", "Tramo", "Distancia", "Clave técnica"))):
        tbl.columns[j].width = Inches(w)
    for i, r in enumerate([("#", "Tramo", "Distancia", "Clave técnica")] + rows):
        for j, v in enumerate(r):
            c = tbl.cell(i, j); c.text = v; c.fill.solid()
            c.fill.fore_color.rgb = RED if i == 0 else (SEC_COLS[i - 1] if j == 0 else (CARD if i % 2 else RGBColor(0x22, 0x2A, 0x45)))
            p = c.text_frame.paragraphs[0]; p.runs[0].font.size = Pt(15); p.runs[0].font.color.rgb = WHITE
            p.runs[0].font.bold = i == 0 or j < 2; c.vertical_anchor = MSO_ANCHOR.MIDDLE
            if j == 0: p.alignment = PP_ALIGN.CENTER

    # 6 Protocolo
    sl = slide("Protocolo de la prueba", "Normas", 6, "El intento de reconocimiento evita errores de recorrido que anularían el intento.")
    steps = [("1", "Calentamiento", "10 min: movilidad, skipping, cambios de dirección."),
             ("2", "Reconocimiento", "1 vuelta al circuito a ritmo suave (no puntúa)."),
             ("3", "2 intentos", "Cronometrados, con 3–5 min de descanso entre ellos."),
             ("4", "Mejor marca", "Cuenta el mejor tiempo final (con penalizaciones).")]
    for i, (n, h, b) in enumerate(steps):
        x = 0.9 + i * 2.95
        rect(sl, x, 1.9, 0.7, 0.7, SEC_COLS[i], MSO_SHAPE.OVAL)
        text(sl, x, 1.9, 0.7, 0.7, n, 22, WHITE, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
        text(sl, x, 2.75, 2.75, 0.5, h, 19, WHITE, True); text(sl, x, 3.25, 2.7, 1.2, b, 15, MUTED)
    card(sl, 0.9, 4.65, 11.6, 1.95, "Cronometraje", [
        "El crono arranca con el primer movimiento del alumno (salida de pie, sin señal acústica de reacción) "
        "y se detiene cuando el pecho cruza la línea de META. Dos cronometradores: se registra la media, redondeada a centésimas."], BLUE, 15)

    # 7 Penalizaciones
    sl = slide("Penalizaciones", "Lo que hace la prueba exigente", 7, "Las penalizaciones se suman al tiempo. Un solo fallo puede costar 1–2 notas.")
    pens = [("+0,5 s", "Derribar una pica o un cono."), ("+1,0 s", "No tocar el cono del tramo 4 con la mano."),
            ("+1,0 s", "Cruzar los pies en el lateral o girarse en la carrera de espaldas."),
            ("Repetir", "Salida en falso (la 2.ª salida en falso anula el intento)."),
            ("NULO", "Saltarse una pica o equivocarse de recorrido.")]
    for i, (p, d_) in enumerate(pens):
        y = 1.8 + i * 0.97
        rect(sl, 0.9, y, 11.6, 0.82, CARD, MSO_SHAPE.ROUNDED_RECTANGLE)
        rect(sl, 1.05, y + 0.13, 1.6, 0.56, RED if i < 3 else (YEL if i == 3 else RGBColor(120, 120, 135)), MSO_SHAPE.ROUNDED_RECTANGLE)
        text(sl, 1.05, y + 0.13, 1.6, 0.56, p, 17, BG if i == 3 else WHITE, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
        text(sl, 2.95, y, 9.4, 0.82, d_, 18, WHITE, anchor=MSO_ANCHOR.MIDDLE)

    # 8 Baremo
    sl = slide("Baremo de calificación", "4.º ESO – 1.º Bachillerato (15–17 años)", 8,
               "El 10 está pensado para alumnado con muy buena condición física: se estima que solo un 5 % de la clase lo alcanzará.")
    for k, (tt, bar, cc) in enumerate((("CHICOS", V.BAR_M, RED), ("CHICAS", V.BAR_F, BLUE))):
        x = 0.9 + k * 4.2
        tb = sl.shapes.add_table(12, 2, Inches(x), Inches(1.75), Inches(3.9), Inches(4.9)).table
        tb.columns[0].width = Inches(1.0); tb.columns[1].width = Inches(2.9)
        data = [("Nota", tt)] + [(str(n), f"≤ {V.fs(lim, 1)} s" if i == 0 else f"{V.fs(bar[i - 1][0] + .1, 1)} – {V.fs(lim, 1)} s") for i, (lim, n) in enumerate(bar)] \
               + [("1", f"> {V.fs(bar[-1][0], 1)} s"), ("0", "No completa")]
        for i, (a_, b_) in enumerate(data):
            for j, v in enumerate((a_, b_)):
                c = tb.cell(i, j); c.text = v; c.fill.solid()
                c.fill.fore_color.rgb = cc if i == 0 else (RGBColor(70, 60, 20) if i == 1 else (CARD if i % 2 else RGBColor(0x22, 0x2A, 0x45)))
                p = c.text_frame.paragraphs[0]; r = p.runs[0]; r.font.size = Pt(14); r.font.bold = j == 0 or i == 0
                r.font.color.rgb = YEL if i == 1 else WHITE; p.alignment = PP_ALIGN.CENTER
                c.margin_top = c.margin_bottom = Inches(0.02)
    card(sl, 9.5, 1.75, 3.0, 4.9, "¿Por qué es difícil el 10?", [
        "• Exige ≈ 5 m/s de media con 5 cambios de dirección.",
        "• Entre 9 y 10 solo hay 0,6–0,7 s.",
        "• Un fallo (+0,5 s) baja 1 nota.",
        "• El 5 está en un tiempo medio realista: aprobar es asequible, la excelencia no."], YEL, 13)

    # 9 Vídeo
    sl = slide("Vídeo de demostración", "Ejemplo en pista de futsal", 9,
               "Vídeo de 44 s: vista de dron, montaje del circuito en cenital, carrera de Marcos con varias cámaras, cámara lenta en meta y nota final (9).")
    mv = sl.shapes.add_movie(vid, Inches(1.9), Inches(1.7), Inches(9.55), Inches(5.37), poster_frame_image=poster, mime_type="video/mp4")

    # 10 Ejemplos
    sl = slide("Ejemplos de cálculo de nota", "Marcos (vídeo) y dos casos más", 10, "Mostrar que penalizar cuesta caro: sin la pica derribada Dani tendría un 5; con +0,5 s baja a 4.")
    ex = [("Marcos", "Chico", "15,40", "0,00", "15,40", 9, "A 0,40 s del 10", GREEN),
          ("Lucía", "Chica", "18,00", "0,00", "18,00", 8, "A 0,50 s del 9", GREEN),
          ("Dani", "Chico", "18,40", "+0,50", "18,90", 4, "Sin la pica: 5", RED)]
    for i, (n, sx, t, p, f_, no, msg, c) in enumerate(ex):
        x = 0.9 + i * 3.95
        rect(sl, x, 1.8, 3.7, 4.8, CARD, MSO_SHAPE.ROUNDED_RECTANGLE)
        text(sl, x + 0.3, 1.95, 2.2, 0.5, n, 24, WHITE, True); text(sl, x + 0.3, 2.45, 2.2, 0.4, sx, 14, MUTED)
        b = rect(sl, x + 2.45, 1.95, 1.05, 1.05, c if no >= 7 else RED, MSO_SHAPE.ROUNDED_RECTANGLE)
        text(sl, x + 2.45, 1.95, 1.05, 1.05, str(no), 34, WHITE, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
        for k, (l, v) in enumerate((("Tiempo", t + " s"), ("Penalización", p + " s"), ("Tiempo final", f_ + " s"))):
            text(sl, x + 0.3, 3.35 + k * 0.6, 2.0, 0.5, l, 15, MUTED, k == 2)
            text(sl, x + 1.9, 3.35 + k * 0.6, 1.5, 0.5, v, 16, YEL if k == 2 else WHITE, True, PP_ALIGN.RIGHT)
        text(sl, x + 0.3, 5.5, 3.2, 0.6, msg, 15, WHITE, True)

    # 11 Seguridad y adaptaciones
    sl = slide("Seguridad, adaptaciones y valor educativo", "Consideraciones", 11)
    card(sl, 0.9, 1.8, 3.75, 4.8, "Seguridad", ["• Calzado deportivo y pista seca.", "• Picas con base, no clavadas.",
         "• Zona de frenada libre tras la META.", "• Un solo alumno en el circuito."], RED, 15)
    card(sl, 4.83, 1.8, 3.75, 4.8, "Adaptaciones", ["• Lesión o NEE: baremo individual o prueba alternativa.",
         "• Cursos inferiores: +1,0 s por curso al baremo.", "• Se puede repetir en otro trimestre para medir progreso."], YEL, 15)
    card(sl, 8.76, 1.8, 3.75, 4.8, "Valor educativo", ["• Más cercana a deportes reales (fútbol, baloncesto, balonmano).",
         "• Motiva: técnica y estrategia también cuentan.", "• Permite autoevaluarse tramo a tramo."], GREEN, 15)

    # 12 Cierre
    sl = slide(num=12)
    rect(sl, 0.9, 2.0, 2.2, 0.08, RED)
    text(sl, 0.9, 2.25, 11.5, 1.2, "¿Te atreves con el 10?", 54, WHITE, True)
    text(sl, 0.9, 3.45, 11.5, 0.7, "Chicos ≤ 15,0 s  ·  Chicas ≤ 16,8 s", 28, YEL, True)
    text(sl, 0.9, 4.6, 11.5, 0.5, "¡Gracias!", 24, WHITE, True)
    text(sl, 0.9, 5.2, 11.5, 0.5, AUT, 20, MUTED)

    out = os.path.join(ROOT, "Presentacion_Circuito_Velocidad.pptx"); prs.save(out); print("OK", out)

if __name__ == "__main__":
    build()
