# Gente e bichos: a equipa chega de carrinha na abertura e levanta o arco; um cão corre pelo terreno; visitantes
# que vão chegando ao longo do ano (poucos e de casaco em janeiro, uma multidão em novembro), crianças mascaradas
# no Carnaval, crianças com balões, filas nas diversões, guarda-chuvas em novembro, malabarista em maio, pombos.

import math
import random

import bpy
from mathutils import Vector

from comum import gente, mover
from comum.geo import Malha, mat, vazio
from rc import util

from . import layout as L
from .camara import PLANOS
from .efeitos import oscilar

MESES = ["m01", "m02", "m03", "m04", "m05", "m06", "m07", "m08", "m09", "m10", "m11", "m12"]
# visitantes a andar que se juntam em cada mês (acumulam)
NOVOS = [10, 12, 10, 10, 14, 12, 14, 14, 12, 12, 18, 10]
INVERNO = [(0.2, 0.22, 0.3), (0.35, 0.2, 0.18), (0.15, 0.15, 0.17), (0.5, 0.45, 0.4), (0.3, 0.35, 0.28), (0.55, 0.15, 0.15)]
VERAO = [(0.95, 0.85, 0.75), (0.3, 0.6, 0.9), (0.95, 0.45, 0.4), (0.98, 0.8, 0.3), (0.45, 0.8, 0.5), (0.95, 0.95, 0.95), (0.85, 0.5, 0.75)]


def chegada(ctx):
    """Abertura: três carrinhas chegam pela estrada; a equipa salta cá para fora e levanta o arco."""
    F = ctx.F
    col = ctx.col("vida")
    cores = [(0.95, 0.95, 0.93), (0.85, 0.2, 0.18), (0.2, 0.42, 0.7)]
    preto = mat("pneu", (0.05, 0.05, 0.05), rug=0.8)
    vidro = mat("carrinha_vidro", (0.05, 0.07, 0.1), rug=0.05, **{"Coat Weight": 1.0})
    for k, cc in enumerate(cores):
        g = Malha()
        m = mat(f"carrinha_{k}", cc, rug=0.35, metal=0.2)
        g.bloco(-1.1, 1.1, -2.8, 1.6, 0.45, 2.6, m)
        g.bloco(-1.05, 1.05, 1.6, 2.7, 0.45, 1.7, m)
        g.bloco(-1.0, 1.0, 1.55, 1.62, 1.75, 2.45, vidro)
        g.bloco(-1.0, 1.0, 2.68, 2.72, 0.9, 1.6, vidro)
        for sy in (-1.8, 1.9):
            g.cilindro((-1.15, sy, 0.42), 0.42, 2.3, preto, seg=12, eixo="X")
        # reboque com caixas
        g.bloco(-1.1, 1.1, -7.4, -3.2, 0.6, 0.85, mat("reboque", (0.3, 0.3, 0.32), metal=0.5))
        for i in range(4):
            g.caixa((0.45 * (1 if i % 2 else -1), -6.6 + 0.9 * (i // 2) * 2, 1.35), (0.85, 0.85, 1.0), mat("caixa_0", (0.62, 0.45, 0.28)))
        g.cilindro((-1.15, -5.3, 0.4), 0.4, 2.3, preto, seg=12, eixo="X")
        o = g.objeto(f"carrinha_{k}", col)
        para = Vector((-26.0 + 10.0 * k, -78.0, L.Z0))
        inicio = Vector((-260.0 - 30 * k, -78.0, L.Z0))
        f0 = F("abertura", 0.4) + k * 20
        mover.ao_longo(o, [inicio, para], f0, F("abertura", 6.0) + k * 14, passo=2)
        mover.visivel(o, 0, F("m01", 0.0))
    # a equipa: seis de fato-macaco à volta do arco (de pé, depois de saltarem das carrinhas)
    for i in range(6):
        me = gente.modelo(f"equipa_arco_{i}", (0.12, 0.26, 0.42), (0.12, 0.26, 0.42), gente.PELES[i % 4], chapeu=None, altura=1.65 + 0.04 * (i % 4))
        x = L.ARCO.x + (-7.0 + 2.8 * i)
        o = gente.pessoa(f"equipa_arco_{i}", me, col, (x, L.ARCO.y - 2.5 - (i % 2) * 1.2, L.Z0), yaw=0.0)
        a = F("abertura", 6.4) + i * 4
        util.animar(o, "location", [0, a, a + 24], [-74.0, -74.0, L.ARCO.y - 2.5 - (i % 2) * 1.2], index=1, interp="BEZIER")
        mover.visivel(o, a, F("m01", 0.0))


def cao(ctx):
    F = ctx.F
    col = ctx.col("vida")
    m = mat("cao", (0.65, 0.45, 0.25), rug=0.8)
    g = Malha()
    g.esfera((0, 0, 0.45), 0.22, m, seg=10, esc=(0.75, 1.7, 0.8))
    g.esfera((0, 0.45, 0.65), 0.14, m, seg=8, esc=(0.9, 1.3, 0.9))
    for sx in (-0.1, 0.1):
        for sy in (-0.25, 0.25):
            g.tubo((sx, sy, 0.35), (sx, sy, 0.0), 0.04, m, seg=4)
    g.tubo((0, -0.35, 0.5), (0, -0.55, 0.75), 0.03, m, seg=4)
    o = g.objeto("cao", col)
    pts = [Vector((-30, -40, L.Z0)), Vector((-10, -20, L.Z0)), Vector((15, -28, L.Z0)), Vector((30, -5, L.Z0)), Vector((8, 10, L.Z0))]
    mover.ao_longo(o, pts, F("abertura", 1.0), F("abertura", 14.0), passo=2, ease=False)
    oscilar(o, "location", 2, L.Z0 + 0.06, 0.06, 8)


def visitantes(ctx):
    F = ctx.F
    col = ctx.col("gente")
    r = random.Random(23)
    inverno = gente.variedade("inverno", n=10, roupas=INVERNO)
    verao = gente.variedade("verao", n=12, roupas=VERAO)
    criancas = [gente.modelo(f"crianca_{i}", r.choice(VERAO), r.choice([(0.12, 0.15, 0.25), (0.35, 0.35, 0.38)]), r.choice(gente.PELES), altura=r.uniform(1.05, 1.3)) for i in range(6)]
    percursos = [
        [(0, -62), (0, -14), (-30, 0), (-46, 24), (-30, 40), (0, 30), (16, 0), (6, -30)],
        [(-40, -36), (36, -36), (40, -30), (-40, -30)],
        [(0, -12), (40, 56), (60, 40), (76, 18), (40, 0), (14, -6)],
        [(-36, -4), (-52, 30), (-44, 64), (-20, 60), (0, 34), (-20, 12)],
        [(14, 30), (36, 52), (56, 54), (60, 30), (30, 20)],
        [(-14, -22), (14, -22), (18, -2), (-18, -2)],
    ]
    curvas = [mover.curva(f"rota_visitantes_{i}", [(x, y, L.Z0) for x, y in p], col, fechada=True, suave=True) for i, p in enumerate(percursos)]
    comps = [sum((Vector(b) - Vector(a)).length for a, b in zip(p, p[1:] + p[:1])) for p in percursos]
    guarda = mat("guarda_chuva", (0.1, 0.12, 0.2), rug=0.4)
    guardas_cores = [mat(f"guarda_chuva_{i}", c, rug=0.4) for i, c in enumerate([(0.1, 0.12, 0.2), (0.6, 0.12, 0.12), (0.12, 0.35, 0.2), (0.85, 0.75, 0.2)])]
    n = 0
    ctx.visitantes = []
    for mi, novos in enumerate(NOVOS):
        inicio = F(MESES[mi], 0.0)
        for k in range(novos):
            i = r.randrange(len(curvas))
            pool = inverno if mi in (0, 1, 10, 11) else verao
            crianca = r.random() < 0.18
            me = r.choice(criancas) if crianca else r.choice(pool)
            o = gente.pessoa(f"visitante_{n:03d}", me, col)
            vel = r.uniform(0.9, 1.4)
            mover.circuito(o, curvas[i], comps[i] / vel * ctx.fps, fase=r.random())
            gente.andar(o, r.random())
            aparece = inicio + r.randrange(0, 60)
            mover.visivel(o, aparece)
            # guarda-chuva em novembro
            if r.random() < 0.6:
                h = 1.25 if crianca else 1.95
                g = Malha()
                g.cilindro((0, 0, h), 0.6, 0.45, r.choice(guardas_cores), seg=10, raio_topo=0.05)
                g.tubo((0, 0, h - 0.7), (0, 0, h + 0.45), 0.015, guarda, seg=3)
                u = g.objeto(f"guarda_chuva_{n:03d}", col, o)
                mover.visivel(u, max(aparece, F("m11", 0.0)), F("m12", 0.0), recursivo=False)
            # balão de criança (a partir de março)
            if crianca and r.random() < 0.7:
                g = Malha()
                g.esfera((0.25, 0, 2.2), 0.25, mat(f"balao_crianca_{n % 5}", [(0.95, 0.2, 0.25), (0.98, 0.8, 0.15), (0.25, 0.6, 0.98), (0.3, 0.85, 0.45), (0.9, 0.45, 0.85)][n % 5], rug=0.25), seg=10, esc=(1, 1, 1.2))
                g.tubo((0.25, 0, 0.85), (0.25, 0, 1.95), 0.006, guarda, seg=3)
                b = g.objeto(f"balao_crianca_{n:03d}", col, o)
                mover.visivel(b, max(aparece, F("m03", 0.0)), recursivo=False)
            # chapéu de Carnaval (crianças, fevereiro)
            if crianca:
                g = Malha()
                g.cilindro((0, 0, 1.25 if crianca else 1.85), 0.12, 0.35, mat(f"carnaval_{n % 3}", [(0.95, 0.3, 0.6), (0.3, 0.8, 0.95), (0.98, 0.85, 0.2)][n % 3], rug=0.4), seg=8, raio_topo=0.0)
                ch = g.objeto(f"carnaval_{n:03d}", col, o)
                if aparece < F("m03", 0.0):
                    mover.visivel(ch, max(aparece, F("m02", 0.0)), F("m03", 0.0), recursivo=False)
                else:
                    mover.visivel(ch, ctx.n + 10, recursivo=False)
            ctx.visitantes.append(o)
            n += 1
    # gente parada: a ver as diversões e em fila (cada vez mais)
    sitios = [(L.CARROSSEL, 11.0, "m01"), (L.CHOQUE, 9.0, "m02"), (L.ESTACAO + Vector((0, -6, 0)), 3.0, "m01"),
              (L.PALCO + Vector((-9, -10, 0)), 6.0, "m06"), (L.TORRE + Vector((0, -9, 0)), 4.0, "m04"),
              (L.ENTRADA_RODA + Vector((0, -6, 0)), 5.0, "m08"), (L.PREMIOS + Vector((0, -4, 0)), 3.0, "m09"),
              (L.PRACA, 9.0, "m10"), (L.CASA + Vector((0, -11, 0)), 5.0, "m03")]
    parados = 0
    # ninguém fica parado mesmo à frente de uma câmara (ficava uma mancha desfocada no plano)
    cams = [Vector(p["cam"][:2]) for planos in PLANOS.values() for p in planos]
    for c, raio, mes in sitios:
        mi = MESES.index(mes)
        for k in range(10):
            a = r.uniform(-math.pi * 0.9, -math.pi * 0.1)
            d = raio + r.uniform(0.5, 3.5)
            x, y = c.x + d * math.cos(a), c.y + d * math.sin(a)
            if any((Vector((x, y)) - q).length < 5.0 for q in cams):
                continue
            yaw = math.atan2(-(c.x - x), (c.y - y))
            pool = inverno if mi in (0, 1, 10, 11) else verao
            o = gente.pessoa(f"parado_{parados:03d}", r.choice(pool), col, (x, y, L.Z0), yaw=yaw + r.uniform(-0.3, 0.3))
            quando = F(MESES[min(11, mi + k // 3)], r.uniform(0, 8))
            mover.visivel(o, quando)
            parados += 1
    # fila para a roda (assim que o portão abre, em julho) e para os carrinhos (maio)
    for nome, ini, dirv, quando, nfila in (("roda", L.ENTRADA_RODA + Vector((-1.2, -4.0, 0)), Vector((-0.6, -1, 0)), ("m07", 9.6), 14), ("choque", L.CHOQUE + Vector((-9.5, -6.0, 0)), Vector((-1, -0.3, 0)), ("m05", 0.0), 9)):
        for k in range(nfila):
            p = ini + dirv.normalized() * 0.85 * k
            yaw = math.atan2(dirv.x, -dirv.y)
            o = gente.pessoa(f"fila_{nome}_{k:02d}", r.choice(verao), col, (p.x + r.uniform(-0.15, 0.15), p.y, L.Z0), yaw=yaw)
            mover.visivel(o, F(*quando) + k * 6)
    # multidão de dezembro à entrada (a ver cortar a fita) e no fecho (a olhar para o fogo)
    for k in range(40):
        x = L.ARCO.x + r.uniform(-14, 14)
        y = L.ARCO.y + r.uniform(3.0, 14.0)
        if abs(x) < 3.5 and y < L.ARCO.y + 4.5:
            continue
        o = gente.pessoa(f"multidao_{k:02d}", r.choice(inverno), col, (x, y, L.Z0), yaw=math.pi + r.uniform(-0.5, 0.5))
        mover.visivel(o, F("m12", 0.0))
    print(f"  {n} visitantes a andar, {parados} parados", flush=True)


def malabarista(ctx):
    """Maio: malabarista à entrada, com três bolas no ar."""
    F = ctx.F
    col = ctx.col("vida")
    me = gente.modelo("malabarista", (0.85, 0.2, 0.25), (0.15, 0.15, 0.2), gente.PELES[1], chapeu=(0.1, 0.1, 0.1))
    p = L.ARCO + Vector((4.5, 6.0, 0))
    o = gente.pessoa("malabarista", me, col, tuple(p), yaw=math.pi)
    mover.visivel(o, F("m05", 0.0), F("m06", 0.0))
    for k in range(3):
        g = Malha()
        g.esfera((0, 0, 0), 0.12, mat(f"bola_{k}", [(0.98, 0.85, 0.2), (0.25, 0.6, 0.98), (0.95, 0.3, 0.3)][k], rug=0.3), seg=8)
        b = g.objeto(f"malabarismo_{k}", col, loc=(p.x, p.y, 0))
        fc = util.animar(b, "location", [k * 8, k * 8 + 12, k * 8 + 24], [L.Z0 + 1.4, L.Z0 + 3.0, L.Z0 + 1.4], index=2, interp="BEZIER")
        fc.modifiers.new("CYCLES")
        fc = util.animar(b, "location", [k * 8, k * 8 + 24], [p.x - 0.35, p.x + 0.35], index=0)
        fc.modifiers.new("CYCLES")
        mover.visivel(b, F("m05", 0.0), F("m06", 0.0))
    # balão de criança a fugir para o céu
    g = Malha()
    g.esfera((0, 0, 0), 0.3, mat("balao_fuga", (0.95, 0.2, 0.25), rug=0.25), seg=10, esc=(1, 1, 1.2))
    g.tubo((0, 0, -0.3), (0, 0, -1.4), 0.006, mat("fio", (0.05, 0.05, 0.05)), seg=3)
    b = g.objeto("balao_fuga", col)
    a = F("m05", 3.0)
    util.animar_vetor(b, "location", [a, a + 300], [(L.PRACA.x - 4, L.PRACA.y - 8, L.Z0 + 2.2), (L.PRACA.x + 12, L.PRACA.y + 30, L.Z0 + 70)], interp="LINEAR")
    mover.visivel(b, a, a + 300)


def pombos(ctx):
    col = ctx.col("vida")
    cinza = mat("pombo", (0.45, 0.47, 0.52), rug=0.7)
    r = random.Random(4)
    for k in range(10):
        g = Malha()
        g.esfera((0, 0, 0.12), 0.11, cinza, seg=8, esc=(0.8, 1.4, 0.85))
        g.esfera((0, 0.13, 0.22), 0.06, cinza, seg=6)
        x, y = L.PRACA.x + r.uniform(-10, 10), L.PRACA.y + r.uniform(-10, 10)
        o = g.objeto(f"pombo_{k}", col, loc=(x, y, L.Z0))
        o.rotation_euler = (0, 0, r.uniform(0, 6.28))
        oscilar(o, "rotation_euler", 0, 0.15, 0.25, r.randint(14, 26), fase=r.random())


def passaros(ctx):
    """Bandos ao longe (abertura e verão)."""
    col = ctx.col("vida")
    m = mat("passaro", (0.1, 0.1, 0.12), rug=0.8)
    r = random.Random(8)
    for k in range(9):
        raiz = vazio(f"passaro_{k}", col)
        for s in (-1, 1):
            a = vazio(f"passaro_{k}_asa_{s}", col, raiz)
            g = Malha()
            g.poligono([(0, -0.15, 0), (s * 0.9, 0.0, 0), (0, 0.18, 0)], m)
            g.poligono([(0, 0.18, 0), (s * 0.9, 0.0, 0), (0, -0.15, 0)], m)
            g.objeto(f"passaro_{k}_asa_{s}_m", col, a)
            oscilar(a, "rotation_euler", 1, 0.0, s * 0.6, 10, fase=k * 0.13)
        y0 = r.uniform(60, 200)
        z = r.uniform(30, 60)
        fs = [0, ctx.n]
        util.animar(raiz, "location", fs, [-300 + r.uniform(0, 80), 300 + r.uniform(0, 80)], index=0)
        util.animar(raiz, "location", [0], [y0], index=1)
        util.animar(raiz, "location", [0], [z], index=2)
        raiz.rotation_euler = (0, 0, -math.pi / 2)


def construir(ctx):
    chegada(ctx)
    cao(ctx)
    visitantes(ctx)
    malabarista(ctx)
    pombos(ctx)
    passaros(ctx)
