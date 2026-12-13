# Os edifícios da colónia, cada um com o seu momento:
#   nave da equipa: desce na abertura, pousa no meio de uma nuvem de pó e baixa a rampa;
#   módulo dos quartos: janelas acesas, aparece a seguir à aterragem;
#   lugar 1, armazém (janeiro), com o nome do grupo; pista das naves de carga; caixas por lote (março); um anel de
#     sete silos (outubro); um cabo de dados até ao reator (fevereiro);
#   lugar 4, observatório: em março a cúpula abre-se, o telescópio sobe e acendem-se os ecrãs dos gráficos;
#   lugar 2, estufas (janeiro e março) e a oficina dos robôs (maio), com o nome do grupo;
#   lugar 3, reator: em outubro a grua tira o núcleo velho e uma nave de carga baixa um novo, sem a luz se apagar;
#   lugar 5, torre de comunicações: em abril a antena grande vira-se para a Terra e liga-se num feixe de luz.

import math
import random

import bpy
from mathutils import Vector

from comum import mover
from comum.geo import Malha, mat, mat_luz, vazio
from rc import util

from . import layout as L
from .ceu import TERRA_DIR
from .efeitos import crescer, emissao, letreiro, surgir, texto

LARANJA = util.hex_rgb("#FF5B3A")[:3]


def mats():
    return dict(
        branco=mat("casco_branco", (0.84, 0.84, 0.82), rug=0.38, metal=0.15),
        cinza=mat("casco_cinza", (0.5, 0.5, 0.52), rug=0.45, metal=0.4),
        escuro=mat("casco_escuro", (0.1, 0.1, 0.11), rug=0.4, metal=0.7),
        laranja=mat("casco_laranja", LARANJA, rug=0.45),
        vidro=vidro(),
    )


def vidro():
    m = bpy.data.materials.get("vidro_estufa")
    if m:
        return m
    m = util.material("vidro_estufa", (0.75, 0.85, 0.9, 1), rug=0.06, alpha=0.18, **{"Coat Weight": 0.5})
    m.surface_render_method = "BLENDED"
    return m


def luz(nome, tipo, loc, energia, cor=(1.0, 0.85, 0.65), col=None, raio=0.5, pai=None):
    ld = bpy.data.lights.new(nome, tipo)
    ld.energy = energia
    ld.color = cor
    ld.shadow_soft_size = raio
    o = bpy.data.objects.new(nome, ld)
    (col or bpy.context.scene.collection).objects.link(o)
    o.location = loc
    if pai:
        o.parent = pai
    return o


# ---------------------------------------------------------------- nave da equipa


def nave(ctx):
    F = ctx.F
    col = ctx.col("nave")
    m = mats()
    raiz = vazio("nave", col, loc=tuple(L.NAVE))
    janela = mat_luz("nave_janelas", (1.0, 0.82, 0.55), 6.0)
    g = Malha()
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        c, s = math.cos(a), math.sin(a)
        pe = Vector((7.4 * c, 7.4 * s, 0.35))
        g.tubo((3.9 * c, 3.9 * s, 5.0), pe, 0.3, m["escuro"], seg=8)
        g.tubo((4.0 * c, 4.0 * s, 2.6), pe, 0.2, m["escuro"], seg=8)
        g.cilindro((pe.x, pe.y, 0.0), 1.1, 0.35, m["escuro"], seg=14)
    g.cilindro((0, 0, 2.4), 4.2, 9.0, m["branco"], seg=40)
    g.cilindro((0, 0, 6.2), 4.26, 1.0, m["laranja"], seg=40)
    g.cilindro((0, 0, 7.6), 4.24, 0.25, m["laranja"], seg=40)
    g.cilindro((0, 0, 11.4), 4.2, 5.6, m["branco"], seg=40, raio_topo=1.3)
    g.cilindro((0, 0, 17.0), 1.3, 0.9, m["cinza"], seg=24, raio_topo=0.3)
    g.cilindro((0, 0, 0.5), 2.3, 1.9, m["escuro"], seg=24, raio_topo=1.1)
    for k in range(12):
        a = 2 * math.pi * (k + 0.5) / 12
        if abs(math.sin(a) + 1) < 0.2:
            continue  # por cima da rampa
        g.caixa((4.18 * math.cos(a), 4.18 * math.sin(a), 9.2), (0.25, 1.0, 0.8), janela, rot=a)
    # porta (interior iluminado), virada a sul, atrás da rampa
    g.bloco(-1.3, 1.3, -4.27, -4.0, 2.6, 5.6, mat_luz("nave_porta", (1.0, 0.85, 0.6), 4.0))
    g.objeto("nave_m", col, raiz)
    # rampa (dobradiça por baixo da porta)
    dob = vazio("nave_rampa_dob", col, raiz, loc=(0, -4.2, 2.6))
    g = Malha()
    g.poligono([(-1.25, 0, 0), (1.25, 0, 0), (1.25, -6.2, 0), (-1.25, -6.2, 0)], m["cinza"])
    g.bloco(-1.25, 1.25, -6.2, 0.0, -0.18, 0.0, m["cinza"])
    for sx in (-1.25, 1.25):
        g.bloco(sx - 0.06, sx + 0.06, -6.2, 0.0, 0.0, 0.35, m["laranja"])
    g.objeto("nave_rampa", col, dob)
    aberta = math.asin(2.6 / 6.2)
    util.animar(dob, "rotation_euler", [0, F("abertura", 10.2), F("abertura", 11.8)], [math.radians(-90), math.radians(-90), aberta], index=0, interp="BEZIER")
    # descida: chega do céu e pousa aos 8,5 s
    pousa = F("abertura", 8.5)
    fs = [0, F("abertura", 3.0), F("abertura", 6.0), pousa]
    zs = [L.NAVE.z + 160.0, L.NAVE.z + 70.0, L.NAVE.z + 18.0, L.NAVE.z]
    util.animar(raiz, "location", fs, zs, index=2, interp="BEZIER")
    util.animar(raiz, "rotation_euler", [0, pousa], [0.25, 0.0], index=2, interp="BEZIER")
    # chama dos motores e luz por baixo
    g = Malha()
    g.cilindro((0, 0, -9.0), 0.2, 9.0, mat_luz("nave_chama", (1.0, 0.7, 0.35), 40.0), seg=16, raio_topo=1.9)
    chama = g.objeto("nave_chama", col, raiz, loc=(0, 0, 0.5))
    util.animar(chama, "scale", [0, F("abertura", 6.0), pousa - 3, pousa + 4], [1.0, 1.0, 0.35, 0.0], index=2, interp="BEZIER")
    mover.visivel(chama, 0, pousa + 5)
    lz = luz("nave_luz_motor", "POINT", (0, 0, -3.0), 0.0, (1.0, 0.6, 0.3), col, raio=2.0, pai=raiz)
    util.animar(lz.data, "energy", [0, F("abertura", 6.0), pousa, pousa + 6], [300000.0, 200000.0, 60000.0, 0.0], interp="BEZIER")
    ctx.nave = raiz
    ctx.nave_pousa = pousa


# ---------------------------------------------------------------- módulo dos quartos


def quartos(ctx):
    F = ctx.F
    col = ctx.col("quartos")
    m = mats()
    q = L.QUARTOS
    meia = L.QUARTOS_L / 2
    acesa = mat_luz("janelas_quartos", (1.0, 0.8, 0.5), 5.0)
    g = Malha()
    z = 3.4
    g.cilindro((q.x - meia, q.y, z), 3.0, L.QUARTOS_L, m["branco"], seg=32, eixo="X")
    for sx in (-1, 1):
        g.esfera((q.x + sx * meia, q.y, z), 3.0, m["branco"], seg=24, esc=(0.45, 1.0, 1.0))
    g.cilindro((q.x - meia + 2, q.y, z), 3.04, 0.6, m["laranja"], seg=32, eixo="X")
    g.cilindro((q.x + meia - 2.6, q.y, z), 3.04, 0.6, m["laranja"], seg=32, eixo="X")
    for k in range(5):
        x = q.x - meia + 3 + k * (L.QUARTOS_L - 6) / 4
        g.bloco(x - 0.4, x + 0.4, q.y - 2.6, q.y + 2.6, 0.0, 1.4, m["cinza"])
    passo = (L.QUARTOS_L - 6) / (L.JANELAS - 1)
    for i in range(L.JANELAS):
        x = q.x - meia + 3 + i * passo
        g.caixa((x, q.y - 2.86, z + 0.3), (1.9, 0.3, 1.5), m["escuro"])
        g.caixa((x, q.y - 2.98, z + 0.3), (1.5, 0.2, 1.15), acesa)
    # escotilha na ponta leste
    g.cilindro((q.x + meia + 1.0, q.y, z - 1.3), 1.2, 0.6, m["escuro"], seg=20, eixo="X")
    o = g.objeto("quartos", col)
    surgir(o, F("abertura", 13.0), dur=14)
    o.location = tuple(q)
    for v in o.data.vertices:
        v.co -= q


# ---------------------------------------------------------------- lugar 1: armazém, pista, silos


def armazem(ctx):
    F = ctx.F
    col = ctx.col("lugar1")
    m = mats()
    a = L.ARMAZEM
    hx, hy, h = L.ARMAZEM_L / 2, L.ARMAZEM_P / 2, 6.0
    ouro = mat("lugar1_faixa", ctx.cores["lugar1"], rug=0.4, metal=0.3)
    interior = mat_luz("armazem_dentro", (1.0, 0.85, 0.6), 2.5)
    raiz = vazio("armazem", col, loc=tuple(a))
    g = Malha()
    g.bloco(-hx, hx, -hy, hy, 0.0, h, m["branco"])
    n = 14

    def arco(i):
        t = -1 + 2 * i / n
        return hy * t, h + 3.2 * (1 - t * t)

    g.grelha(1, n, lambda i, j: (-hx if i == 0 else hx, arco(j)[0], arco(j)[1]), m["cinza"], liso=True)
    for sx in (-hx, hx):
        pts = [(sx, arco(j)[0], arco(j)[1]) for j in range(n + 1)]
        g.poligono(pts if sx > 0 else list(reversed(pts)), m["branco"])
    g.bloco(-hx - 0.05, hx + 0.05, -hy - 0.06, -hy + 0.2, h - 1.0, h - 0.4, ouro)
    g.bloco(-5.0, 5.0, -hy - 0.08, -hy + 0.1, 0.0, 4.6, interior)
    g.bloco(-5.4, 5.4, -hy - 0.2, -hy, 4.6, 5.0, m["escuro"])
    g.objeto("armazem_m", col, raiz)
    nome = letreiro(ctx, "lugar1")
    if nome:
        texto("armazem_letras", nome, col, (0, -hy - 0.2, h + 0.25), 1.7, ouro, pai=raiz, largura=2 * hx - 3.0)
    luz("armazem_luz", "AREA", (0, -hy - 3.0, 4.0), 1500.0, (1.0, 0.85, 0.6), col, raio=4.0, pai=raiz).rotation_euler = (math.radians(70), 0, 0)
    crescer(raiz, F("m01", 8.4), F("m01", 10.4))
    # pista das naves de carga
    p = L.PISTA
    g = Malha()
    g.cilindro((p.x, p.y, 0.0), 11.0, 0.12, mat("pista", (0.22, 0.21, 0.22), rug=0.7), seg=48)
    amarelo = mat_luz("pista_marcas", ctx.cores["lugar1"], 1.5)
    for k in range(24):
        ang = 2 * math.pi * k / 24
        g.caixa((p.x + 9.6 * math.cos(ang), p.y + 9.6 * math.sin(ang), 0.14), (0.5, 1.6, 0.04), amarelo, rot=ang)
    luzes = mat_luz("pista_luzes", (1.0, 0.75, 0.3), 12.0, noite=True, base=4.0)
    for k in range(8):
        ang = 2 * math.pi * k / 8
        g.esfera((p.x + 11.3 * math.cos(ang), p.y + 11.3 * math.sin(ang), 0.3), 0.3, luzes, seg=8)
    o = g.objeto("pista", col)
    mover.visivel(o, F("m01", 7.9))
    # março: caixas por lote, dos dois lados da porta (cada lote com a sua etiqueta de cor)
    r = random.Random(4)
    cores_lote = [(0.95, 0.3, 0.3), (0.3, 0.7, 0.95), (0.35, 0.85, 0.45), (0.95, 0.85, 0.3), (0.8, 0.45, 0.9)]
    caixa_m = mat("caixa_carga", (0.62, 0.46, 0.28), rug=0.8)
    k = 0
    for lado in (-1, 1):
        for fila in range(2):
            for col_i in range(3):
                x = a.x + lado * (7.5 + col_i * 2.6)
                y = a.y - hy - 1.3 - fila * 2.1
                alt = r.randint(1, 3)
                g = Malha()
                for nv in range(alt):
                    g.caixa((0, 0, 0.6 + nv * 1.2), (2.0, 2.0, 1.15), caixa_m)
                    g.caixa((0, -1.02, 0.6 + nv * 1.2), (0.9, 0.05, 0.45), mat_luz(f"lote_{k % 5}", cores_lote[k % 5], 2.0))
                o = g.objeto(f"lote_{k:02d}", col, loc=(x, y, 0.0))
                surgir(o, F("m03", 8.9) + k * 3, dur=10)
                k += 1


def silos(ctx):
    """Outubro: o armazém cresce — sete silos iguais à volta de um eixo, ligados ao centro, ao lado do armazém."""
    F = ctx.F
    col = ctx.col("lugar1")
    ouro = mat_luz("silo_faixa", ctx.cores["lugar1"], 6.0)
    branco = mats()["branco"]
    c = L.SILOS
    g = Malha()
    g.cilindro((0, 0, 0), 6.4, 0.3, mats()["cinza"], seg=7)
    g.cilindro((0, 0, 0.3), 1.2, 3.2, branco, seg=16)
    g.cilindro((0, 0, 2.6), 1.25, 0.4, ouro, seg=16)
    base = g.objeto("silos_base", col, loc=tuple(c))
    surgir(base, F("m10", 8.5), dur=10)
    for k in range(7):
        ang = math.pi / 2 + 2 * math.pi * k / 7
        g = Malha()
        g.caixa((0, 0, 1.1), (2.1, 2.1, 2.2), branco)
        g.caixa((0, 0, 1.7), (2.16, 2.16, 0.3), ouro)
        g.tubo((0, 0, 1.0), (-4.3 * math.cos(ang), -4.3 * math.sin(ang), 1.0), 0.12, mats()["cinza"])
        o = g.objeto(f"silo_{k}", col, loc=(c.x + 4.3 * math.cos(ang), c.y + 4.3 * math.sin(ang), 0.3))
        o.rotation_euler = (0, 0, ang)
        surgir(o, F("m10", 9.0) + k * 5, dur=9)


def ligacao(ctx):
    """Fevereiro: o lugar 1 passa a falar com o lugar 3 — um cabo sobre postes do armazém ao reator, com pulsos de
    luz nas cores dos dois."""
    F = ctx.F
    col = ctx.col("lugar1")
    a = Vector((L.ARMAZEM.x + L.ARMAZEM_L / 2 + 1.0, L.ARMAZEM.y - 4.0, 0.0))
    b = Vector((L.REATOR.x - 8.0, L.REATOR.y + 2.0, 0.0))
    meio1 = Vector((-30.0, -6.0, 0.0))
    meio2 = Vector((16.0, -8.0, 0.0))
    pts = [a, meio1, meio2, b]
    tr = mover.Trajeto(pts)
    g = Malha()
    poste = mats()["cinza"]
    cabo = mat_luz("cabo_dados", (0.6, 0.85, 0.8), 0.6)
    s = 0.0
    while s <= tr.comprimento:
        p, _ = tr.em(s)
        g.cilindro((p.x, p.y, 0.0), 0.12, 2.2, poste, seg=6)
        s += 8.0
    for p0, p1 in zip(pts, pts[1:]):
        g.tubo((p0.x, p0.y, 2.2), (p1.x, p1.y, 2.2), 0.1, cabo)
    o = g.objeto("cabo_dados", col)
    crescer(o, F("m02", 7.6), F("m02", 8.6))
    cur = mover.curva("cabo_dados_curva", [(p.x, p.y, 2.2) for p in pts], col, fechada=False)
    for k in range(10):
        g = Malha()
        cor = ctx.cores["lugar1"] if k % 2 == 0 else ctx.cores["lugar3"]
        g.esfera((0, 0, 0), 0.4, mat_luz(f"pulso_dados_{k % 2}", cor, 25.0), seg=8)
        o = g.objeto(f"pulso_dados_{k}", col)
        mover.circuito(o, cur, 5 * ctx.fps, fase=k / 10, sentido=1 if k % 2 == 0 else -1)
        mover.visivel(o, F("m02", 8.4))


# ---------------------------------------------------------------- lugar 4: observatório


def observatorio(ctx):
    F = ctx.F
    col = ctx.col("lugar4")
    m = mats()
    azul = ctx.cores["lugar4"]
    o_ = L.OBSERVATORIO
    raiz = vazio("observatorio", col, loc=tuple(o_))
    g = Malha()
    g.cilindro((0, 0, 0), 6.0, 4.5, m["branco"], seg=40)
    g.cilindro((0, 0, 3.6), 6.05, 0.5, mat("lugar4_faixa", azul, rug=0.4), seg=40)
    g.bloco(-1.2, 1.2, -6.1, -5.6, 0.0, 2.6, m["escuro"])
    g.objeto("observatorio_base", col, raiz)
    # cúpula em duas metades que se abrem para os lados
    for lado in (-1, 1):
        g = Malha()
        nu, nv = 12, 8

        def pt(i, j, lado=lado):
            th = (math.pi / 2 - math.pi * i / nu) if lado > 0 else (math.pi / 2 + math.pi * i / nu)
            ph = math.pi / 2 * j / nv
            return (6.05 * math.cos(ph) * math.cos(th), 6.05 * math.cos(ph) * math.sin(th), 6.05 * math.sin(ph))

        g.grelha(nu, nv, pt, m["branco"])
        meia = g.objeto(f"observatorio_cupula_{lado}", col, raiz, loc=(0, 0, 4.5))
        a0, a1 = F("m03", 0.8), F("m03", 2.8)
        util.animar(meia, "rotation_euler", [0, a0, a1], [0.0, 0.0, lado * math.radians(62)], index=1, interp="BEZIER")
    # telescópio: sobe e inclina-se para norte
    piv = vazio("telescopio_pivo", col, raiz, loc=(0, 0, 1.5))
    g = Malha()
    g.cilindro((0, 0, -1.5), 1.25, 9.0, m["branco"], seg=24)
    g.cilindro((0, 0, 7.5), 1.32, 0.5, mat("lugar4_faixa", azul), seg=24)
    g.cilindro((0, 0, 7.6), 1.05, 0.02, mat_luz("telescopio_lente", (0.6, 0.8, 1.0), 3.0), seg=24)
    g.objeto("telescopio", col, piv)
    s0, s1, s2 = F("m03", 1.6), F("m03", 3.6), F("m03", 5.6)
    util.animar(piv, "location", [0, s0, s1], [1.5, 1.5, 4.8], index=2, interp="BEZIER")
    util.animar(piv, "rotation_euler", [0, s1, s2], [0.0, 0.0, math.radians(-38)], index=0, interp="BEZIER")
    crescer(raiz, F("m01", 1.0), F("m01", 3.0))
    # ecrãs com gráficos: três painéis a sul, acendem-se em março
    tela = mat("ecra_fundo", (0.02, 0.03, 0.05), rug=0.3)
    cores = [(0.3, 0.6, 1.0), (0.35, 0.9, 0.55), (1.0, 0.65, 0.25)]
    for k, (dx, dy, rot) in enumerate(((-9.5, -9.0, 0.35), (0.0, -11.5, 0.0), (9.5, -9.0, -0.35))):
        e = vazio(f"ecra_{k}", col, loc=(o_.x + dx, o_.y + dy, 0.0))
        e.rotation_euler = (0, 0, rot)
        g = Malha()
        for sx in (-2.2, 2.2):
            g.cilindro((sx, 0.1, 0), 0.1, 3.0, m["cinza"], seg=6)
        g.bloco(-2.6, 2.6, 0.0, 0.2, 2.6, 5.6, tela)
        barras = mat_luz(f"ecra_barras_{k}", cores[k], 0.0)
        emissao(barras, [0, F("m03", 4.0), F("m03", 5.0)], [0.0, 0.0, 6.0])
        rr = random.Random(k)
        for b in range(8):
            hb = rr.uniform(0.4, 2.3)
            g.bloco(-2.3 + b * 0.58, -1.95 + b * 0.58, -0.04, 0.0, 2.9, 2.9 + hb, barras)
        # linha do gráfico por cima das barras
        prev = None
        for b in range(12):
            p = (-2.3 + b * 0.42, -0.06, 4.6 + 0.6 * math.sin(b * 0.9 + k))
            if prev:
                g.tubo(prev, p, 0.05, barras, seg=4)
            prev = p
        g.objeto(f"ecra_{k}_m", col, e)
        surgir(e, F("m03", 3.2) + k * 4, dur=10)


# ---------------------------------------------------------------- lugar 2: estufas e oficina dos robôs


def estufa(ctx, nome, c, f0, f1, col):
    m = mats()
    violeta = ctx.cores["lugar2"]
    raiz = vazio(nome, col, loc=tuple(c))
    hx, r = L.ESTUFA_L / 2, L.ESTUFA_R
    g = Malha()
    g.bloco(-hx - 0.4, hx + 0.4, -r - 0.4, r + 0.4, 0.0, 0.4, m["cinza"])
    n = 16

    def arco(j):
        t = math.pi * j / n
        return -r * math.cos(t), 0.4 + r * math.sin(t)

    g.grelha(1, n, lambda i, j: (-hx if i == 0 else hx, arco(j)[0], arco(j)[1]), m["vidro"], liso=True)
    for sx in (-hx, hx):
        pts = [(sx, arco(j)[0], arco(j)[1]) for j in range(n + 1)]
        g.poligono(pts if sx > 0 else list(reversed(pts)), m["vidro"])
    for k in range(11):
        x = -hx + k * (2 * hx) / 10
        for j in range(n):
            y0, z0 = arco(j)
            y1, z1 = arco(j + 1)
            g.tubo((x, y0, z0), (x, y1, z1), 0.09, m["branco"], seg=4)
    terra = mat("estufa_terra", (0.25, 0.14, 0.08), rug=0.95)
    folha = mat("estufa_plantas", (0.18, 0.55, 0.2), rug=0.7, **{"Subsurface Weight": 0.2})
    lamp = mat_luz(f"{nome}_luz_cor", violeta, 10.0)
    for fila in (-3.2, 0.0, 3.2):
        g.bloco(-hx + 1.5, hx - 1.5, fila - 0.8, fila + 0.8, 0.4, 1.0, terra)
        for k in range(16):
            x = -hx + 2.2 + k * (2 * hx - 4.4) / 15
            g.esfera((x, fila + 0.25 * math.sin(k * 2.1), 1.35), 0.55, folha, seg=8, esc=(1.0, 1.0, 0.8))
        g.bloco(-hx + 1.5, hx - 1.5, fila - 0.08, fila + 0.08, 4.0, 4.12, lamp)
    g.objeto(f"{nome}_m", col, raiz)
    luz(f"{nome}_luz", "POINT", (0, 0, 3.5), 2500.0, util.hex_rgb(ctx.cores["lugar2"])[:3], col, raio=3.0, pai=raiz)
    crescer(raiz, f0, f1)
    return raiz


def estufas(ctx):
    F = ctx.F
    col = ctx.col("lugar2")
    estufa(ctx, "estufa", L.ESTUFA, F("m01", 1.6), F("m01", 3.4), col)
    estufa(ctx, "estufa2", L.ESTUFA2, F("m03", 8.8), F("m03", 10.8), col)
    # maio: a oficina dos robôs, um pavilhão aberto a sul, com uma passadeira de onde saem robôs
    m = mats()
    c = L.OFICINA
    raiz = vazio("oficina", col, loc=tuple(c))
    faixa = mat("lugar2_cor", ctx.cores["lugar2"], rug=0.4)
    g = Malha()
    g.bloco(-10.0, 10.0, -5.0, 5.0, 0.0, 0.3, m["cinza"])
    g.bloco(-10.0, 10.0, 4.6, 5.0, 0.3, 6.0, m["branco"])
    for sx in (-10.0, 9.6):
        g.bloco(sx, sx + 0.4, -5.0, 5.0, 0.3, 6.0, m["branco"])
    for k in range(5):
        x0 = -10.0 + k * 4.0
        g.poligono([(x0, -5.0, 6.0), (x0 + 4.0, -5.0, 6.0), (x0 + 4.0, 5.0, 6.0), (x0, 5.0, 7.6)], m["cinza"])
    g.bloco(-10.0, 10.0, -5.1, -4.8, 5.4, 6.0, faixa)
    g.bloco(-8.0, 8.0, -1.0, 1.0, 0.3, 1.1, m["escuro"])  # passadeira
    g.bloco(-8.0, 8.0, -1.05, -0.95, 1.1, 1.2, mat_luz("passadeira_luz", ctx.cores["lugar2"], 6.0))
    g.objeto("oficina_m", col, raiz)
    nome = letreiro(ctx, "lugar2")
    if nome:
        texto("oficina_letras", nome, col, (0, -5.15, 6.25), 0.85, mat_luz("oficina_letreiro", (0.85, 0.8, 1.0), 4.0), pai=raiz, largura=17.0)
    luz("oficina_luz", "AREA", (0, 0, 5.5), 2000.0, (0.85, 0.8, 1.0), col, raio=6.0, pai=raiz)
    crescer(raiz, F("m05", 0.6), F("m05", 2.4))


# ---------------------------------------------------------------- lugar 3: reator


def nucleo(ctx, nome, col, forca=9.0):
    cor = ctx.cores["lugar3"]
    g = Malha()
    g.cilindro((0, 0, 0), 2.2, 6.0, mat_luz(f"{nome}_luz", cor, forca), seg=24)
    for z in (0.2, 2.9, 5.6):
        g.cilindro((0, 0, z), 2.3, 0.35, mats()["cinza"], seg=24)
    g.cilindro((0, 0, 6.0), 0.5, 1.2, mats()["escuro"], seg=8)
    g.esfera((0, 0, 7.4), 0.45, mats()["escuro"], seg=8)
    return g.objeto(nome, col)


def reator(ctx):
    F = ctx.F
    col = ctx.col("lugar3")
    m = mats()
    r = L.REATOR
    turq = mat("lugar3_cor", ctx.cores["lugar3"], rug=0.4)
    raiz = vazio("reator", col, loc=tuple(r))
    g = Malha()
    # parede de contenção baixa (o núcleo vê-se por cima), com anel na cor do grupo
    nseg = 40
    for k in range(nseg):
        a0 = 2 * math.pi * k / nseg
        a1 = 2 * math.pi * (k + 1) / nseg
        p = [(7.0 * math.cos(a0), 7.0 * math.sin(a0)), (7.0 * math.cos(a1), 7.0 * math.sin(a1)), (6.0 * math.cos(a1), 6.0 * math.sin(a1)), (6.0 * math.cos(a0), 6.0 * math.sin(a0))]
        g.prisma(list(reversed(p)), 0.0, 3.2, m["branco"])
    g.cilindro((0, 0, 2.4), 7.05, 0.5, turq, seg=48)
    g.cilindro((0, 0, 0), 6.0, 0.2, m["escuro"], seg=40)
    # tubos para as torres de arrefecimento
    for sx in (-1, 1):
        g.cilindro((sx * 11.0, 2.0, 0), 2.4, 7.0, m["branco"], seg=24, raio_topo=1.8)
        g.cilindro((sx * 11.0, 2.0, 6.2), 2.0, 0.4, turq, seg=24)
        g.tubo((sx * 6.8, 0.8, 1.5), (sx * 9.0, 1.6, 1.5), 0.5, m["cinza"])
    # grua de pórtico por cima do reator (de oeste para leste)
    aco = mat("grua_reator", (0.95, 0.75, 0.2), rug=0.5, metal=0.4)
    for sx in (-9.0, 9.0):
        for sy in (-3.5, 3.5):
            g.tubo((sx, sy, 0), (sx, sy, 15.0), 0.3, aco, seg=6)
    g.trelica((-9.0, 0, 15.6), (19.0, 0, 15.6), 1.4, 1.4, aco, r=0.08)
    g.objeto("reator_m", col, raiz)
    luz("reator_luz", "POINT", (0, 0, 4.0), 6000.0, util.hex_rgb(ctx.cores["lugar3"])[:3], col, raio=2.0, pai=raiz)
    crescer(raiz, F("m01", 4.2), F("m01", 6.0))
    # outubro: a grua tira o núcleo velho (sobe e vai para leste) e uma nave de carga baixa o novo, mais brilhante
    velho = nucleo(ctx, "nucleo_velho", col)
    mover.visivel(velho, F("m01", 4.2))
    novo = nucleo(ctx, "nucleo_novo", col, forca=14.0)
    gancho = vazio("grua_gancho", col, loc=(0, 0, 0))
    g = Malha()
    g.bloco(-1.2, 1.2, -1.2, 1.2, 0.0, 0.6, m["escuro"])
    g.objeto("grua_carro", col, gancho, loc=(0, 0, 0))
    o0, o1, o2, o3 = F("m10", 1.4), F("m10", 3.6), F("m10", 5.4), F("m10", 6.6)
    base = Vector((r.x, r.y, 0.2))
    fs = [0, o0, o1, o2, o3]
    ps = [base, base, base + Vector((0, 0, 7.0)), base + Vector((15.0, 0, 7.0)), base + Vector((15.0, 0, 0.0))]
    util.animar_vetor(velho, "location", fs, [tuple(p) for p in ps], interp="BEZIER")
    util.animar_vetor(gancho, "location", fs, [tuple(p + Vector((0, 0, 7.6))) for p in ps], interp="BEZIER")
    # cabo do gancho até à viga
    g = Malha()
    g.cilindro((0, 0, 0), 0.06, 1.0, m["escuro"], seg=4)
    cabo = g.objeto("grua_cabo", col, gancho, loc=(0, 0, 0.6))
    alt = [15.6 - (p.z + 7.6 + 0.6) for p in ps]
    util.animar(cabo, "scale", fs, alt, index=2, interp="BEZIER")
    # o novo desce pendurado da nave de carga
    n0, n1 = F("m10", 3.0), F("m10", 8.4)
    alto = Vector((r.x - 2.0, r.y - 1.0, 42.0))
    util.animar_vetor(novo, "location", [0, n0, n1], [tuple(alto), tuple(alto), tuple(base)], interp="BEZIER")
    mover.visivel(novo, n0)
    ctx.nucleo_novo = (novo, n0, n1, alto)


# ---------------------------------------------------------------- lugar 5: torre de comunicações


def torre(ctx):
    F = ctx.F
    col = ctx.col("lugar5")
    m = mats()
    t = L.TORRE
    vermelho = mat("lugar5_cor", ctx.cores["lugar5"], rug=0.4)
    raiz = vazio("torre", col, loc=tuple(t))
    g = Malha()
    H = L.TORRE_H
    pts = [(-2.6, -2.6), (2.6, -2.6), (2.6, 2.6), (-2.6, 2.6)]
    for k in range(4):
        x0, y0 = pts[k]
        x1, y1 = pts[(k + 1) % 4]
        g.tubo((x0, y0, 0), (x0 * 0.35, y0 * 0.35, H), 0.18, m["branco"], seg=6)
        for n in range(8):
            z0, z1 = H * n / 8, H * (n + 1) / 8
            s0, s1 = 1 - 0.65 * n / 8, 1 - 0.65 * (n + 1) / 8
            g.tubo((x0 * s0, y0 * s0, z0), (x1 * s1, y1 * s1, z1), 0.07, vermelho if n % 2 else m["branco"], seg=4)
    g.cilindro((0, 0, H), 1.8, 0.4, m["cinza"], seg=16)
    g.cilindro((0, 0, H + 0.4), 0.12, 5.0, m["cinza"], seg=6)
    pratos = ((H * 0.7, 0.4), (H * 0.5, 2.6), (H * 0.85, 4.4))
    for z, ang in pratos:
        d = Vector((math.cos(ang), math.sin(ang), 0.3)).normalized()
        g.tubo(Vector((0, 0, z)), Vector((0, 0, z)) + d * 1.6, 0.12, m["cinza"])
    g.objeto("torre_m", col, raiz)
    for k, (z, ang) in enumerate(pratos):
        d = Vector((math.cos(ang), math.sin(ang), 0.3)).normalized()
        pg = Malha()
        pg.cilindro((0, 0, 0), 0.3, 0.9, m["branco"], seg=20, raio_topo=2.0)
        o = pg.objeto(f"torre_prato_{k}", col, raiz, loc=tuple(Vector((0, 0, z)) + d * 1.8))
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
    luzes = mat_luz("torre_farol", ctx.cores["lugar5"], 30.0)
    farol = Malha()
    farol.esfera((0, 0, 0), 0.35, luzes, seg=8)
    fo = farol.objeto("torre_farol", col, raiz, loc=(0, 0, H + 5.6))
    fc = util.animar(fo, "scale", [0, 14, 16, 40], [1.0, 1.0, 0.001, 0.001], index=0, interp="CONSTANT")
    fc.modifiers.new("CYCLES")
    crescer(raiz, F("m01", 5.0), F("m01", 7.0))
    antena(ctx, col, vermelho)


def antena(ctx, col, vermelho):
    """Abril: a antena grande na base da torre aparece, vira o prato para a Terra e liga-se num feixe de luz."""
    F = ctx.F
    m = mats()
    ant = vazio("antena", col, loc=tuple(L.ANTENA))
    g = Malha()
    g.cilindro((0, 0, 0), 0.25, 3.2, m["cinza"], seg=8)
    g.bloco(-0.8, 0.8, -0.5, 0.5, 0.0, 1.2, m["escuro"])
    g.objeto("antena_poste", col, ant)
    piv = vazio("antena_pivo", col, ant, loc=(0, 0, 3.3))
    g = Malha()
    g.cilindro((0, 0, 0), 0.25, 0.8, vermelho, seg=20, raio_topo=2.2)
    g.cilindro((0, 0, 0.3), 0.08, 2.0, m["cinza"], seg=6)
    g.objeto("antena_prato", col, piv)
    # o eixo do prato (z local) passa de quase deitado, virado a sul, para a direção da Terra
    d = TERRA_DIR
    alfa = math.acos(d.z)
    gama = math.atan2(d.x, -d.y)
    a0, a1 = F("m04", 10.2), F("m04", 11.8)
    util.animar(piv, "rotation_euler", [0, a0, a1], [math.radians(80), math.radians(80), alfa], index=0, interp="BEZIER")
    util.animar(piv, "rotation_euler", [0, a0, a1], [0.0, 0.0, gama], index=2, interp="BEZIER")
    # feixe até ao céu
    g = Malha()
    g.cilindro((0, 0, 0), 0.25, 1200.0, mat_luz("feixe_antena", ctx.cores["lugar5"], 14.0), seg=10, raio_topo=5.0)
    feixe = g.objeto("feixe_antena", col, piv, loc=(0, 0, 1.0))
    util.animar(feixe, "scale", [0, a1, a1 + 40], [0.0, 0.0, 1.0], index=2, interp="BEZIER")
    mover.visivel(feixe, a1, F("m05", 0.0))
    surgir(ant, F("m04", 8.6), dur=12)


def construir(ctx):
    nave(ctx)
    quartos(ctx)
    armazem(ctx)
    silos(ctx)
    ligacao(ctx)
    observatorio(ctx)
    estufas(ctx)
    reator(ctx)
    torre(ctx)
