# Entrada, roulotes e o que vai chegando ao parque ao longo do ano:
#   abertura: arco com o ano (a equipa levanta-o; acende-se a primeira fiada de lâmpadas), bilheteira, geradores velhos;
#   janeiro: geradores novos, cancela com cartão e placar na bilheteira, roulote da comida com a bicicleta de entregas;
#   abril: cartaz do grupo do lugar 2; agosto: leitor de bilhetes e cartazes coloridos à fila da roda;
#   setembro: barraca de prémios e fios de luz da roda para todo o lado; outubro: quiosque das pulseiras;
#   novembro: letreiro "BEM-VINDOS" à entrada; dezembro: mercado de Natal, árvore, fita, placar e mapa.

import math
import random

import bpy
from mathutils import Vector

from comum import gente, mover
from comum.geo import Malha, mat, mat_luz, vazio
from rc import util

from . import layout as L
from .efeitos import crescer, emissao, letreiro, oscilar, sumir, surgir, texto
from .luzes import entregas_geradores


def fio_lampadas(g, a, b, n, flecha, m, r=0.14):
    """Lâmpadas penduradas num fio entre a e b (catenária simples)."""
    a, b = Vector(a), Vector(b)
    pts = []
    for k in range(n + 1):
        u = k / n
        p = a.lerp(b, u)
        p.z -= flecha * 4 * u * (1 - u)
        pts.append(p)
    for p, q in zip(pts, pts[1:]):
        g.tubo(p, q, 0.02, mat("fio", (0.05, 0.05, 0.05), rug=0.6), seg=3)
    for p in pts[1:-1]:
        g.esfera(tuple(p - Vector((0, 0, 0.12))), r, m, seg=6)
    return pts


def arco(ctx):
    F = ctx.F
    col = ctx.col("entrada")
    a = L.ARCO
    vermelho = mat("arco_vermelho", (0.85, 0.18, 0.15), rug=0.4)
    branco = mat("arco_branco", (0.96, 0.94, 0.9), rug=0.4)
    ouro = mat("arco_ouro", (0.95, 0.72, 0.28), rug=0.25, metal=0.9)
    luz = mat_luz("arco_lampadas", (1.0, 0.82, 0.5), 0.0)
    raiz = vazio("arco", col, loc=tuple(a))
    g = Malha()
    for s in (-1, 1):
        for k in range(8):
            g.cilindro((s * 8.0, 0, k * 1.0), 0.65, 1.0, vermelho if k % 2 == 0 else branco, seg=16)
        g.esfera((s * 8.0, 0, 8.6), 0.8, ouro, seg=12)
    # arco curvo por cima
    pts = [Vector((-8.0 + 16.0 * k / 16, 0, 8.0 + 2.6 * math.sin(math.pi * k / 16))) for k in range(17)]
    for p, q in zip(pts, pts[1:]):
        g.tubo(p, q, 0.55, vermelho, seg=10)
    g.bloco(-4.8, 4.8, -0.35, 0.35, 8.4, 10.8, branco)
    for p in pts[1:-1]:
        g.esfera(tuple(p + Vector((0, -0.62, 0))), 0.17, luz, seg=6)
    g.objeto("arco_m", col, raiz)
    num = mat("arco_numeros", (0.85, 0.18, 0.15), rug=0.4)
    texto("arco_ano", str(ctx.ano), col, (0, -0.4, 8.75), 1.75, num, pai=raiz, largura=9.0)
    # a equipa levanta o arco (roda à volta da base, de deitado a de pé) e as lâmpadas acendem-se
    f0, f1 = F("abertura", 9.2), F("abertura", 12.6)
    util.animar(raiz, "rotation_euler", [0, f0, f1], [math.radians(-88), math.radians(-88), 0.0], index=0, interp="BEZIER")
    fl = F("abertura", 13.6)
    emissao(luz, [0, fl, fl + 6, fl + 14], [0.0, 0.0, 22.0, 9.0])
    mover.visivel(raiz, F("abertura", 6.5))
    ctx.arco_raiz = raiz


def bilheteira(ctx):
    F = ctx.F
    col = ctx.col("entrada")
    b = L.BILHETEIRA
    madeira = mat("bilheteira", (0.95, 0.88, 0.7), rug=0.6)
    riscas = mat("bilheteira_riscas", (0.85, 0.18, 0.15), rug=0.5)
    vidro = mat_luz("bilheteira_vidro", (1.0, 0.9, 0.7), 2.0, noite=True, base=0.6)
    g = Malha()
    g.bloco(b.x - 2.2, b.x + 2.2, b.y - 1.8, b.y + 1.8, L.Z0, L.Z0 + 2.9, madeira)
    g.bloco(b.x - 1.4, b.x + 1.4, b.y - 1.85, b.y - 1.8, L.Z0 + 1.2, L.Z0 + 2.3, vidro)
    g.cilindro((b.x, b.y, L.Z0 + 2.9), 2.9, 1.0, riscas, seg=8, raio_topo=0.3)
    o = g.objeto("bilheteira", col)
    surgir(o, F("abertura", 14.0), dur=14)
    letras = mat("bilheteira_letras", (0.85, 0.18, 0.15), rug=0.5)
    t = texto("bilheteira_txt", "BILHETES", col, (b.x, b.y - 1.9, L.Z0 + 2.4), 0.36, letras)
    mover.visivel(t, F("abertura", 15.0))
    # janeiro: cancela com leitor de cartão e um placar com números
    cin = mat("cancela", (0.2, 0.2, 0.22), rug=0.4, metal=0.6)
    faixa = mat("cancela_braco", (0.95, 0.95, 0.95), rug=0.4)
    g = Malha()
    g.bloco(b.x + 2.8, b.x + 3.4, b.y - 0.3, b.y + 0.3, L.Z0, L.Z0 + 1.1, cin)
    g.bloco(b.x + 2.85, b.x + 3.35, b.y - 0.32, b.y - 0.3, L.Z0 + 0.7, L.Z0 + 0.95, mat_luz("leitor_cartao", (0.3, 1.0, 0.5), 4.0))
    base = g.objeto("cancela", col)
    fc = F("m01", 9.5)
    surgir(base, fc, dur=10)
    piv = vazio("cancela_braco", col, loc=(b.x + 3.1, b.y, L.Z0 + 1.0))
    g = Malha()
    g.bloco(0.0, 4.2, -0.06, 0.06, -0.06, 0.06, faixa)
    for k in range(3):
        g.bloco(0.6 + k * 1.3, 1.2 + k * 1.3, -0.07, 0.07, -0.07, 0.07, mat("cancela_vermelho", (0.85, 0.15, 0.12)))
    g.objeto("cancela_braco_m", col, piv)
    fc2 = util.animar(piv, "rotation_euler", [0, 40, 70, 110], [0.0, 0.0, math.radians(80), 0.0], index=1, interp="BEZIER")
    fc2.modifiers.new("CYCLES")
    mover.visivel(piv, fc + 6)
    # placar
    g = Malha()
    g.bloco(b.x - 2.5, b.x + 2.5, b.y + 2.4, b.y + 2.6, L.Z0 + 3.0, L.Z0 + 5.6, mat("placar", (0.05, 0.06, 0.08), rug=0.4))
    for k in range(5):
        h = [0.9, 1.4, 1.1, 1.8, 2.1][k]
        g.bloco(b.x - 2.1 + k * 0.9, b.x - 1.5 + k * 0.9, b.y + 2.35, b.y + 2.4, L.Z0 + 3.2, L.Z0 + 3.2 + h, mat_luz(f"placar_barra_{k}", (0.95, 0.75, 0.25), 6.0))
    g.cilindro((b.x - 2.2, b.y + 2.5, L.Z0), 0.1, 3.0, cin, seg=6)
    g.cilindro((b.x + 2.2, b.y + 2.5, L.Z0), 0.1, 3.0, cin, seg=6)
    pl = g.objeto("placar", col)
    surgir(pl, F("m01", 10.5), dur=12)


def geradores(ctx):
    """Dois geradores velhos (fumo) dão lugar a dois novos, em janeiro."""
    F = ctx.F
    col = ctx.col("entrada")
    gp = L.GERADORES
    ferrugem = mat("gerador_velho", (0.62, 0.36, 0.16), rug=0.75)
    novo = mat("gerador_novo", (0.92, 0.93, 0.95), rug=0.3, metal=0.3)
    faixa = mat("gerador_faixa", ctx.cores["lugar4"], rug=0.4)
    fumo = mat("fumo", (0.25, 0.25, 0.26), rug=1.0, **{"Alpha": 0.55})
    ft = F("m01", 2.0)
    for k, dx in enumerate((-4.0, 4.0)):
        g = Malha()
        g.bloco(-2.2, 2.2, -1.3, 1.3, 0.0, 2.3, ferrugem)
        g.cilindro((1.2, 0.5, 2.3), 0.25, 1.2, mat("chamine", (0.1, 0.1, 0.1)), seg=8)
        v = g.objeto(f"gerador_velho_{k}", col, loc=(gp.x + dx, gp.y, L.Z0))
        oscilar(v, "location", 0, gp.x + dx, 0.03, 4)
        mover.visivel(v, F("abertura", 14.5))
        sumir(v, ft + k * 12, dur=12)
        # fumo do velho
        for j in range(3):
            g = Malha()
            g.esfera((0, 0, 0), 0.5, fumo, seg=8)
            s = g.objeto(f"fumo_{k}_{j}", col)
            fs = [0, 45]
            fc = util.animar(s, "location", fs, [gp.y + 0.5, gp.y + 0.5], index=1)
            util.animar(s, "location", [0], [gp.x + dx + 1.2], index=0)
            fc = util.animar(s, "location", [j * 15, j * 15 + 45], [L.Z0 + 3.5, L.Z0 + 7.5], index=2)
            fc.modifiers.new("CYCLES")
            fc = util.animar(s, "scale", [j * 15, j * 15 + 45], [0.5, 2.2], index=0)
            fc.modifiers.new("CYCLES")
            mover.visivel(s, F("abertura", 14.5), ft + k * 12)
        g = Malha()
        g.bloco(-2.0, 2.0, -1.2, 1.2, 0.0, 2.1, novo)
        g.bloco(-2.05, 2.05, -1.25, 1.25, 1.3, 1.6, faixa)
        g.bloco(-0.8, 0.8, -1.26, -1.2, 0.5, 1.0, mat_luz("gerador_luz", (0.4, 1.0, 0.6), 5.0))
        n = g.objeto(f"gerador_novo_{k}", col, loc=(gp.x + dx, gp.y, L.Z0))
        surgir(n, ft + k * 12 + 12, dur=12)
    # fios onde se acendem as primeiras luzes do lugar 4 (pendurados entre dois postes; mais fios com mais entregas)
    g = Malha()
    meio = L.GERADORES_FIO / 2
    for sx in (-meio, meio):
        g.cilindro((gp.x + sx, gp.y - 3.6, L.Z0), 0.09, 4.6, mat("poste_fio", (0.3, 0.3, 0.32), metal=0.6), seg=6)
    for j in range(L.fios_geradores(len(entregas_geradores(ctx)))):
        z = L.fio_geradores_z(j)
        pts = [Vector((gp.x - meio + 2 * meio * k / 12, gp.y - 3.6, z - 0.5 * math.sin(math.pi * k / 12))) for k in range(13)]
        for a, b in zip(pts, pts[1:]):
            g.tubo(a, b, 0.02, mat("fio", (0.05, 0.05, 0.05)), seg=3)
    p = g.objeto("geradores_fio", col)
    mover.visivel(p, F("abertura", 14.5))


def roulote(ctx, nome, x, cor, placa=None):
    col = ctx.col("roulotes")
    y = L.ROULOTES_Y
    corpo = mat(f"roulote_{nome}", cor, rug=0.35, metal=0.1)
    branco = mat("roulote_branco", (0.95, 0.95, 0.93), rug=0.4)
    escuro = mat("roulote_rodas", (0.06, 0.06, 0.07), rug=0.6)
    janela_m = mat_luz(f"roulote_janela_{nome}", (1.0, 0.82, 0.55), 2.5, noite=True, base=0.8)
    raiz = vazio(f"roulote_{nome}", col, loc=(x, y, L.Z0))
    g = Malha()
    g.bloco(-3.6, 3.6, -1.2, 1.2, 0.5, 3.0, corpo)
    g.bloco(-3.62, 3.62, -1.22, 1.22, 0.5, 1.0, branco)
    g.cilindro((-3.6, 0, 0.5), 1.2, 2.5, corpo, seg=12, raio_topo=1.1)
    g.bloco(-2.4, 2.0, -1.23, -1.2, 1.3, 2.5, janela_m)
    # toldo às riscas
    for k in range(8):
        g.poligono([(-2.6 + k * 0.6, -1.25, 2.85), (-2.0 + k * 0.6, -1.25, 2.85), (-2.0 + k * 0.6, -2.4, 2.35), (-2.6 + k * 0.6, -2.4, 2.35)], branco if k % 2 else corpo)
        g.poligono([(-2.6 + k * 0.6, -2.4, 2.35), (-2.0 + k * 0.6, -2.4, 2.35), (-2.0 + k * 0.6, -1.25, 2.85), (-2.6 + k * 0.6, -1.25, 2.85)], branco if k % 2 else corpo)
    g.bloco(-2.4, 2.0, -1.6, -1.2, 1.2, 1.3, branco)
    for sx in (-1.5, 1.5):
        g.cilindro((sx, 0, 0.45), 0.45, 2.6, escuro, seg=12, eixo="Y")
    g.bloco(3.6, 5.0, -0.08, 0.08, 0.4, 0.5, escuro)
    g.objeto(f"roulote_{nome}_m", col, raiz)
    if placa:
        t = texto(f"roulote_{nome}_txt", placa, col, (0, -0.2, 3.1), 0.55, mat(f"roulote_{nome}_letras", (0.98, 0.96, 0.9), rug=0.4), pai=raiz)
        t.location = (0, 0, 3.1)
    return raiz


def roulotes(ctx):
    F = ctx.F
    nomes = {"comida": ("COMIDA", (0.9, 0.35, 0.25)), "farturas": ("FARTURAS", (0.25, 0.42, 0.62)), "sardinhas": ("SARDINHAS", (0.2, 0.45, 0.8)),
             "gelados": ("GELADOS", (0.95, 0.6, 0.75)), "castanhas": ("CASTANHAS", (0.5, 0.3, 0.18)), "algodao": ("ALGODÃO DOCE", (0.85, 0.5, 0.9))}
    for x, nome, de, ate in L.ROULOTES:
        txt, cor = nomes[nome]
        r = roulote(ctx, nome, x, cor, txt)
        f0 = F(*de) if de else F("abertura", 14.2)
        f1 = F(*ate) if ate else None
        if de and de[1] > 0:
            # chega a meio de uma cena: aparece a crescer
            for i in range(3):
                util.animar(r, "scale", [0, f0, f0 + 10, f0 + 14], [0.001, 0.001, 1.06, 1.0], index=i, interp="BEZIER")
        mover.visivel(r, f0, f1)
    # bicicleta de entregas à porta da roulote da comida (janeiro)
    col = ctx.col("roulotes")
    caixa = mat("bicicleta_caixa", (0.92, 0.42, 0.16), rug=0.5)
    preto = mat("bicicleta", (0.06, 0.06, 0.07), rug=0.5)
    g = Malha()
    for sy in (-0.55, 0.55):
        g.cilindro((0, sy, 0.35), 0.34, 0.05, preto, seg=14, eixo="X")
    g.tubo((0, -0.55, 0.35), (0, 0.0, 0.85), 0.03, preto, seg=4)
    g.tubo((0, 0.55, 0.35), (0, 0.0, 0.85), 0.03, preto, seg=4)
    g.tubo((0, 0.4, 0.95), (0, 0.55, 0.35), 0.03, preto, seg=4)
    g.caixa((0, -0.45, 1.05), (0.5, 0.5, 0.45), caixa)
    bic = g.objeto("bicicleta_entregas", col, loc=(-31.0, L.ROULOTES_Y - 2.6, L.Z0))
    bic.rotation_euler = (0, 0, math.radians(80))
    surgir(bic, F("m01", 12.0), dur=8)
    # o estafeta vem buscar o pedido à janela da roulote
    me = gente.modelo("estafeta", (0.92, 0.42, 0.16), (0.12, 0.12, 0.15), gente.PELES[2], chapeu=(0.92, 0.42, 0.16), altura=1.76)
    est = gente.pessoa("estafeta", me, col, (-32.6, L.ROULOTES_Y - 2.2, L.Z0), yaw=math.radians(-15))
    mover.visivel(est, F("m01", 12.3), F("m02", 0.0))


def cartaz(ctx):
    """Abril: cartaz grande na cor do lugar 2, com um telemóvel desenhado e o nome do grupo."""
    F = ctx.F
    col = ctx.col("marcos")
    c = L.CARTAZ
    vio = mat("cartaz_lugar2_fundo", ctx.cores["lugar2"], rug=0.5)
    branco = mat_luz("cartaz_lugar2_tel", (0.95, 0.95, 1.0), 3.0)
    preto = mat("cartaz_lugar2_preto", (0.05, 0.05, 0.07), rug=0.4)
    g = Malha()
    g.bloco(c.x - 4.5, c.x + 4.5, c.y - 0.15, c.y + 0.15, L.Z0 + 2.2, L.Z0 + 7.0, vio)
    g.bloco(c.x + 1.6, c.x + 3.6, c.y - 0.22, c.y - 0.15, L.Z0 + 2.6, L.Z0 + 6.6, preto)
    g.bloco(c.x + 1.75, c.x + 3.45, c.y - 0.26, c.y - 0.22, L.Z0 + 2.9, L.Z0 + 6.3, branco)
    for sx in (-3.5, 3.5):
        g.cilindro((c.x + sx, c.y + 0.3, L.Z0), 0.12, 2.3, preto, seg=6)
    o = g.objeto("cartaz_lugar2", col)
    f = F("m04", 9.6)
    surgir(o, f, dur=14)
    s = letreiro(ctx, "lugar2")
    if s:
        t = texto("cartaz_lugar2_txt", s, col, (c.x - 1.4, c.y - 0.2, L.Z0 + 4.4), 0.95, mat("cartaz_lugar2_letras", (0.98, 0.98, 1.0), rug=0.4), largura=5.2)
        mover.visivel(t, f + 10)


def leitor_bilhetes(ctx):
    """Agosto: torniquete com luz verde para quase todos e vermelha para um ou outro bilhete errado."""
    F = ctx.F
    col = ctx.col("roda")
    p = L.LEITOR
    cinza = mat("leitor", (0.75, 0.76, 0.78), rug=0.3, metal=0.7)
    g = Malha()
    g.bloco(p.x - 0.4, p.x + 0.4, p.y - 0.6, p.y + 0.6, L.Z0, L.Z0 + 1.1, cinza)
    o = g.objeto("leitor", col)
    surgir(o, F("m08", 0.5))
    verde = mat_luz("leitor_verde", (0.2, 1.0, 0.4), 0.0)
    verm = mat_luz("leitor_vermelho", (1.0, 0.15, 0.1), 0.0)
    g = Malha()
    g.esfera((p.x, p.y - 0.62, L.Z0 + 1.2), 0.16, verde, seg=8)
    g.esfera((p.x, p.y - 0.62, L.Z0 + 0.85), 0.16, verm, seg=8)
    luzes = g.objeto("leitor_luzes", col)
    mover.visivel(luzes, F("m08", 1.0))
    a = F("m08", 1.0)
    fs, vv, vr = [0], [0.0], [0.0]
    for k in range(18):
        f = a + k * 26
        erro = k in (6, 15)
        fs += [f, f + 12]
        vv += [0.0 if erro else 18.0, 0.0]
        vr += [18.0 if erro else 0.0, 0.0]
    emissao(verde, fs, vv, interp="CONSTANT")
    emissao(verm, fs, vr, interp="CONSTANT")
    # cartazes coloridos à fila da roda
    cores = [(0.95, 0.42, 0.42), (0.98, 0.8, 0.3), (0.3, 0.62, 0.95), (0.55, 0.85, 0.45), (0.85, 0.5, 0.9), (0.95, 0.6, 0.25)]
    for k, cc in enumerate(cores):
        g = Malha()
        x = L.RODA.x - 14.0 + k * 3.2
        g.bloco(x - 1.3, x + 1.3, L.ENTRADA_RODA.y - 3.0, L.ENTRADA_RODA.y - 2.85, L.Z0 + 1.0, L.Z0 + 3.2, mat(f"campanha_{k}", cc, rug=0.6))
        g.cilindro((x, L.ENTRADA_RODA.y - 2.8, L.Z0), 0.06, 1.0, cinza, seg=6)
        c = g.objeto(f"campanha_{k}", col)
        surgir(c, F("m08", 8.6) + k * 6, dur=10)


def premios(ctx):
    """Setembro: barraca de prémios que mostra a cada visitante o prémio que lhe convém."""
    F = ctx.F
    col = ctx.col("marcos")
    p = L.PREMIOS
    madeira = mat("premios_madeira", (0.85, 0.3, 0.25), rug=0.5)
    branco = mat("premios_branco", (0.96, 0.94, 0.9), rug=0.5)
    g = Malha()
    g.bloco(p.x - 3.5, p.x + 3.5, p.y - 1.5, p.y + 1.5, L.Z0, L.Z0 + 1.1, madeira)
    g.bloco(p.x - 3.5, p.x + 3.5, p.y + 1.3, p.y + 1.5, L.Z0 + 1.1, L.Z0 + 4.0, branco)
    for sx in (-3.4, 3.4):
        g.cilindro((p.x + sx, p.y - 1.4, L.Z0 + 1.1), 0.1, 3.0, madeira, seg=6)
    for k in range(9):
        g.poligono([(p.x - 3.6 + k * 0.8, p.y - 1.6, L.Z0 + 4.1), (p.x - 2.8 + k * 0.8, p.y - 1.6, L.Z0 + 4.1), (p.x - 2.8 + k * 0.8, p.y + 1.5, L.Z0 + 4.4), (p.x - 3.6 + k * 0.8, p.y + 1.5, L.Z0 + 4.4)], madeira if k % 2 else branco)
        g.poligono([(p.x - 3.6 + k * 0.8, p.y + 1.5, L.Z0 + 4.4), (p.x - 2.8 + k * 0.8, p.y + 1.5, L.Z0 + 4.4), (p.x - 2.8 + k * 0.8, p.y - 1.6, L.Z0 + 4.1), (p.x - 3.6 + k * 0.8, p.y - 1.6, L.Z0 + 4.1)], madeira if k % 2 else branco)
    r = random.Random(9)
    for i in range(10):
        cc = r.choice([(0.95, 0.42, 0.42), (0.98, 0.8, 0.3), (0.3, 0.62, 0.95), (0.55, 0.85, 0.45), (0.85, 0.5, 0.9)])
        x = p.x - 3.0 + (i % 5) * 1.5
        z = L.Z0 + 1.5 + (i // 5) * 1.2
        g.esfera((x, p.y + 1.0, z), 0.45, mat(f"premio_{i}", cc, rug=0.7), seg=10)
    o = g.objeto("premios", col)
    surgir(o, F("m09", 7.0), dur=14)
    # holofote que vai escolhendo um prémio de cada vez
    luz = bpy.data.lights.new("premios_holofote", "SPOT")
    luz.energy = 0.0
    luz.color = (1.0, 0.9, 0.6)
    luz.spot_size = math.radians(18)
    h = bpy.data.objects.new("premios_holofote", luz)
    col.objects.link(h)
    h.location = (p.x, p.y - 6.0, L.Z0 + 6.0)
    alvo = vazio("premios_alvo", col, loc=(p.x, p.y + 1.0, L.Z0 + 1.5))
    con = h.constraints.new("TRACK_TO")
    con.target = alvo
    fs = []
    xs = []
    a = F("m09", 8.0)
    for k in range(40):
        fs += [a + k * 24, a + k * 24 + 10]
        x = p.x - 3.0 + r.randrange(5) * 1.5
        xs += [x, x]
    util.animar(alvo, "location", fs, xs, index=0, interp="BEZIER")
    util.animar(luz, "energy", [0, a, a + 10], [0.0, 0.0, 900.0])


def fios_de_luz(ctx):
    """Setembro: fios de luz ligam a roda a todas as diversões e à vila (os dados de toda a rede)."""
    F = ctx.F
    col = ctx.col("marcos")
    m = mat_luz("fios_rede", tuple(0.45 + 0.55 * c for c in ctx.cor("lugar6")[:3]), 0.0)  # cor do grupo, mais clara
    a = F("m09", 9.5)
    emissao(m, [0, a, a + 10], [0.0, 0.0, 10.0])
    hub = L.RODA + Vector((0, -2.0, L.RODA_EIXO - 6.0))
    alvos = [L.CARROSSEL + Vector((0, 0, 9.0)), L.ESTACAO + Vector((0, -3, 4.5)), L.CASA + Vector((0, -7.0, L.CASA_H)), L.TORRE + Vector((0, 0, 30.0)),
             L.PALCO + Vector((0, 0, 9.8)), L.PRACA + Vector((0, 0, 7.0)), Vector((L.RODA.x + 10, 150.0, ctx.altura_encosta(L.RODA.x + 10, 150.0) + 8.0)),
             Vector((L.RODA.x - 30, 160.0, ctx.altura_encosta(L.RODA.x - 30, 160.0) + 8.0))]
    for k, t in enumerate(alvos):
        g = Malha()
        d = (t - hub).length
        fio_lampadas(g, hub, t, max(6, int(d / 2.2)), d * 0.08, m, r=0.1)
        o = g.objeto(f"fio_rede_{k}", col)
        mover.visivel(o, a + k * 10)


def pulseiras(ctx):
    """Outubro: à entrada, cada visitante recebe uma pulseira que abre todas as diversões."""
    F = ctx.F
    col = ctx.col("entrada")
    p = L.BILHETEIRA + Vector((-6.5, 2.0, 0))
    branco = mat("pulseiras_quiosque", (0.95, 0.95, 0.97), rug=0.4)
    vio = mat_luz("pulseira", (0.85, 0.45, 1.0), 4.0)
    g = Malha()
    g.bloco(p.x - 1.4, p.x + 1.4, p.y - 1.0, p.y + 1.0, L.Z0, L.Z0 + 2.4, branco)
    g.cilindro((p.x, p.y - 1.05, L.Z0 + 3.4), 0.8, 0.12, vio, seg=20, eixo="Y")
    g.cilindro((p.x, p.y - 1.1, L.Z0 + 3.4), 0.55, 0.14, branco, seg=20, eixo="Y")
    o = g.objeto("pulseiras", col)
    surgir(o, F("m10", 12.5), dur=12)
    t = texto("pulseiras_txt", "PULSEIRAS", col, (p.x, p.y - 1.05, L.Z0 + 1.6), 0.3, mat("pulseiras_letras", (0.4, 0.2, 0.6)))
    mover.visivel(t, F("m10", 13.0))


def bem_vindos(ctx):
    """Novembro: letreiro novo à entrada, em néon."""
    F = ctx.F
    col = ctx.col("entrada")
    a = L.ARCO
    m = mat_luz("bem_vindos", (1.0, 0.82, 0.45), 0.0)
    g = Malha()
    g.bloco(a.x + 10.0, a.x + 22.0, a.y - 0.2, a.y + 0.2, L.Z0 + 3.0, L.Z0 + 5.6, mat("bem_vindos_fundo", (0.06, 0.08, 0.07), rug=0.5))
    for sx in (11.0, 21.0):
        g.cilindro((a.x + sx, a.y, L.Z0), 0.12, 3.0, mat("poste_fio", (0.3, 0.3, 0.32)), seg=6)
    o = g.objeto("bem_vindos", col)
    t = texto("bem_vindos_txt", "BEM-VINDOS", col, (a.x + 16.0, a.y - 0.25, L.Z0 + 3.9), 0.95, m, largura=11.0)
    f = F("m11", 9.2)
    surgir(o, f - 20, dur=12)
    mover.visivel(t, f - 8)
    emissao(m, [0, f, f + 8, f + 20], [0.0, 0.0, 14.0, 6.0])


def natal(ctx):
    """Dezembro: mercado de Natal à volta da praça, árvore de luzes enorme, fita à entrada, placar de vendas e mapa."""
    F = ctx.F
    col = ctx.col("natal")
    d0 = F("m12", 0.0)
    madeira = mat("barraca_natal", (0.5, 0.32, 0.18), rug=0.8)
    neve = mat("telhado_neve", (0.95, 0.96, 0.98), rug=0.6)
    quente = mat_luz("barraca_luz", (1.0, 0.78, 0.45), 4.0)
    cores = [(1.0, 0.25, 0.15), (1.0, 0.8, 0.3), (0.25, 0.9, 0.4), (0.3, 0.55, 1.0), (1.0, 0.95, 0.85)]
    lamps = [mat_luz(f"natal_parque_{i}", c, 10.0) for i, c in enumerate(cores)]
    pr = L.PRACA
    for k in range(7):
        a = math.pi * (0.15 + 0.7 * k / 6) + math.pi
        x, y = pr.x + 22 * math.cos(a), pr.y + 22 * math.sin(a) + 30
        g = Malha()
        g.bloco(-1.8, 1.8, -1.3, 1.3, 0.0, 2.4, madeira)
        g.poligono([(-2.1, -1.6, 2.4), (2.1, -1.6, 2.4), (2.1, 0, 3.6), (-2.1, 0, 3.6)], neve)
        g.poligono([(2.1, 1.6, 2.4), (-2.1, 1.6, 2.4), (-2.1, 0, 3.6), (2.1, 0, 3.6)], neve)
        g.bloco(-1.5, 1.5, -1.32, -1.3, 0.9, 2.0, quente)
        for j in range(8):
            g.esfera((-2.0 + j * 0.57, -1.65, 2.35), 0.08, lamps[j % 5], seg=6)
        b = g.objeto(f"barraca_natal_{k}", col, loc=(x, y, L.Z0))
        b.rotation_euler = (0, 0, math.atan2(pr.y + 30 - y, pr.x - x) + math.pi / 2)
        surgir(b, d0 + k * 4, dur=10)
    # árvore de luzes no meio da praça
    t = L.ARVORE_NATAL
    g = Malha()
    verde = mat("arvore_natal", (0.05, 0.25, 0.1), rug=0.7)
    g.cilindro((t.x, t.y, L.Z0), 3.8, 13.0, verde, seg=16, raio_topo=0.2)
    for k in range(220):
        u = k / 220
        a = 2 * math.pi * 9 * u
        r = 3.9 * (1 - u) + 0.25
        g.esfera((t.x + r * math.cos(a), t.y + r * math.sin(a), L.Z0 + 0.6 + 12.2 * u), 0.13, lamps[k % 5], seg=6)
    g.esfera((t.x, t.y, L.Z0 + 13.4), 0.6, mat_luz("estrela_natal", (1.0, 0.85, 0.4), 25.0), seg=10)
    arv = g.objeto("arvore_natal", col)
    crescer(arv, d0 + 6, d0 + 40)
    # fita vermelha à entrada, cortada perante a multidão (com um holofote quente por cima)
    a = L.ARCO
    fita = mat("fita", (0.85, 0.08, 0.1), rug=0.4)
    for s in (-1, 1):
        g = Malha()
        g.bloco(min(0.0, -s * 7.4), max(0.0, -s * 7.4), -0.03, 0.03, -0.2, 0.2, fita)
        o = g.objeto(f"fita_{s}", col, loc=(a.x + s * 7.4, a.y - 0.8, L.Z0 + 1.1))
        fc = F("m12", 8.1)
        util.animar(o, "rotation_euler", [0, fc, fc + 16], [0.0, 0.0, s * math.radians(-75)], index=1, interp="BEZIER")
        mover.visivel(o, d0)
    # placar de vendas e mapa das visitas
    p = L.PLACAR_VENDAS
    preto = mat("placar_vendas", (0.04, 0.05, 0.07), rug=0.4)
    g = Malha()
    g.bloco(p.x - 4.0, p.x + 4.0, p.y - 0.2, p.y + 0.2, L.Z0 + 2.5, L.Z0 + 7.0, preto)
    for k in range(6):
        h = [1.2, 1.9, 1.5, 2.6, 3.1, 3.7][k]
        g.bloco(p.x - 3.5 + k * 1.2, p.x - 2.7 + k * 1.2, p.y - 0.25, p.y - 0.2, L.Z0 + 2.9, L.Z0 + 2.9 + h, mat_luz(f"vendas_{k}", (0.35, 1.0, 0.6) if k % 2 else (1.0, 0.8, 0.35), 6.0))
    for sx in (-3.6, 3.6):
        g.cilindro((p.x + sx, p.y, L.Z0), 0.15, 2.5, preto, seg=6)
    pv = g.objeto("placar_vendas", col)
    surgir(pv, F("m12", 1.5), dur=14)
    m = Vector((p.x + 11.0, p.y + 1.0, L.Z0))
    g = Malha()
    g.bloco(m.x - 3.6, m.x + 3.6, m.y - 0.2, m.y + 0.2, L.Z0 + 2.0, L.Z0 + 6.6, mat("mapa", (0.85, 0.82, 0.72), rug=0.7))
    rota = mat_luz("mapa_rota", (0.95, 0.35, 0.3), 6.0)
    pts = [(m.x - 3.0, L.Z0 + 2.6), (m.x - 1.6, L.Z0 + 4.4), (m.x - 0.2, L.Z0 + 3.2), (m.x + 1.2, L.Z0 + 5.6), (m.x + 2.9, L.Z0 + 4.0)]
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        g.tubo((ax, m.y - 0.25, az), (bx, m.y - 0.25, bz), 0.06, rota, seg=4)
    for ax, az in pts:
        g.esfera((ax, m.y - 0.27, az), 0.18, rota, seg=8)
    for sx in (-3.2, 3.2):
        g.cilindro((m.x + sx, m.y, L.Z0), 0.15, 2.0, preto, seg=6)
    mp = g.objeto("mapa_visitas", col)
    surgir(mp, F("m12", 5.0), dur=14)
    luz = bpy.data.lights.new("luz_fita", "AREA")
    luz.energy = 0.0
    luz.size = 8.0
    luz.color = (1.0, 0.82, 0.6)
    lo = bpy.data.objects.new("luz_fita", luz)
    col.objects.link(lo)
    lo.location = (a.x + 2.8, a.y + 1.2 - 9.0, L.Z0 + 7.0)
    lo.rotation_euler = (math.radians(55), 0, math.radians(12))
    util.animar(luz, "energy", [0, d0 - 1, d0, F("fecho", 0.0) - 1, F("fecho", 0.0)], [0.0, 0.0, 1500.0, 1500.0, 0.0], interp="CONSTANT")


def santos(ctx):
    """Junho: bandeirinhas por cima da praça, mesas corridas com manjericos e o fumo das sardinhas."""
    F = ctx.F
    col = ctx.col("festas")
    cores = [(0.95, 0.2, 0.2), (0.98, 0.8, 0.15), (0.2, 0.55, 0.95), (0.2, 0.75, 0.35), (0.95, 0.5, 0.15), (0.9, 0.4, 0.75)]
    mats = [mat(f"bandeira_{i}", c, rug=0.6) for i, c in enumerate(cores)]
    g = Malha()
    pr = L.PRACA
    pontos = [pr + Vector((math.cos(a) * 16, math.sin(a) * 16, 6.5)) for a in [k * math.pi / 4 for k in range(8)]]
    k = 0
    for i in range(8):
        a, b = pontos[i], pontos[(i + 3) % 8]
        d = (b - a).length
        n = int(d / 1.2)
        for j in range(n + 1):
            u = j / n
            p = a.lerp(b, u)
            p.z -= d * 0.06 * 4 * u * (1 - u)
            if 0 < j < n:
                m = mats[k % len(mats)]
                g.poligono([(p.x - 0.3, p.y, p.z), (p.x + 0.3, p.y, p.z), (p.x, p.y, p.z - 0.6)], m)
                g.poligono([(p.x + 0.3, p.y + 0.01, p.z), (p.x - 0.3, p.y + 0.01, p.z), (p.x, p.y + 0.01, p.z - 0.6)], m)
                k += 1
        g.tubo(a, b, 0.015, mat("fio", (0.05, 0.05, 0.05)), seg=3)
    for p in pontos:
        g.cilindro((p.x, p.y, L.Z0), 0.1, 6.5, mat("poste_fio", (0.3, 0.3, 0.32)), seg=6)
    # mesas corridas com bancos e vasos de manjericos, dos dois lados do caminho que atravessa a praça
    madeira = mat("mesa_santos", (0.55, 0.38, 0.22), rug=0.8)
    toalha = mat("toalha_santos", (0.95, 0.95, 0.92), rug=0.7)
    barro = mat("vaso_barro", (0.72, 0.36, 0.2), rug=0.8)
    folha = mat("manjerico", (0.2, 0.5, 0.15), rug=0.8)
    for x0, x1 in ((-10.0, -3.5), (3.5, 10.0)):
        for y in (pr.y - 7.0, pr.y - 3.5):
            g.bloco(x0, x1, y - 0.45, y + 0.45, L.Z0 + 0.72, L.Z0 + 0.78, toalha)
            for x in (x0 + 0.3, x1 - 0.3):
                g.bloco(x - 0.05, x + 0.05, y - 0.35, y + 0.35, L.Z0, L.Z0 + 0.72, madeira)
            for dy in (-0.85, 0.85):
                g.bloco(x0, x1, y + dy - 0.17, y + dy + 0.17, L.Z0 + 0.42, L.Z0 + 0.47, madeira)
                for x in (x0 + 0.3, x1 - 0.3):
                    g.bloco(x - 0.05, x + 0.05, y + dy - 0.05, y + dy + 0.05, L.Z0, L.Z0 + 0.42, madeira)
            for k in range(5):
                x = x0 + (x1 - x0) * (k + 0.5) / 5
                g.cilindro((x, y, L.Z0 + 0.78), 0.1, 0.14, barro, seg=8, raio_topo=0.12)
                g.esfera((x, y, L.Z0 + 1.02), 0.14, folha, seg=8)
    o = g.objeto("santos_populares", col)
    mover.visivel(o, F("m06", 0.0), F("m07", 0.0))
    # fumo das sardinhas (roulote das sardinhas)
    x = -14.0
    fumo = mat("fumo_claro", (0.7, 0.7, 0.72), rug=1.0, **{"Alpha": 0.4})
    for j in range(4):
        g = Malha()
        g.esfera((0, 0, 0), 0.45, fumo, seg=8)
        s = g.objeto(f"fumo_sardinhas_{j}", col)
        util.animar(s, "location", [0], [x + 2.8], index=0)
        util.animar(s, "location", [0], [L.ROULOTES_Y - 2.4], index=1)
        fc = util.animar(s, "location", [j * 12, j * 12 + 48], [L.Z0 + 1.5, L.Z0 + 6.0], index=2)
        fc.modifiers.new("CYCLES")
        for i in range(3):
            fc = util.animar(s, "scale", [j * 12, j * 12 + 48], [0.5, 2.4], index=i)
            fc.modifiers.new("CYCLES")
        mover.visivel(s, F("m06", 0.0), F("m07", 0.0))


def construir(ctx):
    arco(ctx)
    bilheteira(ctx)
    geradores(ctx)
    roulotes(ctx)
    cartaz(ctx)
    leitor_bilhetes(ctx)
    premios(ctx)
    fios_de_luz(ctx)
    pulseiras(ctx)
    bem_vindos(ctx)
    natal(ctx)
    santos(ctx)
