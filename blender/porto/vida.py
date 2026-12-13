# Vida no cais: camiões em circuito pelas estradas, robôs (AGV) da doca automática, gente de colete a trabalhar,
# gaivotas. Tudo cresce ao longo do ano: mais camiões, mais robôs (fevereiro e maio), mais gente.
# Em dezembro, as primeiras carrinhas saem do terminal novo (lugar 6).

import math
import random

import bpy
from mathutils import Vector

from comum import gente, mover
from comum.geo import Malha, mat, mat_luz, vazio
from rc import util

from . import layout as L

CARGA = [(0.45, 0.16, 0.1), (0.14, 0.2, 0.32), (0.5, 0.5, 0.5), (0.82, 0.82, 0.8), (0.18, 0.28, 0.2), (0.55, 0.4, 0.22)]


def camiao(nome, col, cor_cabine, cor_carga=None, semente=0):
    """Camião com reboque (frente em +y). cor_carga=None: sem contentor."""
    cab = mat(f"cabine_{nome}", cor_cabine, rug=0.4, metal=0.3)
    escuro = mat("grua_escuro", (0.1, 0.1, 0.11), rug=0.6, metal=0.4)
    vidro = mat("vidro_carro", (0.05, 0.07, 0.09), rug=0.05)
    pneu = mat("pneu", (0.03, 0.03, 0.03), rug=0.8)
    farol = mat_luz("farol_carro", (1.0, 0.92, 0.75), 20.0, noite=True, base=0.5)
    g = Malha()
    g.bloco(-1.25, 1.25, 4.0, 6.6, 0.9, 3.6, cab)
    g.bloco(-1.2, 1.2, 6.55, 6.62, 2.3, 3.3, vidro)
    g.bloco(-1.0, -0.6, 6.6, 6.65, 1.1, 1.4, farol)
    g.bloco(0.6, 1.0, 6.6, 6.65, 1.1, 1.4, farol)
    g.bloco(-1.1, 1.1, -7.5, 4.0, 0.9, 1.3, escuro)
    for y in (5.2, 0.2, -4.5, -6.0):
        for sx in (-1, 1):
            g.cilindro((sx * 1.05 - 0.175, y, 0.5), 0.5, 0.35, pneu, seg=10, eixo="X")
    if cor_carga is not None:
        g.caixa((0, -1.6, 1.3 + 1.3), (2.44, 6.06 * 1.0, 2.59), mat(f"carga_camiao_{nome}", cor_carga, rug=0.6, metal=0.3))
    return g.objeto(nome, col)


def agv(nome, col, cor, carga=None):
    """Robô de transporte da doca automática: plataforma baixa com faixa de luz; pode levar um contentor."""
    corpo = mat("agv_corpo", (0.85, 0.86, 0.88), rug=0.4, metal=0.3)
    luz = mat_luz(f"agv_luz", cor, 8.0)
    g = Malha()
    g.bloco(-1.5, 1.5, -3.4, 3.4, 0.25, 1.1, corpo)
    g.bloco(-1.52, 1.52, -3.42, 3.42, 0.75, 0.9, luz)
    for y in (-2.6, 2.6):
        for sx in (-1, 1):
            g.cilindro((sx * 1.2, y, 0.3), 0.32, 0.3, mat("pneu", (0.03, 0.03, 0.03)), seg=8, eixo="X")
    if carga is not None:
        g.caixa((0, 0, 1.1 + 1.3), (2.44, 6.06, 2.59), mat(f"carga_agv_{carga}", CARGA[carga % len(CARGA)], rug=0.6, metal=0.3))
    return g.objeto(nome, col)


def circuito_veiculos(ctx, nome, pontos, modelos, chegadas, vel=9.0, z=None):
    """Veículos em fila num circuito fechado (curva poligonal), cada um a aparecer no seu frame."""
    col = ctx.col("vida")
    z = L.Z0 if z is None else z
    cur = mover.curva(f"rota_{nome}", [(x, y, z) for x, y in pontos], col, fechada=True)
    comp = sum((Vector(b) - Vector(a)).length for a, b in zip(pontos, pontos[1:] + pontos[:1]))
    periodo = comp / vel * ctx.fps
    n = len(modelos)
    for i, (o, f) in enumerate(zip(modelos, chegadas)):
        mover.circuito(o, cur, periodo, fase=i / n)
        if f > 0:
            mover.visivel(o, f)
    return cur


def camioes(ctx):
    F = ctx.F
    col = ctx.col("vida")
    r = random.Random(21)
    # lugar 1: volta ao armazém (cabines na cor do grupo)
    pts = [(-107.0, 37.0), (-57.0, 37.0), (-57.0, 94.0), (-107.0, 94.0)]
    ms = [camiao(f"camiao_lugar1_{i}", col, util.hex_rgb(ctx.cores["lugar1"])[:3], r.choice(CARGA), i) for i in range(6)]
    circuito_veiculos(ctx, "lugar1", pts, ms, [0, 0, 0, F("m02", 8.0), F("m03", 8.0), F("m07", 9.0)], vel=10.0)
    # fevereiro: começa um vaivém de camiões entre o armazém (lugar 1) e o pátio da grua principal (lugar 3)
    pts = [(-58.0, 36.0), (-23.5, 36.0), (-23.5, 7.0), (-58.0, 7.0)]
    ms = [camiao(f"camiao_lugar3_{i}", col, util.hex_rgb(ctx.cores["lugar3"])[:3], r.choice(CARGA), 10 + i) for i in range(3)]
    circuito_veiculos(ctx, "lugar1_lugar3", pts, ms, [F("m02", 8.0), F("m02", 9.5), F("m02", 11.0)], vel=8.0)
    # volta grande: estrada interior, rua do pórtico de leitura (agosto), estrada de trás
    pts = [(-112.0, 41.0), (62.0, 41.0), (62.0, 98.0), (-112.0, 98.0)]
    cores = [(0.85, 0.85, 0.85), (0.15, 0.3, 0.6), (0.7, 0.15, 0.1), (0.2, 0.2, 0.22), (0.9, 0.9, 0.9), (0.15, 0.45, 0.3), (0.6, 0.6, 0.6), (0.85, 0.5, 0.1), (0.2, 0.3, 0.5), (0.75, 0.75, 0.78)]
    ms = [camiao(f"camiao_{i}", col, cores[i], r.choice(CARGA), 30 + i) for i in range(10)]
    chegadas = [0, 0, 0, F("m01", 2.0), F("m03", 2.0), F("m05", 2.0), F("m07", 9.0), F("m08", 0.5), F("m09", 2.0), F("m11", 0.5)]
    circuito_veiculos(ctx, "geral", pts, ms, chegadas, vel=11.0)
    # dezembro: as primeiras carrinhas (na cor do grupo do lugar 6) saem do terminal novo pela entrada da obra,
    # seguem pelo cais e sobem pela rua do pórtico de leitura
    cor_v = util.hex_rgb(ctx.cores["lugar6"])[:3]
    e = L.ENTRADA_OBRA
    rota = [(e.x, 12.0, L.Z0), (e.x, 2.6, L.Z0), (66.0, 2.6, L.Z0), (66.0, 38.0, L.Z0), (65.0, 44.0, L.Z0), (65.0, 94.0, L.Z0)]
    for i in range(5):
        v = Malha()
        cor = mat("carrinha_lugar6", cor_v, rug=0.4, metal=0.3)
        v.bloco(-1.0, 1.0, -2.4, 1.6, 0.4, 2.5, cor)
        v.bloco(-1.0, 1.0, 1.6, 2.6, 0.4, 1.8, cor)
        v.bloco(-0.95, 0.95, 2.0, 2.62, 1.2, 1.75, mat("vidro_carro", (0.05, 0.07, 0.09), rug=0.05))
        v.bloco(-0.8, -0.5, 2.6, 2.64, 0.8, 1.0, mat_luz("farol_carro", (1.0, 0.92, 0.75), 20.0, noite=True, base=0.5))
        v.bloco(0.5, 0.8, 2.6, 2.64, 0.8, 1.0, mat_luz("farol_carro", (1.0, 0.92, 0.75), 20.0, noite=True, base=0.5))
        for y in (-1.6, 1.6):
            for sx in (-1, 1):
                v.cilindro((sx * 0.95, y, 0.35), 0.35, 0.25, mat("pneu", (0.03, 0.03, 0.03)), seg=8, eixo="X")
        o = v.objeto(f"carrinha_{i}", col)
        f0 = F("m12", 1.5 + i * 1.6)
        f1 = f0 + round(12 * ctx.fps)
        mover.ao_longo(o, rota, f0, f1, ease=False)
        mover.visivel(o, f0, f1)


def robos(ctx):
    """Robôs da doca automática (lugar 2): um em janeiro, seis em fevereiro, doze em maio."""
    F = ctx.F
    col = ctx.col("vida")
    cor = ctx.cores["lugar2"]
    p = ctx.patios["lugar2"]
    x1 = p["x0"] + p["baias"] * L.PASSO_X
    pts = [(p["x0"] - 2.0, 6.0), (x1 + 2.0, 6.0), (x1 + 2.0, 12.5), (p["x0"] - 2.0, 12.5)]
    ms = [agv(f"agv_{i}", col, cor, carga=(i if i % 2 == 0 else None)) for i in range(12)]
    fev = F("m02", 2.0)
    chegadas = [0] + [fev + i * 8 for i in range(5)] + [F("m05", 3.0) + i * 12 for i in range(6)]
    circuito_veiculos(ctx, "agv", pts, ms, chegadas, vel=7.0)
    # maio: os novos robôs saem da oficina pela porta grande
    porta = ctx.oficina_porta
    for i in range(6):
        o = agv(f"agv_novo_{i}", col, cor)
        f0 = F("m05", 1.6) + i * 14
        f1 = f0 + round(5.0 * ctx.fps)
        mover.ao_longo(o, [(porta.x, porta.y + 4, L.Z0), (porta.x, porta.y - 4, L.Z0), (porta.x + 6 + i * 3, 48.0, L.Z0), (porta.x + 8 + i * 4, 34.0, L.Z0)], f0, f1)
        mover.visivel(o, f0, f1 + 1)


def pessoas(ctx):
    """Gente de colete a andar pelo cais (mais gente à medida que o porto cresce) e grupos parados."""
    F = ctx.F
    col = ctx.col("gente")
    modelos = gente.variedade("trabalho", n=10, trabalho=True)
    civis = gente.variedade("civis", n=8)
    r = random.Random(31)
    percursos = [
        [(-160, 3.5), (-60, 3.5), (-60, 6.5), (-160, 6.5)],
        [(-56, 3.0), (60, 3.0), (60, 4.3), (-56, 4.3)],
        [(-125, 32.8), (-20, 32.8), (-20, 33.8), (-125, 33.8)],
        [(-117, 30), (-117, 92), (-115.5, 92), (-115.5, 30)],
        [(-52, 34), (-52, 92), (-50.5, 92), (-50.5, 34)],
        [(-44, 55), (-17, 55), (-17, 56.5), (-44, 56.5)],
        [(24.5, 44), (24.5, 92), (26, 92), (26, 44)],
    ]
    curvas = [mover.curva(f"rota_gente_{i}", [(x, y, L.Z0) for x, y in p], col, fechada=True) for i, p in enumerate(percursos)]
    comps = [sum((Vector(b) - Vector(a)).length for a, b in zip(p, p[1:] + p[:1])) for p in percursos]
    meses = [c["inicio"] for c in ctx.cena["cenas"] if c["mes"] is not None]
    n = 0
    for i, cur in enumerate(curvas):
        for k in range(7):
            me = r.choice(modelos)
            o = gente.pessoa(f"pessoa_{n:03d}", me, col)
            vel = r.uniform(1.2, 1.6)
            mover.circuito(o, cur, comps[i] / vel * ctx.fps, fase=r.random())
            gente.andar(o, r.random())
            # aparecem ao longo do ano: o porto ganha gente
            m = min(11, int(k * 1.7 + r.random() * 2))
            if k > 1:
                mover.visivel(o, meses[m])
            n += 1
    # grupos parados a conversar junto aos pátios
    for (x, y), k in (((-90, 33), 3), ((-40, 8), 2), ((5, 36), 3), ((25, 47), 2), ((-133, 49.5), 3), ((60, 24), 3)):
        for j in range(k):
            a = 2 * math.pi * j / k
            o = gente.pessoa(f"grupo_{n:03d}", r.choice(modelos), col, (x + 1.1 * math.cos(a), y + 1.1 * math.sin(a), L.Z0), yaw=a + math.pi / 2)
            n += 1
    # dezembro: festa à porta do terminal novo
    pt = ctx.patios["lugar6"]
    for j in range(26):
        x = pt["x0"] + r.uniform(-2, 34)
        y = r.uniform(5.0, 11.0)
        o = gente.pessoa(f"festa_{j:02d}", r.choice(civis + modelos), col, (x, y, L.Z0), yaw=r.uniform(-0.6, 0.6) + math.pi)
        mover.visivel(o, F("m11", 21.0))
    print(f"  {n + 26} pessoas", flush=True)


def gaivotas(ctx):
    col = ctx.col("vida")
    branco = mat("gaivota", (0.92, 0.92, 0.9), rug=0.7)
    cinza = mat("gaivota_asa", (0.55, 0.57, 0.6), rug=0.7)
    r = random.Random(41)
    for i in range(14):
        raiz = vazio(f"gaivota_{i}", col)
        g = Malha()
        g.esfera((0, 0, 0), 0.22, branco, seg=8, esc=(0.8, 2.2, 0.8))
        corpo = g.objeto(f"gaivota_{i}_corpo", col, raiz)
        asas = []
        for s in (-1, 1):
            a = vazio(f"gaivota_{i}_asa_{s}", col, raiz)
            ga = Malha()
            ga.poligono([(0, 0.15, 0), (s * 1.1, -0.1, 0.05), (s * 0.9, -0.35, 0.0), (0, -0.2, 0)] if s > 0 else [(0, -0.2, 0), (s * 0.9, -0.35, 0.0), (s * 1.1, -0.1, 0.05), (0, 0.15, 0)], cinza)
            ga.objeto(f"gaivota_{i}_asa_m_{s}", col, a)
            per = r.uniform(14, 20)
            ph = r.uniform(0, per)
            fc = util.animar(a, "rotation_euler", [ph, ph + per / 2, ph + per], [s * 0.5, -s * 0.35, s * 0.5], index=1, interp="BEZIER")
            fc.modifiers.new("CYCLES")
        cx, cy = r.uniform(-150, 120), r.uniform(-120, 40)
        rad = r.uniform(25, 60)
        h = r.uniform(14, 38)
        pts = [(cx + rad * math.cos(2 * math.pi * k / 10), cy + rad * 0.7 * math.sin(2 * math.pi * k / 10), h + r.uniform(-3, 3)) for k in range(10)]
        cur = mover.curva(f"rota_gaivota_{i}", pts, col, fechada=True, suave=True)
        mover.circuito(raiz, cur, rad * 6.3 / 9.0 * ctx.fps, fase=r.random())


def construir(ctx):
    camioes(ctx)
    robos(ctx)
    pessoas(ctx)
    gaivotas(ctx)
