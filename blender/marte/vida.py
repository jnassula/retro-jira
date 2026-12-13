# Quem anda pela colónia: a tripulação desce a rampa da nave na abertura; astronautas a ir de um lado para o outro
# (cada vez mais ao longo do ano); rovers nos circuitos; em janeiro, o primeiro rover carregado sai do armazém;
# a partir de junho, rovers carregados de painéis vão e vêm da cúpula; naves de carga a pousar na pista do
# lugar 1 todos os meses (e a do núcleo novo do reator em outubro); robôs do lugar 2: em fevereiro um robô
# divide-se em seis, em maio saem da oficina pela passadeira.

import math
import random

import bpy
from mathutils import Vector

from comum import gente, mover
from comum.geo import Malha, mat, mat_luz, vazio
from rc import util

from . import base
from . import layout as L
from .efeitos import oscilar

MESES = [f"m{i:02d}" for i in range(1, 13)]
NOVOS = [8, 6, 6, 6, 8, 6, 8, 8, 6, 6, 8, 6]  # astronautas novos em cada mês
FAIXAS = [(1.0, 0.36, 0.23), (0.85, 0.64, 0.25), (0.49, 0.42, 0.95), (0.17, 0.7, 0.64), (0.24, 0.55, 0.99), (0.95, 0.43, 0.43), (0.18, 0.75, 0.44)]


def astronautas(n, semente=1):
    """Malhas de astronautas: fato branco, capacete branco, viseira dourada no lugar da cara."""
    r = random.Random(semente)
    out = []
    for i in range(n):
        me = gente.modelo(f"astronauta_{semente}_{i}", (0.88, 0.88, 0.86), (0.8, 0.8, 0.79), (0.75, 0.55, 0.22), chapeu=(0.92, 0.92, 0.92), colete=False, altura=r.uniform(1.72, 1.9))
        out.append(me)
    viseira = bpy.data.materials.get("viseira") or mat("viseira", (0.75, 0.55, 0.22), rug=0.08, metal=1.0)
    for me in out:
        me.materials[2] = viseira
    return out


def mochila(nome, col, pai, cor):
    g = Malha()
    g.caixa((0, 0.2, 1.25), (0.42, 0.22, 0.55), mat("mochila_astronauta", (0.75, 0.75, 0.74), rug=0.5))
    g.caixa((0, -0.15, 1.33), (0.46, 0.02, 0.08), mat(f"faixa_{cor}", cor, rug=0.4))
    return g.objeto(nome, col, pai)


def tripulacao_chega(ctx):
    """Abertura: seis astronautas descem a rampa da nave e espalham-se pela cratera."""
    F = ctx.F
    col = ctx.col("vida")
    mes = astronautas(6, semente=2)
    porta = Vector((L.NAVE.x, L.NAVE.y - 4.0, 2.6))
    fim_rampa = Vector((L.NAVE.x, L.NAVE.y - 10.4, 0.0))
    destinos = [(-9.0, -46.0), (-4.0, -50.0), (3.0, -51.0), (9.0, -47.0), (-14.0, -42.0), (14.0, -42.0)]
    for i, me in enumerate(mes):
        o = gente.pessoa(f"tripulacao_{i}", me, col)
        mochila(f"tripulacao_{i}_mochila", col, o, FAIXAS[i % len(FAIXAS)])
        a = F("abertura", 11.9) + i * 14
        dx, dy = destinos[i]
        pts = [porta, fim_rampa, Vector((dx, dy, 0.0))]
        mover.ao_longo(o, pts, a, a + 110, passo=2)
        gente.andar(o, i * 0.3, periodo_passo=20, altura=0.08)
        mover.visivel(o, a, F("m01", 0.0))


def astronautas_a_andar(ctx):
    F = ctx.F
    col = ctx.col("gente")
    r = random.Random(31)
    pool = astronautas(12, semente=5)
    rotas = L.ROTAS
    curvas = [mover.curva(f"rota_astronautas_{i}", [(x, y, 0.0) for x, y in p], col, fechada=True, suave=True) for i, p in enumerate(rotas)]
    comps = [sum((Vector(b) - Vector(a)).length for a, b in zip(p, p[1:] + p[:1])) for p in rotas]
    n = 0
    for mi, novos in enumerate(NOVOS):
        inicio = F(MESES[mi], 0.0)
        for k in range(novos):
            i = r.randrange(len(curvas))
            o = gente.pessoa(f"astronauta_{n:03d}", r.choice(pool), col)
            mochila(f"astronauta_{n:03d}_mochila", col, o, FAIXAS[n % len(FAIXAS)])
            vel = r.uniform(0.9, 1.3)
            mover.circuito(o, curvas[i], comps[i] / vel * ctx.fps, fase=r.random(), sentido=1 if r.random() < 0.5 else -1)
            gente.andar(o, r.random(), periodo_passo=20, altura=0.08)
            mover.visivel(o, inicio + r.randrange(0, 60))
            n += 1
    print(f"  {n} astronautas a andar", flush=True)


def rover(nome, col, cor, carga=True, cor_carga=None):
    g = Malha()
    corpo = mat(f"rover_{nome}", cor, rug=0.45, metal=0.2)
    roda = mat("rover_roda", (0.12, 0.12, 0.13), rug=0.8)
    cinza = base.mats()["cinza"]
    g.bloco(-1.2, 1.2, -2.0, 2.0, 0.7, 1.3, corpo)
    g.bloco(-1.1, 1.1, 0.6, 2.0, 1.3, 2.3, corpo)
    g.bloco(-1.0, 1.0, 1.98, 2.02, 1.5, 2.2, mat("rover_vidro", (0.04, 0.06, 0.08), rug=0.05, **{"Coat Weight": 1.0}))
    for sy in (-1.5, 0.0, 1.5):
        for sx in (-1.35, 1.35):
            g.cilindro((sx - 0.2, sy, 0.48), 0.48, 0.4, roda, seg=12, eixo="X")
    if carga:
        cm = mat(f"carga_{nome}", cor_carga, rug=0.3, metal=0.3) if cor_carga else mat("caixa_carga", (0.62, 0.46, 0.28), rug=0.8)
        for i in range(3):
            g.caixa((0.0, -1.4 + i * 0.75, 1.65), (1.5, 0.65, 0.7), cm)
    g.cilindro((0.8, 0.0, 2.3), 0.04, 1.2, cinza, seg=4)
    g.esfera((0.8, 0.0, 3.55), 0.12, mat_luz("rover_farol", (1.0, 0.6, 0.2), 20.0), seg=6)
    for sx in (-0.7, 0.7):
        g.caixa((sx, 2.02, 1.0), (0.4, 0.05, 0.2), mat_luz("rover_farois", (1.0, 0.95, 0.85), 10.0))
    return g.objeto(nome, col)


def rovers(ctx):
    F = ctx.F
    col = ctx.col("vida")
    r = random.Random(9)
    cores = [(0.92, 0.92, 0.9), (0.85, 0.64, 0.25), (0.92, 0.92, 0.9), (0.17, 0.7, 0.64), (0.92, 0.92, 0.9), (0.49, 0.42, 0.95), (0.24, 0.55, 0.99)]
    quando = ["m01", "m01", "m03", "m05", "m07", "m09", "m11"]
    rotas = [L.ROTAS[2], L.ROTAS[0], L.ROTAS[1], L.ROTAS[5], L.ROTAS[3], L.ROTAS[4], L.ROTAS[0]]
    k_ = L.ESCALA_ROVERS
    for k, (cor, mes, rota) in enumerate(zip(cores, quando, rotas)):
        o = rover(f"rover_{k}", col, cor)
        cur = mover.curva(f"rota_rover_{k}", [(x * k_, y * k_, 0.0) for x, y in rota], col, fechada=True, suave=True)
        comp = sum((Vector(b) - Vector(a)).length for a, b in zip(rota, rota[1:] + rota[:1])) * k_
        mover.circuito(o, cur, comp / 3.2 * ctx.fps, fase=r.random(), sentido=1 if k % 2 else -1)
        mover.visivel(o, F(mes, 0.0))
    # janeiro: o primeiro rover carregado sai do armazém para sul, na cor do lugar 1, e segue pelo trilho
    o = rover("rover_primeiro", col, ctx.cores["lugar1"])
    a = L.ARMAZEM
    pts = [Vector((a.x, a.y - 8.0, 0.0)), Vector((a.x + 1.0, a.y - 20.0, 0.0)), Vector((a.x + 14.0, a.y - 34.0, 0.0)), Vector((a.x + 40.0, a.y - 44.0, 0.0)), Vector((a.x + 80.0, a.y - 50.0, 0.0))]
    f0 = F("m01", 12.6)
    mover.ao_longo(o, pts, f0, f0 + 260, passo=2, ease=False)
    mover.visivel(o, f0, f0 + 262)
    # a partir de junho: rovers carregados de painéis na cor do lugar 6, num circuito entre a nave e a cúpula
    cur = mover.curva("rota_obra", [(x, y, 0.0) for x, y in L.ROTA_OBRA], col, fechada=True, suave=True)
    comp = sum((Vector(b) - Vector(a)).length for a, b in zip(L.ROTA_OBRA, L.ROTA_OBRA[1:] + L.ROTA_OBRA[:1]))
    for k in range(4):
        o = rover(f"rover_obra_{k}", col, (0.92, 0.92, 0.9), cor_carga=util.hex_rgb(ctx.cores["lugar6"])[:3])
        mover.circuito(o, cur, comp / 3.6 * ctx.fps, fase=0.08 + k / 4)
        mover.visivel(o, F("m06", 4.0))


def nave_carga(nome, col, cor):
    raiz = vazio(nome, col)
    m = base.mats()
    ouro = mat(f"{nome}_faixa", cor, rug=0.4, metal=0.3)
    g = Malha()
    g.bloco(-3.0, 3.0, -6.5, 5.0, 2.0, 5.2, m["branco"])
    g.bloco(-2.2, 2.2, 5.0, 7.5, 2.4, 4.8, m["branco"])
    g.bloco(-1.9, 1.9, 7.45, 7.6, 3.4, 4.5, mat("rover_vidro", (0.04, 0.06, 0.08), rug=0.05))
    g.bloco(-3.05, 3.05, -6.55, 5.0, 3.6, 4.2, ouro)
    for sx in (-2.4, 2.4):
        for sy in (-5.0, 3.6):
            g.tubo((sx, sy, 2.2), (sx * 1.35, sy * 1.1, 0.2), 0.16, m["escuro"], seg=6)
            g.cilindro((sx * 1.35, sy * 1.1, 0.0), 0.6, 0.2, m["escuro"], seg=10)
            g.cilindro((sx * 0.6, sy, 1.2), 0.7, 0.8, m["escuro"], seg=12, raio_topo=0.5)
    g.objeto(f"{nome}_m", col, raiz)
    g = Malha()
    chama = mat_luz("carga_chama", (0.7, 0.85, 1.0), 25.0)
    for sx in (-2.4, 2.4):
        for sy in (-5.0, 3.6):
            g.cilindro((sx * 0.6, sy, -3.0), 0.15, 4.2, chama, seg=10, raio_topo=0.6)
    ch = g.objeto(f"{nome}_chama", col, raiz)
    lz = base.luz(f"{nome}_luz", "POINT", (0, 0, -1.0), 0.0, (0.6, 0.75, 1.0), col, raio=2.0, pai=raiz)
    return raiz, ch, lz


def voo(raiz, chama, lz, pontos_tempos, chamas):
    """Chaves de posição (BEZIER) e chama acesa nos intervalos `chamas`."""
    fs = [f for f, _ in pontos_tempos]
    util.animar_vetor(raiz, "location", fs, [tuple(p) for _, p in pontos_tempos], interp="BEZIER")
    kf, sc, en = [0], [0.0], [0.0]
    for a, b in chamas:
        kf += [a - 1, a + 4, b - 4, b + 2]
        sc += [0.0, 1.0, 1.0, 0.0]
        en += [0.0, 40000.0, 40000.0, 0.0]
    util.animar(chama, "scale", kf, sc, index=2, interp="BEZIER")
    util.animar(lz.data, "energy", kf, en, interp="BEZIER")


def naves_de_carga(ctx):
    F = ctx.F
    col = ctx.col("naves")
    p = Vector((L.PISTA.x, L.PISTA.y, 0.0))
    cor = ctx.cores["lugar1"]
    # uma nave por mês: desce, fica pousada uns segundos e volta a subir (a de janeiro fica até fevereiro)
    alto = p + Vector((-60.0, -40.0, 120.0))
    for i, mes in enumerate(MESES):
        raiz, ch, lz = nave_carga(f"nave_carga_{i}", col, cor)
        if mes == "m01":
            t_desce, t_pousa, t_sobe = 8.0, 11.6, None
        else:
            t_desce, t_pousa, t_sobe = 0.0, 3.0, 9.0
        a, b = F(mes, t_desce), F(mes, t_pousa)
        pts = [(0, alto), (a, alto), (a + (b - a) * 0.6, p + Vector((-8.0, -5.0, 22.0))), (b, p)]
        chamas = [(a, b)]
        if t_sobe is not None:
            c = F(mes, t_sobe)
            pts += [(c, p), (c + 30, p + Vector((0.0, 0.0, 10.0))), (c + 130, p + Vector((40.0, 60.0, 140.0)))]
            chamas.append((c, c + 130))
            fim = c + 132
        else:
            fim = F("m02", 0.0)
        voo(raiz, ch, lz, pts, chamas)
        raiz.rotation_euler = (0, 0, math.radians(30))
        mover.visivel(raiz, a, fim)
    # outubro: a nave que traz o núcleo novo e o baixa no reator
    novo, n0, n1, alto_r = ctx.nucleo_novo
    raiz, ch, lz = nave_carga("nave_nucleo", col, ctx.cores["lugar3"])
    cima = alto_r + Vector((0, 0, 7.6))
    chegada = cima + Vector((-70.0, -50.0, 60.0))
    pts = [(0, chegada), (n0 - 60, chegada), (n0, cima), (n1, cima), (n1 + 40, cima), (n1 + 130, cima + Vector((60.0, 70.0, 90.0)))]
    voo(raiz, ch, lz, pts, [(n0 - 60, n1 + 130)])
    mover.visivel(raiz, n0 - 60, n1 + 132)
    # cabo da nave até ao núcleo, que se estica à medida que o núcleo desce
    g = Malha()
    g.cilindro((0, 0, -1.0), 0.07, 1.0, base.mats()["escuro"], seg=4)
    cabo = g.objeto("nave_nucleo_cabo", col, raiz)
    util.animar(cabo, "scale", [0, n0, n1, n1 + 1], [0.2, 0.2, cima.z - 7.6, 0.001], index=2, interp="BEZIER")
    mover.visivel(cabo, n0, n1 + 1)


def robo(nome, col):
    visor = mat_luz("robo_visor", (0.62, 0.55, 1.0), 12.0)
    branco = mat("robo_corpo", (0.9, 0.9, 0.92), rug=0.35, metal=0.1)
    escuro = base.mats()["escuro"]
    g = Malha()
    g.cilindro((0, 0, 0.0), 0.36, 0.25, escuro, seg=12)
    g.cilindro((0, 0, 0.25), 0.32, 0.75, branco, seg=14, raio_topo=0.36)
    g.esfera((0, 0, 1.0), 0.36, branco, seg=12, esc=(1.0, 1.0, 0.5))
    g.esfera((0, 0, 1.33), 0.26, branco, seg=12)
    g.caixa((0, 0.2, 1.36), (0.36, 0.1, 0.12), visor)
    for sx in (-1, 1):
        g.tubo((sx * 0.38, 0, 0.95), (sx * 0.5, 0.15, 0.55), 0.06, escuro, seg=5)
    g.cilindro((0, 0, 1.58), 0.02, 0.22, escuro, seg=4)
    g.esfera((0, 0, 1.82), 0.05, visor, seg=6)
    return g.objeto(nome, col)


def robos(ctx):
    F = ctx.F
    col = ctx.col("lugar2")
    e = L.ESTUFA
    # fevereiro: um robô divide-se em seis, à frente da estufa
    c = Vector((e.x - 4.0, e.y - L.ESTUFA_R - 4.5, 0.0))
    d0, d1 = F("m02", 2.6), F("m02", 4.4)
    for k in range(6):
        o = robo(f"robo_{k}", col)
        alvo = c + Vector((-6.25 + k * 2.5, -1.0 * (k % 2), 0.0))
        o.rotation_euler = (0, 0, math.pi)
        util.animar_vetor(o, "location", [0, d0, d1], [tuple(c), tuple(c), tuple(alvo)], interp="BEZIER")
        if k:
            for i in range(3):
                util.animar(o, "scale", [0, d0 - 1, d0 + 8], [0.001, 0.001, 1.0], index=i, interp="BEZIER")
        mover.visivel(o, F("m01", 0.0) if k == 0 else d0 - 1)
        # cada um a ondular a cabeça
        oscilar(o, "rotation_euler", 2, math.pi, 0.3, 50 + k * 7, fase=k * 0.2)
    # maio: robôs a sair da oficina pela passadeira
    lk = L.OFICINA
    for k in range(9):
        o = robo(f"robo_oficina_{k}", col)
        a = F("m05", 1.2) + k * 26
        pts = [Vector((lk.x - 7.5, lk.y, 1.1)), Vector((lk.x + 7.5, lk.y, 1.1)), Vector((lk.x + 9.5, lk.y - 3.0, 0.0)),
               Vector((lk.x + 4.0 + (k % 5) * 3.0, lk.y - 9.0 - (k // 5) * 3.0, 0.0))]
        mover.ao_longo(o, pts, a, a + 140, passo=2, ease=False)
        util.animar(o, "rotation_euler", [a + 141, a + 160], [o.rotation_euler[2], math.pi], index=2, interp="BEZIER")
        mover.visivel(o, a)


def construir(ctx):
    tripulacao_chega(ctx)
    astronautas_a_andar(ctx)
    rovers(ctx)
    naves_de_carga(ctx)
    robos(ctx)
