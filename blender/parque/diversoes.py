# As diversões, uma por lugar, cada uma com o seu momento:
#   roda gigante (lugar 6): base, pernas e eixo em junho; aro e raios ao ritmo das entregas de junho;
#     cabines ao longo do ano; em julho aparece o portão da entrada (com o nome do grupo) e a roda começa a girar;
#     em setembro acende-se um raio de néon por épico do grupo e o resto em dezembro; cabines por segmento em novembro.
#   carrossel (lugar 3): gira o vídeo todo; em outubro ganha quatro cavalos novos, sem parar.
#   comboio de carga (lugar 1): montanha-russa pequena com vagonetas cheias de caixas; caixas arrumadas por
#     lote em março; escorrega da estação até aos visitantes em abril; vagonetas novas, todas iguais, em outubro.
#   torre panorâmica (lugar 4): sobe em março, câmaras no topo e ecrãs na base; luz na cor do grupo em cada diversão.
#   casa dos robôs (lugar 2): abre em fevereiro; segunda sala em março; robôs para a vila em abril; oficina e
#     chávenas em maio; módulos iguais em novembro.
#   palco (lugar 5), carrinhos de choque.
# Cada função guarda em ctx.pais o objeto a que se prendem as lâmpadas dessa diversão (as que giram).

import math
import random

import bpy
from mathutils import Vector

from comum import mover
from comum.geo import Malha, mat, mat_luz, vazio
from rc import util

from . import layout as L
from .efeitos import crescer, emissao, girar, letreiro, oscilar, surgir, texto

# ---------------------------------------------------------------- roda gigante (lugar 6)


def roda_pronta(ctx):
    """Frame em que o aro da roda fica completo (a última peça aparece com a última entrega de junho)."""
    F = ctx.F
    t0 = F("m06", 9.5)
    junho = [e["frame"] for e in ctx.entregas("lugar6") if F("m06", 0.0) <= e["frame"] < F("m07", 0.0)]
    t1 = junho[-1] if junho else F("m06", 18.5)
    return t0, max(t1, F("m06", 13.0))


def roda(ctx):
    F = ctx.F
    col = ctx.col("roda")
    verde = ctx.cores["lugar6"]
    aco = mat("roda_aco", (0.9, 0.92, 0.9), rug=0.35, metal=0.6)
    aco_verde = mat("roda_verde", verde, rug=0.4, metal=0.3)
    betao = util.material_pbr("roda_base", "concrete_panels", escala=3.0, coords="Object")
    c, H, R = L.RODA, L.RODA_EIXO, L.RODA_R
    hub = c + Vector((0, 0, H))
    # base (a betoneira enche-a no início de junho)
    g = Malha()
    g.bloco(c.x - 17, c.x + 17, c.y - 8, c.y + 8, L.Z0 - 0.3, L.Z0 + 0.8, betao)
    base = g.objeto("roda_base", col)
    crescer(base, F("m06", 1.0), F("m06", 3.5))
    # cais de embarque (do portão da entrada até à cabine de baixo)
    e = L.ENTRADA_RODA
    g = Malha()
    g.bloco(c.x - 2.4, c.x + 2.4, e.y + 1.0, c.y - 1.2, L.Z0, L.Z0 + 1.0, betao)
    for k in range(3):
        g.bloco(c.x - 2.4, c.x + 2.4, e.y + 1.0 - 0.45 * (k + 1), e.y + 1.0 - 0.45 * k, L.Z0, L.Z0 + 1.0 - 0.33 * (k + 1), betao)
    for s in (-1, 1):
        g.tubo((c.x + s * 2.3, e.y + 1.2, L.Z0 + 2.0), (c.x + s * 2.3, c.y - 1.4, L.Z0 + 2.0), 0.05, aco_verde, seg=6)
    cais = g.objeto("roda_cais", col)
    mover.visivel(cais, F("m06", 3.0))
    # pernas em A (sobem a seguir à base)
    g = Malha()
    for dy in (-3.4, 3.4):
        for dx in (-14.0, 14.0):
            g.tubo((c.x + dx, c.y + dy, L.Z0 + 0.8), (hub.x, hub.y + dy * 0.45, hub.z), 0.55, aco, seg=10)
        g.tubo((c.x - 9.5, c.y + dy, L.Z0 + 9.0), (c.x + 9.5, c.y + dy, L.Z0 + 9.0), 0.25, aco, seg=8)
    pernas = g.objeto("roda_pernas", col)
    crescer(pernas, F("m06", 3.5), F("m06", 7.0))
    # eixo: uma grua levanta-o do chão até ao topo das pernas
    g = Malha()
    g.cilindro((0, -2.4, 0), 1.4, 4.8, aco_verde, seg=20, eixo="Y")
    g.cilindro((0, -3.4, 0), 0.6, 6.8, aco, seg=12, eixo="Y")
    eixo = g.objeto("roda_eixo", col, loc=tuple(hub))
    util.animar(eixo, "location", [0, F("m06", 5.0), F("m06", 9.0)], [L.Z0 + 1.5, L.Z0 + 1.5, hub.z], index=2, interp="BEZIER")
    mover.visivel(eixo, F("m06", 5.0))
    grua_obra(ctx, col, hub, F("m06", 4.0), F("m07", 0.0))
    # rotor: aro e raios (aparecem com as entregas de junho)
    rotor = vazio("roda_rotor", col, loc=tuple(hub))
    ctx.roda_rotor = rotor
    ctx.pais["lugar6"] = rotor
    t0, t1 = roda_pronta(ctx)
    n = L.RODA_RAIOS
    for j in range(n):
        a0 = 2 * math.pi * j / n
        a1 = 2 * math.pi * (j + 1) / n
        g = Malha()
        for y in (-0.9, 0.9):
            pts = [Vector((R * math.cos(a0 + (a1 - a0) * k / 6), y, R * math.sin(a0 + (a1 - a0) * k / 6))) for k in range(7)]
            for p, q in zip(pts, pts[1:]):
                g.tubo(p, q, 0.32, aco, seg=8)
            am = (a0 + a1) / 2
            g.tubo((1.2 * math.cos(am), y, 1.2 * math.sin(am)), (R * math.cos(am), y, R * math.sin(am)), 0.12, aco, seg=6)
            # aro interior com treliça
            r2 = R * 0.82
            g.tubo((r2 * math.cos(a0), y, r2 * math.sin(a0)), (r2 * math.cos(a1), y, r2 * math.sin(a1)), 0.16, aco_verde, seg=6)
            g.tubo((r2 * math.cos(a0), y, r2 * math.sin(a0)), (R * math.cos(am), y, R * math.sin(am)), 0.08, aco, seg=4)
        g.tubo((R * math.cos(a0), -0.9, R * math.sin(a0)), (R * math.cos(a0), 0.9, R * math.sin(a0)), 0.14, aco, seg=6)
        peca = g.objeto(f"roda_aro_{j:02d}", col, rotor)
        f = round(t0 + (t1 - t0) * j / (n - 1))
        mover.visivel(peca, f)
    # raios de néon: em setembro acende-se um por épico do grupo (ou cinco, sem épicos); os outros em dezembro
    epicos = len(ctx.cena.get("epicosObra") or []) or 5
    escolhidos = {round(i * n / epicos) % n for i in range(epicos)}
    neon_cor = tuple(0.35 + 0.65 * c for c in ctx.cor("lugar6")[:3])  # a cor do grupo, mais clara
    neon_epicos = mat_luz("roda_neon_setembro", neon_cor, 0.0)
    resto = mat_luz("roda_neon_resto", neon_cor, 0.0)
    fs = ctx.F("m09", 1.2)
    emissao(neon_epicos, [0, fs, fs + 6, fs + 14], [0.0, 0.0, 30.0, 9.0])
    fd = ctx.F("m12", 1.0)
    emissao(resto, [0, fd, fd + 10], [0.0, 0.0, 9.0])
    g = Malha()
    for j in range(n):
        am = 2 * math.pi * (j + 0.5) / n
        g.tubo((1.6 * math.cos(am), -1.05, 1.6 * math.sin(am)), ((R - 0.6) * math.cos(am), -1.05, (R - 0.6) * math.sin(am)), 0.09, neon_epicos if j in escolhidos else resto, seg=6)
    neon = g.objeto("roda_neon", col, rotor)
    mover.visivel(neon, t1 + 10)
    # cabines: penduradas no aro, sempre direitas; chegam ao ritmo das entregas do lugar 6
    vertical = vazio("roda_vertical", col)
    obra = [e["frame"] for e in ctx.entregas("lugar6")]
    cab_mat = cabine_material(ctx)
    emb = mat("cabine_emblema_base", (0.95, 0.95, 0.95), rug=0.4)
    fim_ano = F("m11", 0.0)
    for k in range(L.RODA_CABINES):
        a = -math.pi / 2 + 2 * math.pi * k / L.RODA_CABINES
        piv = vazio(f"cabine_{k:02d}", col, rotor, loc=(R * math.cos(a), -0.0, R * math.sin(a)))
        g = Malha()
        # gôndola aberta: chão, paredes baixas, quatro pilares e teto (vê-se quem vai lá dentro)
        g.tubo((0, 0, 0.2), (0, 0, -0.55), 0.07, aco, seg=6)
        g.caixa((0, 0, -0.55), (2.6, 2.3, 0.2), aco_verde)
        g.caixa((0, 0, -2.98), (2.4, 2.1, 0.12), aco_verde)
        for cx, cy, sx, sy in ((0, -1.02, 2.4, 0.07), (0, 1.02, 2.4, 0.07), (-1.17, 0, 0.07, 2.1), (1.17, 0, 0.07, 2.1)):
            g.caixa((cx, cy, -2.42), (sx, sy, 1.0), cab_mat)
        for sx in (-1.15, 1.15):
            for sy in (-1.0, 1.0):
                g.cilindro((sx, sy, -2.92), 0.05, 2.3, aco, seg=6)
        g.cilindro((0.0, -1.07, -2.42), 0.32, 0.04, emb, seg=14, eixo="Y")
        cab = g.objeto(f"cabine_{k:02d}_m", col, piv)
        cab["k"] = k
        # cor do segmento (novembro): as cores dos seis lugares, à vez
        cab.color = (*ctx.cor(f"lugar{k % 6 + 1}")[:3], 1.0)
        con = piv.constraints.new("COPY_ROTATION")
        con.target = vertical
        if k == 0:
            junho = [f for f in obra if F("m06", 0.0) <= f < F("m07", 0.0)]
            f = max(junho[min(6, len(junho) - 1)] if junho else F("m06", 16.0), t0 + 30)
        elif obra:
            idx = min(len(obra) - 1, round((k + 1) * len(obra) / L.RODA_CABINES) - 1)
            f = max(obra[idx], F("m06", 17.0) + k)
        else:
            f = F("m06", 17.0) + round((fim_ano - F("m06", 17.0)) * k / L.RODA_CABINES)
        surgir(cab, f, dur=10)
    # a roda começa a girar em julho, já com o parque aceso
    fg = F("m07", 12.8)
    ctx.roda_gira = fg
    girar(rotor, fg, ctx.n, 45 * ctx.fps, index=1, sentido=-1)
    letreiro_roda(ctx, col)


def cabine_material(ctx):
    """Vidro escuro com caixilho na cor do grupo; em novembro cada cabine ganha a cor do seu segmento (cor do objeto)."""
    m = bpy.data.materials.new("cabine")
    nt = m.node_tree
    nos = util.Nos(nt)
    b = nt.nodes["Principled BSDF"]
    info = nos.no("ShaderNodeObjectInfo")
    seg = nos.no("ShaderNodeValue")
    seg.name = "segmento"
    seg.outputs[0].default_value = 0.0
    base = nos.mix("RGBA", seg.outputs[0], (*ctx.cor("lugar6")[:3], 1), info.outputs["Color"])
    nos.liga(base, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.3
    b.inputs["Metallic"].default_value = 0.2
    b.inputs["Coat Weight"].default_value = 0.6
    nos.liga(base, b.inputs["Emission Color"])
    ctl = util.controlo_no(nos)
    nos.liga(nos.math("MULTIPLY", ctl.outputs["noite"], 0.8), b.inputs["Emission Strength"])
    fn = ctx.F("m11", 3.0)
    util.animar(nt, 'nodes["segmento"].outputs[0].default_value', [0, fn, fn + 20], [0.0, 0.0, 1.0], interp="BEZIER")
    return m


def grua_obra(ctx, col, hub, f0, fora):
    """Grua móvel amarela que levanta o eixo em junho (e vai-se embora no fim do mês)."""
    amarelo = mat("grua_amarela", (0.95, 0.72, 0.08), rug=0.45, metal=0.3)
    escuro = mat("grua_escura", (0.08, 0.08, 0.09), rug=0.6)
    g = Malha()
    x, y = hub.x + 16.0, hub.y - 12.0
    g.bloco(x - 2.0, x + 2.0, y - 4.5, y + 4.5, L.Z0 + 0.6, L.Z0 + 2.4, amarelo)
    for dx in (-1.7, 1.7):
        for dy in (-3.2, 3.2):
            g.cilindro((x + dx, y + dy, L.Z0 + 0.6), 0.6, 0.45, escuro, seg=12, eixo="X")
    g.bloco(x - 1.0, x + 1.0, y - 1.0, y + 1.0, L.Z0 + 2.4, L.Z0 + 4.0, amarelo)
    topo = hub + Vector((0.0, 0.0, 6.0))
    g.trelica((x, y, L.Z0 + 4.0), tuple(topo), 1.0, 1.0, amarelo, passo=2.5, r=0.08)
    g.tubo(tuple(topo), (hub.x, hub.y, L.Z0 + 2.0), 0.04, escuro, seg=4)
    o = g.objeto("grua_obra", col)
    mover.visivel(o, f0 - 30, fora)


def letreiro_roda(ctx, col):
    """O nome curto do grupo do lugar 6, em néon na base da roda (acende-se com a obra)."""
    s = letreiro(ctx, "lugar6")
    if not s:
        return
    m = mat_luz("letreiro_roda", ctx.cores["lugar6"], 0.0)
    t = texto("letreiro_roda", s, col, (L.RODA.x - 10.5, L.RODA.y - 7.6, L.Z0 + 0.8), 2.2, m, largura=11.0)
    f = ctx.F("m06", 10.4)
    emissao(m, [0, f, f + 8, f + 20], [0.0, 0.0, 12.0, 5.0])
    mover.visivel(t, ctx.F("m06", 2.0))


def entrada_roda(ctx):
    """Julho: o portão da entrada da roda, com o nome curto do grupo na placa, sobe do chão e abre-se."""
    col = ctx.col("roda")
    p = L.ENTRADA_RODA
    verde = mat_luz("entrada_moldura", ctx.cores["lugar6"], 6.0)
    placa = mat_luz("entrada_placa", (0.85, 1.0, 0.9), 4.0)
    escuro = mat("entrada_letras", (0.03, 0.06, 0.04), rug=0.5)
    ferro = mat("entrada_ferro", (0.12, 0.14, 0.13), rug=0.4, metal=0.7)
    raiz = vazio("entrada_roda", col, loc=tuple(p))
    g = Malha()
    for s in (-1, 1):
        g.caixa((s * 2.9, 0, 2.2), (0.45, 0.45, 4.4), verde)
    g.caixa((0, 0, 4.9), (6.6, 0.5, 1.3), placa)
    g.objeto("entrada_roda_m", col, raiz)
    s = letreiro(ctx, "lugar6")
    if s:
        texto("entrada_roda_txt", s, col, (0, -0.27, 4.42), 0.95, escuro, pai=raiz, largura=6.0)
    folhas = []
    for s in (-1, 1):
        dob = vazio(f"entrada_folha_{s}", col, raiz, loc=(s * 2.6, 0, 0))
        g = Malha()
        for k in range(6):
            x = -s * (0.25 + 0.42 * k)
            g.caixa((x, 0, 1.6), (0.06, 0.06, 3.0), ferro)
        g.caixa((-s * 1.25, 0, 3.05), (2.6, 0.08, 0.1), ferro)
        g.caixa((-s * 1.25, 0, 0.3), (2.6, 0.08, 0.1), ferro)
        g.objeto(f"entrada_folha_{s}_m", col, dob)
        folhas.append((dob, s))
    f = ctx.F("m07", 6.4)
    util.animar(raiz, "location", [0, f - 12, f + 4], [p.z - 6.0, p.z - 6.0, p.z], index=2, interp="BEZIER")
    mover.visivel(raiz, f - 12)
    fa = ctx.F("m07", 9.0)
    for dob, s in folhas:
        util.animar(dob, "rotation_euler", [0, fa, fa + 24], [0.0, 0.0, s * math.radians(-100)], index=2, interp="BEZIER")
    ctx.entrada_abre = fa


# ---------------------------------------------------------------- carrossel (lugar 3)


def cavalo(nome, col, pai, cores):
    branco, dourado, sela = cores
    g = Malha()
    g.esfera((0, 0, 0), 0.4, branco, seg=12, esc=(0.75, 1.65, 0.85))
    g.tubo((0, 0.45, 0.15), (0, 0.85, 0.8), 0.17, branco, seg=8)
    g.esfera((0, 1.05, 0.88), 0.2, branco, seg=10, esc=(0.8, 1.7, 0.95))
    g.tubo((0, 0.72, 0.95), (0, 0.55, 0.45), 0.06, dourado, seg=4)
    for sx in (-0.17, 0.17):
        g.tubo((sx, 0.45, -0.15), (sx, 0.95, -0.55), 0.07, branco, seg=6)
        g.tubo((sx, -0.45, -0.15), (sx, -0.85, -0.6), 0.07, branco, seg=6)
    g.tubo((0, -0.6, 0.15), (0, -1.0, -0.35), 0.07, dourado, seg=5)
    g.caixa((0, -0.05, 0.36), (0.7, 0.6, 0.1), sela)
    return g.objeto(nome, col, pai)


def carrossel(ctx):
    F = ctx.F
    col = ctx.col("carrossel")
    c = L.CARROSSEL
    turq = ctx.cores["lugar3"]
    branco = mat("carrossel_branco", (0.95, 0.93, 0.88), rug=0.4)
    dourado = mat("carrossel_dourado", (0.95, 0.72, 0.28), rug=0.25, metal=0.9)
    turquesa = mat("carrossel_turquesa", turq, rug=0.4)
    madeira = mat("carrossel_madeira", (0.55, 0.36, 0.2), rug=0.6)
    espelho = mat("carrossel_espelho", (0.9, 0.9, 0.95), rug=0.05, metal=1.0)
    feito = F("abertura", 14.5)
    # coluna central (não gira), com um disco no topo com o nome do grupo
    g = Malha()
    g.cilindro((c.x, c.y, L.Z0), 0.9, 7.8, dourado, seg=16)
    g.cilindro((c.x, c.y, L.Z0 + 1.0), 1.6, 3.2, espelho, seg=12)
    coluna = g.objeto("carrossel_coluna", col)
    crescer(coluna, feito - 30, feito)
    num = mat_luz("carrossel_letreiro", turq, 4.0)
    placa = mat("carrossel_placa", (0.98, 0.96, 0.9), rug=0.4)
    g = Malha()
    g.cilindro((c.x, c.y - 0.15, L.Z0 + 10.0), 1.5, 0.3, placa, seg=24, eixo="Y")
    g.cilindro((c.x, c.y - 0.2, L.Z0 + 10.0), 1.62, 0.2, dourado, seg=24, eixo="Y")
    disco = g.objeto("carrossel_disco", col)
    mover.visivel(disco, feito)
    s = letreiro(ctx, "lugar3")
    if s:
        t = texto("carrossel_letreiro", s, col, (c.x, c.y - 0.33, L.Z0 + 9.62), 0.9, num, largura=2.5)
        mover.visivel(t, feito)
    # rotor: plataforma, cavalos, toldo
    rotor = vazio("carrossel_rotor", col, loc=tuple(c))
    ctx.pais["lugar3"] = rotor
    g = Malha()
    g.cilindro((0, 0, 0), L.CARROSSEL_R, 0.55, madeira, seg=40)
    g.cilindro((0, 0, 0.0), L.CARROSSEL_R + 0.05, 0.25, turquesa, seg=40)
    # toldo às riscas
    n = 20
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        p0 = Vector(((L.CARROSSEL_R + 0.6) * math.cos(a0), (L.CARROSSEL_R + 0.6) * math.sin(a0), 5.6))
        p1 = Vector(((L.CARROSSEL_R + 0.6) * math.cos(a1), (L.CARROSSEL_R + 0.6) * math.sin(a1), 5.6))
        topo = Vector((0, 0, 8.4))
        g.poligono([p0, p1, topo], turquesa if k % 2 else branco)
        # sanefa recortada
        pm = (p0 + p1) / 2
        g.poligono([p0, p1, pm + Vector((0, 0, -0.8))], branco if k % 2 else turquesa)
        g.poligono([p1, p0, pm + Vector((0, 0, -0.8))], branco if k % 2 else turquesa)
    g.tubo((0, 0, 0.5), (0, 0, 5.6), 0.0001, dourado, seg=3)
    plataforma = g.objeto("carrossel_rotor_m", col, rotor)
    crescer(plataforma, feito - 24, feito)
    # cavalos: 12 por fora; 4 por dentro chegam em outubro
    cores = (branco, dourado, turquesa)
    novos = cavalos_outubro(ctx)
    fora = 12
    for k in range(fora + 4):
        if k < fora:
            a, r = 2 * math.pi * k / fora, 6.6
        else:
            a, r = 2 * math.pi * (k - fora) / 4 + 0.4, 4.2
        poste = vazio(f"carrossel_poste_{k:02d}", col, rotor, loc=(r * math.cos(a), r * math.sin(a), 0.0))
        poste.rotation_euler = (0, 0, a)
        g = Malha()
        g.cilindro((0, 0, 0.5), 0.07, 5.1, dourado, seg=8)
        g.objeto(f"carrossel_poste_{k:02d}_m", col, poste)
        cav = cavalo(f"carrossel_cavalo_{k:02d}", col, poste, cores)
        oscilar(cav, "location", 2, 2.0, 0.35, 2.2 * ctx.fps, fase=k / 3.0)
        if k < fora:
            mover.visivel(poste, feito)
        else:
            surgir(poste, novos[k - fora], dur=12)
    girar(rotor, feito, ctx.n, 13 * ctx.fps)
    ctx.carrossel_feito = feito


def cavalos_outubro(ctx):
    """Frames em que chegam os quatro cavalos novos: com entregas do lugar 3 enquanto a câmara olha para o
    carrossel (início de outubro), ou a um ritmo fixo se não houver."""
    a, b = ctx.F("m10", 2.0), ctx.F("m10", 11.0)
    fs = [e["frame"] for e in ctx.entregas("lugar3") if a <= e["frame"] < b]
    if len(fs) >= 4:
        return [fs[round(i * (len(fs) - 1) / 3)] for i in range(4)]
    return [ctx.F("m10", 4.0 + 1.6 * k) for k in range(4)]


# ---------------------------------------------------------------- comboio de carga (lugar 1)


def comboio(ctx):
    F = ctx.F
    col = ctx.col("comboio")
    ouro = ctx.cores["lugar1"]
    carril = mat("comboio_carril", (0.75, 0.75, 0.78), rug=0.3, metal=0.9)
    pilar = mat("comboio_pilar", (0.95, 0.93, 0.88), rug=0.5)
    dourado = mat("comboio_dourado", ouro, rug=0.35, metal=0.6)
    madeira = mat("comboio_travessa", (0.35, 0.24, 0.15), rug=0.8)
    feito = F("abertura", 16.0)
    N = 180
    pts = [L.comboio_ponto(k / N) for k in range(N)]
    g = Malha()
    for k in range(N):
        p, q = pts[k], pts[(k + 1) % N]
        d = (q - p)
        lado = Vector((d.y, -d.x, 0)).normalized() * 0.55
        for s in (-1, 1):
            g.tubo(p + lado * s, q + lado * s, 0.07, carril, seg=5)
        if k % 2 == 0:
            g.caixa((p.x, p.y, p.z - 0.12), (1.6, 0.25, 0.1), madeira, rot=math.atan2(d.y, d.x) + math.pi / 2)
        if k % 5 == 0 and p.z > L.Z0 + 0.6:
            g.tubo((p.x, p.y, L.Z0), (p.x, p.y, p.z - 0.15), 0.14, pilar, seg=6)
    # corrimãos por fora da pista, presos à pista por braços, onde se acendem as lâmpadas das entregas
    fiadas = L.corrimaos_comboio(len(ctx.entregas("lugar1")))
    braco = mat("comboio_corrimao", (0.85, 0.85, 0.88), rug=0.3, metal=0.8)
    for j in range(fiadas):
        cps = [L.corrimao_ponto(k / N, j) for k in range(N)]
        for k in range(N):
            g.tubo(cps[k], cps[(k + 1) % N], 0.035, braco, seg=4)
            if k % 6 == 0:
                fora = L.comboio_fora(k / N)
                g.tubo(pts[k] + fora * 0.55, cps[k], 0.03, braco, seg=4)
    pista = g.objeto("comboio_pista", col)
    crescer(pista, feito - 40, feito)
    # estação com telhado e letreiro
    e = L.ESTACAO
    g = Malha()
    g.bloco(e.x - 5, e.x + 5, e.y - 4.2, e.y - 1.2, L.Z0, L.Z0 + 1.2, pilar)
    for dx in (-4.6, 4.6):
        for dy in (-3.9, -1.5):
            g.cilindro((e.x + dx, e.y + dy, L.Z0 + 1.2), 0.12, 2.8, dourado, seg=8)
    g.prisma([(e.x - 5.4, e.y - 4.6), (e.x + 5.4, e.y - 4.6), (e.x + 5.4, e.y - 0.6), (e.x - 5.4, e.y - 0.6)], L.Z0 + 4.0, L.Z0 + 4.3, dourado)
    est = g.objeto("comboio_estacao", col)
    crescer(est, feito - 30, feito)
    s = letreiro(ctx, "lugar1")
    if s:
        m = mat_luz("letreiro_comboio", ouro, 0.0)
        t = texto("comboio_letreiro", s, col, (e.x, e.y - 4.7, L.Z0 + 4.35), 1.0, m, largura=9.6)
        fl = F("m01", 8.6)
        emissao(m, [0, fl, fl + 10, fl + 18], [0.0, 0.0, 10.0, 4.0])
        mover.visivel(t, feito)
    # comboio: locomotiva e cinco vagonetas que dão a volta (a partir de janeiro)
    cur = mover.curva("comboio_rota", [tuple(p + Vector((0, 0, 0.05))) for p in pts], col, fechada=True)
    periodo = 15 * ctx.fps
    comp = sum((pts[(k + 1) % N] - pts[k]).length for k in range(N))
    passo = 3.3 / comp
    fk = F("m10", 12.0)
    caixas = [mat(f"caixa_{i}", c, rug=0.8) for i, c in enumerate([(0.62, 0.45, 0.28), (0.8, 0.62, 0.38), (0.45, 0.32, 0.2), (0.9, 0.85, 0.7)])]
    lotes = [mat(f"caixa_lote_{i}", c, rug=0.7) for i, c in enumerate([(0.85, 0.66, 0.25), (0.95, 0.95, 0.92), (0.55, 0.36, 0.2), (0.35, 0.55, 0.75), (0.75, 0.3, 0.3)])]
    fm = F("m03", 9.0)
    r = random.Random(3)
    for k in range(6):
        fase = (1.0 - k * passo) % 1.0
        for variante in ("velha", "nova"):
            raiz = vazio(f"vagoneta_{k}_{variante}", col)
            mover.circuito(raiz, cur, periodo, fase=fase)
            g = Malha()
            if k == 0:
                g.bloco(-0.8, 0.8, -1.3, 1.3, 0.25, 1.4, dourado)
                g.cilindro((0, 0.6, 1.4), 0.25, 0.8, mat("chamine", (0.1, 0.1, 0.1)), seg=8)
                g.bloco(-0.82, 0.82, -1.3, -0.3, 1.4, 2.2, dourado)
            elif variante == "velha":
                larg = r.uniform(0.75, 0.95)
                alt = r.uniform(0.7, 1.15)
                g.bloco(-larg, larg, -1.25, 1.25, 0.25, 0.25 + alt, dourado)
            else:
                g.bloco(-0.85, 0.85, -1.25, 1.25, 0.25, 1.15, dourado)
                g.bloco(-0.87, 0.87, -0.05, 0.05, 0.25, 1.17, mat("vagoneta_junta", (0.2, 0.2, 0.22), rug=0.5))
            for sy in (-0.8, 0.8):
                g.cilindro((-0.9, sy, 0.25), 0.22, 1.8, mat("rodas", (0.08, 0.08, 0.09), rug=0.5), seg=10, eixo="X")
            corpo = g.objeto(f"vagoneta_{k}_{variante}_m", col, raiz)
            if k > 0:
                # caixas: misturadas até março, depois por lote
                for nome_cx, mats_cx, de, ate in (("mist", caixas, None, fm), ("lote", [lotes[k % len(lotes)]], fm, None)):
                    gc = Malha()
                    for i in range(4):
                        gc.caixa((0.35 * (i % 2) - 0.17, 0.55 * (i // 2) - 0.27, 1.35 + 0.12 * (i % 3)), (0.55, 0.5, 0.42), r.choice(mats_cx), rot=r.uniform(-0.2, 0.2) if nome_cx == "mist" else 0.0)
                    cx = gc.objeto(f"vagoneta_{k}_{variante}_{nome_cx}", col, raiz)
                    if variante == "velha":
                        mover.visivel(cx, de or 0, ate, recursivo=False)
                    else:
                        mover.visivel(cx, max(de or 0, fk + k * 9), ate, recursivo=False)
            ft = fk + k * 9
            if variante == "velha":
                mover.visivel(corpo, F("m01", 0.0), ft, recursivo=False)
            else:
                surgir(corpo, ft, dur=8)
    ctx.comboio_curva = cur
    ctx.comboio_periodo = periodo


def escorrega(ctx):
    """Abril: um escorrega monta-se, peça a peça, da estação até às mãos dos visitantes; as caixas descem."""
    F = ctx.F
    col = ctx.col("comboio")
    rampa = mat("escorrega", (0.95, 0.45, 0.2), rug=0.3)
    a = L.ESTACAO + Vector((2.5, -4.0, 1.25))
    b = L.ESCORREGA_FIM + Vector((0, 0, 0.6))
    n = 8
    pecas = []
    for k in range(n):
        p = a.lerp(b, k / n)
        q = a.lerp(b, (k + 1) / n)
        d = (q - p)
        lado = Vector((d.y, -d.x, 0)).normalized() * 0.55
        g = Malha()
        g.poligono([p - lado, q - lado, q + lado, p + lado], rampa)
        g.poligono([p + lado, q + lado, q - lado, p - lado], rampa)
        for s in (-1, 1):
            g.tubo(p + lado * s + Vector((0, 0, 0.3)), q + lado * s + Vector((0, 0, 0.3)), 0.08, rampa, seg=5)
        g.tubo((p.x, p.y, L.Z0), (p.x, p.y, p.z), 0.06, mat("comboio_pilar", (0.95, 0.93, 0.88)), seg=5)
        o = g.objeto(f"escorrega_{k}", col)
        pecas.append(o)
    f0 = F("m04", 12.8)
    for k, o in enumerate(pecas):
        surgir(o, f0 + k * 10, dur=8)
    # caixas a descer
    fim = f0 + n * 10 + 10
    cur = mover.curva("escorrega_rota", [tuple(a + Vector((0, 0, 0.3))), tuple(b + Vector((0, 0, 0.3)))], col, fechada=False)
    for k in range(3):
        cx = Malha()
        cx.caixa((0, 0, 0.22), (0.5, 0.45, 0.4), mat("caixa_0", (0.62, 0.45, 0.28)))
        o = cx.objeto(f"escorrega_caixa_{k}", col)
        mover.circuito(o, cur, 1.6 * ctx.fps, fase=k / 3)
        mover.visivel(o, fim + k * 16)
    ctx.escorrega_fim = fim


def etiquetas(ctx):
    """Fevereiro: máquina que imprime etiquetas para as caixas."""
    col = ctx.col("comboio")
    p = L.ETIQUETAS
    cinza = mat("impressora", (0.82, 0.83, 0.85), rug=0.4)
    g = Malha()
    g.bloco(p.x - 1.4, p.x + 1.4, p.y - 1.0, p.y + 1.0, L.Z0, L.Z0 + 1.6, cinza)
    g.bloco(p.x - 1.2, p.x + 1.2, p.y - 1.05, p.y - 0.95, L.Z0 + 1.2, L.Z0 + 1.45, mat_luz("impressora_ecra", (0.4, 0.9, 0.5), 3.0))
    o = g.objeto("etiquetas", col)
    surgir(o, ctx.F("m02", 9.0))
    g = Malha()
    g.bloco(-0.5, 0.5, -1.0, 0.0, 0.0, 0.01, mat("etiqueta", (0.97, 0.97, 0.95), rug=0.6))
    fita = g.objeto("etiquetas_fita", col, loc=(p.x, p.y - 1.0, L.Z0 + 0.9))
    oscilar(fita, "scale", 1, 0.55, 0.45, 1.5 * ctx.fps)
    mover.visivel(fita, ctx.F("m02", 9.5))


# ---------------------------------------------------------------- torre panorâmica (lugar 4)


def torre(ctx):
    F = ctx.F
    col = ctx.col("torre")
    azul = ctx.cores["lugar4"]
    branco = mat("torre_branco", (0.92, 0.93, 0.95), rug=0.35)
    azul_m = mat("torre_azul", azul, rug=0.35, metal=0.2)
    vidro = mat("torre_vidro", (0.08, 0.12, 0.18), rug=0.05, **{"Coat Weight": 1.0})
    ecras = mat_luz("torre_ecras", (0.45, 0.75, 1.0), 5.0)
    t = L.TORRE
    f0, f1 = F("m03", 0.6), F("m03", 6.0)
    g = Malha()
    g.cilindro((t.x, t.y, L.Z0), 1.5, L.TORRE_H, branco, seg=20)
    for k in range(1, 9):
        g.cilindro((t.x, t.y, L.Z0 + k * L.TORRE_H / 9), 1.62, 0.25, azul_m, seg=20)
    g.cilindro((t.x, t.y, L.Z0 + L.TORRE_H), 3.2, 1.0, azul_m, seg=24)
    g.cilindro((t.x, t.y, L.Z0 + L.TORRE_H + 1.0), 2.4, 2.4, vidro, seg=24)
    g.cilindro((t.x, t.y, L.Z0 + L.TORRE_H + 3.4), 3.0, 0.6, azul_m, seg=24, raio_topo=0.6)
    # câmaras viradas para cada diversão
    alvos = [L.CARROSSEL, L.ESTACAO, L.CASA, L.PALCO, L.RODA, L.PRACA]
    cam_m = mat("camara_corpo", (0.15, 0.16, 0.18), rug=0.4)
    lente = mat_luz("camara_lente", (0.3, 0.6, 1.0), 3.0)
    for a in alvos:
        d = (a - t)
        d.z = 0
        d.normalize()
        p = Vector((t.x, t.y, L.Z0 + L.TORRE_H + 0.6)) + d * 3.4
        g.caixa(tuple(p), (0.5, 0.5, 0.45), cam_m, rot=math.atan2(d.y, d.x) + math.pi / 2)
        g.esfera(tuple(p + d * 0.32), 0.15, lente, seg=8)
    fuste = g.objeto("torre", col)
    crescer(fuste, f0, f1)
    # cabine de controlo na base, com uma parede de ecrãs virada para sul
    g = Malha()
    g.bloco(t.x - 4.5, t.x + 4.5, t.y - 6.5, t.y - 2.0, L.Z0, L.Z0 + 3.6, branco)
    g.bloco(t.x - 4.6, t.x + 4.6, t.y - 6.6, t.y - 1.9, L.Z0 + 3.6, L.Z0 + 3.9, azul_m)
    for i in range(4):
        for j in range(2):
            g.bloco(t.x - 4.0 + i * 2.05, t.x - 2.2 + i * 2.05, t.y - 6.56, t.y - 6.5, L.Z0 + 0.9 + j * 1.35, L.Z0 + 2.05 + j * 1.35, ecras)
    base = g.objeto("torre_base", col)
    surgir(base, F("m03", 4.0))
    s = letreiro(ctx, "lugar4")
    if s:
        t_txt = texto("torre_letreiro", s, col, (t.x, t.y - 6.75, L.Z0 + 3.9), 0.7, mat_luz("torre_letreiro", azul, 5.0), largura=8.4)
        mover.visivel(t_txt, F("m03", 5.0))
    emissao(ecras, [0, F("m03", 6.0), F("m03", 7.0)], [0.0, 0.0, 5.0])
    # anel panorâmico que sobe e desce (a partir de abril)
    g = Malha()
    g.cilindro((0, 0, 0), 4.2, 2.2, vidro, seg=28)
    g.cilindro((0, 0, -0.2), 4.4, 0.3, azul_m, seg=28)
    g.cilindro((0, 0, 2.2), 4.4, 0.3, azul_m, seg=28)
    anel = g.objeto("torre_anel", col, loc=(t.x, t.y, L.Z0 + 1.0))
    oscilar(anel, "location", 2, L.Z0 + 19.0, 17.0, 40 * ctx.fps, fase=0.5)
    mover.visivel(anel, F("m03", 6.0))
    # uma luz na cor do lugar 4 em cada diversão (março): a torre vê tudo
    farol = mat_luz("farol_torre", ctx.cores["lugar4"], 0.0)
    fb = F("m03", 8.2)
    emissao(farol, [0, fb, fb + 8, fb + 20], [0.0, 0.0, 30.0, 12.0])
    sitios = [L.CARROSSEL + Vector((0, 0, 11.9)), L.ESTACAO + Vector((0, -2.6, 4.6)), L.CASA + Vector((0, -L.CASA_P / 2 - 0.5, L.CASA_H + 6.0)),
              L.BILHETEIRA + Vector((0, 0, 3.7)), L.PALCO + Vector((0, 0, 11.0))]
    g = Malha()
    for p in sitios:
        g.esfera(tuple(p), 0.32, farol, seg=10)
    o = g.objeto("farois_torre", col)
    mover.visivel(o, fb)


# ---------------------------------------------------------------- casa dos robôs (lugar 2)


def robo_malha(nome, col, pai=None, esc=1.0):
    violeta = mat("robo_violeta", (0.49, 0.42, 0.95), rug=0.3, metal=0.3)
    branco = mat("robo_branco", (0.95, 0.95, 0.97), rug=0.3)
    olhos = mat_luz("robo_olhos", (0.6, 0.95, 1.0), 6.0)
    g = Malha()
    g.cilindro((0, 0, 0.12), 0.32 * esc, 0.75 * esc, branco, seg=14, raio_topo=0.28 * esc)
    g.cilindro((0, 0, 0.0), 0.36 * esc, 0.14 * esc, violeta, seg=14)
    g.esfera((0, 0, 1.08 * esc), 0.3 * esc, violeta, seg=12, esc=(1.0, 1.0, 0.85))
    for sx in (-0.11, 0.11):
        g.esfera((sx * esc, -0.25 * esc, 1.1 * esc), 0.06 * esc, olhos, seg=6)
    g.tubo((0, 0, 1.3 * esc), (0, 0, 1.6 * esc), 0.02 * esc, branco, seg=4)
    g.esfera((0, 0, 1.62 * esc), 0.06 * esc, olhos, seg=6)
    for sx in (-1, 1):
        g.tubo((sx * 0.34 * esc, 0, 0.75 * esc), (sx * 0.5 * esc, -0.1 * esc, 0.35 * esc), 0.06 * esc, violeta, seg=5)
    return g.objeto(nome, col, pai)


def casa_robos(ctx):
    F = ctx.F
    col = ctx.col("casa")
    vio = ctx.cores["lugar2"]
    parede = mat("casa_parede_robos", (0.93, 0.92, 0.96), rug=0.6)
    violeta = mat("casa_violeta", vio, rug=0.4)
    escuro = mat("casa_escuro", (0.06, 0.05, 0.09), rug=0.6)
    ecra = mat_luz("casa_painel", (0.55, 0.5, 1.0), 0.0)
    c = L.CASA
    x0, x1 = c.x - L.CASA_L / 2, c.x + L.CASA_L / 2
    y0, y1 = c.y - L.CASA_P / 2, c.y + L.CASA_P / 2
    feito = F("abertura", 15.0)
    g = Malha()
    g.bloco(x0, x1, y0, y1, L.Z0, L.Z0 + L.CASA_H, parede)
    g.bloco(x0 - 0.2, x1 + 0.2, y0 - 0.2, y1 + 0.2, L.Z0 + L.CASA_H, L.Z0 + L.CASA_H + 0.5, violeta)
    # frontão triangular
    g.prisma([(c.x - 8, y0 - 0.25), (c.x + 8, y0 - 0.25), (c.x + 8, y0 + 0.3), (c.x - 8, y0 + 0.3)], L.Z0 + L.CASA_H + 0.5, L.Z0 + L.CASA_H + 0.6, violeta)
    g.poligono([(c.x - 8, y0 - 0.3, L.Z0 + L.CASA_H + 0.5), (c.x + 8, y0 - 0.3, L.Z0 + L.CASA_H + 0.5), (c.x, y0 - 0.3, L.Z0 + L.CASA_H + 5.5)], violeta)
    g.poligono([(c.x + 8, y0 - 0.3, L.Z0 + L.CASA_H + 0.5), (c.x - 8, y0 - 0.3, L.Z0 + L.CASA_H + 0.5), (c.x, y1, L.Z0 + L.CASA_H + 5.5)], violeta)
    # porta em arco (escura por dentro)
    g.bloco(c.x - 3.2, c.x + 3.2, y0 - 0.05, y0 + 0.4, L.Z0, L.Z0 + 4.6, escuro)
    g.cilindro((c.x, y0 - 0.04, L.Z0 + 4.6), 3.2, 0.44, escuro, seg=24, eixo="Y")
    # painel de controlo na parede (acende-se em fevereiro)
    g.bloco(c.x + 5.0, c.x + 11.0, y0 - 0.1, y0, L.Z0 + 2.4, L.Z0 + 6.2, ecra)
    casa = g.objeto("casa_robos", col)
    crescer(casa, feito - 36, feito)
    fp = F("m02", 9.5)
    emissao(ecra, [0, fp, fp + 10], [0.0, 0.0, 4.0])
    s = letreiro(ctx, "lugar2")
    if s:
        letras = mat_luz("casa_letreiro", vio, 6.0)
        t = texto("casa_letreiro", s, col, (c.x, y0 - 0.5, L.Z0 + L.CASA_H + 1.0), 1.5, letras, largura=10.0)
        mover.visivel(t, F("m02", 1.0))
    # persiana da porta: sobe em fevereiro
    g = Malha()
    g.bloco(-3.3, 3.3, -0.1, 0.1, 0.0, 4.6, mat("persiana", (0.72, 0.7, 0.78), rug=0.5, metal=0.5))
    pers = g.objeto("casa_persiana", col, loc=(c.x, y0 - 0.3, L.Z0))
    fa = F("m02", 0.6)
    util.animar(pers, "scale", [0, fa, fa + 30], [1.0, 1.0, 0.02], index=2, interp="BEZIER")
    mover.visivel(pers, feito, fa + 30)
    # março: segunda sala (para o público); maio: oficina; novembro: módulos iguais
    g = Malha()
    s2 = L.SALA2
    g.bloco(s2.x - 4, s2.x + 4, s2.y - 6, s2.y + 6, L.Z0, L.Z0 + 6.0, parede)
    g.bloco(s2.x - 4.1, s2.x + 4.1, s2.y - 6.1, s2.y + 6.1, L.Z0 + 6.0, L.Z0 + 6.4, violeta)
    g.bloco(s2.x - 3, s2.x + 3, s2.y - 6.1, s2.y - 6.0, L.Z0 + 1.2, L.Z0 + 4.8, mat_luz("sala2_vidro", (1.0, 0.92, 0.8), 2.5))
    sala = g.objeto("casa_sala2", col)
    surgir(sala, F("m03", 10.5), dur=18)
    g = Malha()
    o = L.OFICINA
    g.bloco(o.x - 5, o.x + 5, o.y - 6, o.y + 6, L.Z0, L.Z0 + 6.5, parede)
    g.bloco(o.x - 5.1, o.x + 5.1, o.y - 6.1, o.y + 6.1, L.Z0 + 6.5, L.Z0 + 6.9, violeta)
    g.bloco(o.x - 3.5, o.x + 3.5, o.y - 6.1, o.y - 6.0, L.Z0, L.Z0 + 4.2, escuro)
    of = g.objeto("casa_oficina", col)
    surgir(of, F("m05", 0.3), dur=18)
    mo = mat_luz("oficina_letreiro", vio, 5.0)
    t = texto("oficina_letreiro", "OFICINA", col, (o.x, o.y - 6.2, L.Z0 + 4.8), 0.9, mo)
    mover.visivel(t, F("m05", 1.0))
    # novembro: seis módulos iguais encostados à casa
    for k in range(6):
        g = Malha()
        mx = x0 - 13.0 - (k % 3) * 4.2
        my = c.y - 3 + (k // 3) * 4.2
        g.bloco(-1.9, 1.9, -1.9, 1.9, 0.0, 3.6, parede)
        g.bloco(-1.95, 1.95, -1.95, 1.95, 3.6, 3.85, violeta)
        g.bloco(-1.0, 1.0, -1.96, -1.9, 1.2, 2.6, mat_luz("modulo_janela", (0.7, 0.65, 1.0), 2.5))
        m = g.objeto(f"casa_modulo_{k}", col, loc=(mx, my, L.Z0))
        surgir(m, F("m11", 14.0) + k * 6, dur=10)


def robos(ctx):
    """Fevereiro: um robô sai da casa e divide-se em seis, que vão para a bilheteira, o algodão doce e os carrinhos.
    Abril: um comboio de robôs sai para a vila e, em três casas, acende-se um letreiro na cor do grupo.
    Maio: a oficina faz robôs novos."""
    F = ctx.F
    col = ctx.col("robos")
    c = L.CASA
    porta = Vector((c.x, c.y - L.CASA_P / 2 - 1.5, L.Z0))
    f0 = F("m02", 1.4)
    destinos = [L.BILHETEIRA + Vector((2.2, 1.5, 0)), Vector((34.0, L.ROULOTES_Y + 3.2, L.Z0)), L.CHOQUE + Vector((-8.6, 0, 0)),
                L.CARROSSEL + Vector((9.6, -2.0, 0)), L.ESTACAO + Vector((3.0, -5.6, 0)), L.PRACA + Vector((6.0, 4.0, 0))]
    for k, dest in enumerate(destinos):
        o = robo_malha(f"robo_{k}", col)
        sai = f0 + 10
        divide = F("m02", 3.2) + k * 4
        # todos saem juntos (no mesmo sítio) e separam-se; depois cada um vai para o seu lugar
        meio = porta + Vector((-7.5 + 3.0 * k, -3.0, 0))
        util.animar_vetor(o, "location", [0, sai, divide, divide + 12], [tuple(porta + Vector((0, 2.0, 0)))] * 2 + [tuple(porta)] * 1 + [tuple(meio)])
        mover.ao_longo(o, [meio, dest], divide + 14, divide + 14 + int((dest - meio).length / 1.6 * ctx.fps), passo=3)
        mover.visivel(o, sai if k == 0 else divide, recursivo=True)
        if k > 0:
            for i in range(3):
                util.animar(o, "scale", [divide, divide + 10], [0.2, 1.0], index=i, interp="BEZIER")
        oscilar(o, "rotation_euler", 1, 0.0, 0.05, 0.6 * ctx.fps, fase=k * 0.2)
    # abril: um comboio de robôs sai pela porta (primeiro plano) e, depois do corte, sobe a rua da vila
    alt = ctx.altura_encosta
    corte = F("m04", 4.4)
    fa = F("m04", 0.6)
    dur = max(30, corte - fa - 4 * 12 - 2)
    for k in range(5):
        o = robo_malha(f"robo_vila_{k}", col, esc=0.9)
        a = fa + k * 12
        # cada um pára um pouco atrás do anterior, em fila
        rota_a = [porta, porta + Vector((0, -2, 0)), Vector((c.x + 12.0 - 1.5 * k, porta.y - 3.0, L.Z0))]
        mover.ao_longo(o, rota_a, a, a + dur, passo=3, ease=False)
        util.animar_vetor(o, "location", [max(a + dur + 1, corte - 1)], [tuple(rota_a[-1])])
        rota_b = [Vector((x, y - 4.0 * k, alt(x, y - 4.0 * k))) for x, y in ((c.x + 20, 118.0), (c.x + 21, 138.0), (c.x + 22, 152.0))]
        mover.ao_longo(o, rota_b, corte, F("m04", 7.0) + k * 4, passo=3, ease=False)
        mover.visivel(o, a, F("m04", 9.4))
    # numa casa ao pé de cada um dos três sítios, acende-se um letreiro na cor do grupo (um a um)
    escolhidas = []
    for i, (x, y) in enumerate(((c.x + 22, 158.0), (c.x + 40, 165.0), (c.x + 4, 172.0))):
        casa = min((k for k in ctx.casas_vila if k not in escolhidas), key=lambda k: (k[0] - x) ** 2 + (k[1] - y) ** 2)
        escolhidas.append(casa)
        cx, cy, larg, prof, z, h = casa
        luz = mat_luz(f"vila_luz_robos_{i}", ctx.cores["lugar2"], 0.0)
        fc = F("m04", 7.0 + 0.6 * i)
        emissao(luz, [0, fc, fc + 6, fc + 18], [0.0, 0.0, 25.0, 12.0])
        g = Malha()
        g.bloco(cx - min(2.4, larg / 2 - 0.6), cx + min(2.4, larg / 2 - 0.6), cy - prof / 2 - 0.25, cy - prof / 2 - 0.05, z + h - 1.9, z + h - 0.6, luz)
        o = g.objeto(f"vila_letreiro_robos_{i}", col)
        mover.visivel(o, fc)
    # maio: robôs novos saem da oficina e vão pôr a funcionar as chávenas (diversão nova)
    o_porta = L.OFICINA + Vector((0, -7.5, 0))
    for k in range(4):
        o = robo_malha(f"robo_novo_{k}", col, esc=0.85)
        a = F("m05", 2.5) + k * 22
        dest = Vector((28.0 + 3.2 * k, 22.0, L.Z0))
        mover.ao_longo(o, [o_porta, o_porta + Vector((0, -4, 0)), dest], a, a + 4 * ctx.fps, passo=3)
        mover.visivel(o, a)


def chavenas(ctx):
    """Maio: diversão nova posta a funcionar pelos robôs da oficina: chávenas que giram sozinhas."""
    F = ctx.F
    col = ctx.col("casa")
    c = L.CHAVENAS
    vio = ctx.cores["lugar2"]
    base = mat("chavenas_base", (0.92, 0.9, 0.95), rug=0.5)
    cores = [mat(f"chavena_{i}", cc, rug=0.3) for i, cc in enumerate([vio, (0.95, 0.55, 0.7), (0.3, 0.75, 0.95), (0.98, 0.8, 0.3)])]
    g = Malha()
    g.cilindro((c.x, c.y, L.Z0), 7.0, 0.35, base, seg=36)
    plat = g.objeto("chavenas_base", col)
    surgir(plat, F("m05", 1.0), dur=16)
    rotor = vazio("chavenas_rotor", col, loc=(c.x, c.y, L.Z0 + 0.35))
    for k in range(4):
        a = 2 * math.pi * k / 4
        piv = vazio(f"chavena_{k}", col, rotor, loc=(4.2 * math.cos(a), 4.2 * math.sin(a), 0))
        g = Malha()
        g.cilindro((0, 0, 0), 1.0, 1.1, cores[k], seg=16, raio_topo=1.35)
        g.cilindro((0, 0, 1.1), 0.12, 0.7, base, seg=6)
        g.esfera((1.45, 0, 0.65), 0.35, cores[k], seg=8, esc=(0.6, 0.25, 1.0))
        g.objeto(f"chavena_{k}_m", col, piv)
        girar(piv, F("m05", 7.0), ctx.n, 4 * ctx.fps)
    girar(rotor, F("m05", 6.5), ctx.n, 10 * ctx.fps, sentido=-1)
    mover.visivel(rotor, F("m05", 2.0))


# ---------------------------------------------------------------- palco (lugar 5) e carrinhos de choque


def palco(ctx):
    F = ctx.F
    col = ctx.col("palco")
    verm = ctx.cores["lugar5"]
    raiz = vazio("palco", col, loc=tuple(L.PALCO))
    raiz.rotation_euler = (0, 0, L.PALCO_ROT)
    ctx.pais["lugar5"] = raiz
    tabuado = mat("palco_tabuado", (0.25, 0.18, 0.12), rug=0.7)
    preto = mat("palco_preto", (0.04, 0.04, 0.045), rug=0.6)
    trelica = mat("palco_trelica", (0.75, 0.76, 0.78), rug=0.35, metal=0.8)
    vermelho = mat("palco_vermelho", verm, rug=0.5)
    g = Malha()
    g.bloco(-9, 9, -5, 5, 0.0, 1.4, tabuado)
    g.bloco(-9, 9, 4.5, 5.2, 1.4, 9.0, vermelho)
    for sx in (-8.6, 8.6):
        g.trelica((sx, -4.6, 0.0), (sx, -4.6, 9.8), 0.5, 0.5, trelica, passo=0.8, r=0.04)
        g.trelica((sx, 4.2, 0.0), (sx, 4.2, 9.8), 0.5, 0.5, trelica, passo=0.8, r=0.04)
        g.trelica((sx, -4.6, 9.8), (sx, 4.2, 9.8), 0.5, 0.5, trelica, passo=0.8, r=0.04)
    g.trelica((-8.6, -4.6, 9.8), (8.6, -4.6, 9.8), 0.5, 0.5, trelica, passo=0.8, r=0.04)
    g.trelica((-8.6, 4.2, 9.8), (8.6, 4.2, 9.8), 0.5, 0.5, trelica, passo=0.8, r=0.04)
    # altifalantes
    for sx in (-11.0, 11.0):
        g.bloco(sx - 1.2, sx + 1.2, -2.5, -0.5, 0.0, 4.8, preto)
        for z in (1.2, 2.6, 3.9):
            g.cilindro((sx, -2.52, z), 0.45, 0.04, trelica, seg=14, eixo="Y")
    o = g.objeto("palco_m", col, raiz)
    crescer(o, F("abertura", 13.0), F("abertura", 15.5))
    s = letreiro(ctx, "lugar5")
    if s:
        m = mat_luz("palco_letreiro", (1.0, 0.95, 0.88), 5.0)
        t = texto("palco_letreiro", s, col, (0.0, -4.95, 10.05), 1.1, m, pai=raiz, largura=15.0)
        mover.visivel(t, F("abertura", 15.5))
    # cartazes laterais
    cores = [(0.95, 0.42, 0.42), (0.98, 0.8, 0.3), (0.3, 0.62, 0.95)]
    for i, sx in enumerate((-15.0, 15.0, 19.0)):
        g = Malha()
        g.bloco(sx - 1.8, sx + 1.8, -0.1, 0.1, 1.0, 5.6, mat(f"cartaz_{i}", cores[i], rug=0.6))
        g.bloco(sx - 0.1, sx + 0.1, 0.1, 0.3, 0.0, 1.0, preto)
        cz = g.objeto(f"palco_cartaz_{i}", col, raiz)
        surgir(cz, F("m01", 3.0) + i * 90)


def choque(ctx):
    F = ctx.F
    col = ctx.col("choque")
    c = L.CHOQUE
    chao_m = mat("choque_chao", (0.18, 0.19, 0.22), rug=0.25, metal=0.6)
    borda = mat("choque_borda", (0.95, 0.78, 0.2), rug=0.4)
    teto = mat("choque_teto", (0.25, 0.27, 0.32), rug=0.5, metal=0.6)
    luz = mat_luz("choque_luz", (1.0, 0.9, 0.6), 4.0, noite=True, base=1.0)
    g = Malha()
    g.bloco(c.x - 8, c.x + 8, c.y - 5.5, c.y + 5.5, L.Z0, L.Z0 + 0.3, chao_m)
    for sx, sy, lx, ly in ((0, -5.5, 16.4, 0.4), (0, 5.5, 16.4, 0.4), (-8, 0, 0.4, 11.4), (8, 0, 0.4, 11.4)):
        g.caixa((c.x + sx, c.y + sy, L.Z0 + 0.5), (lx, ly, 0.6), borda)
    for sx in (-7.8, 7.8):
        for sy in (-5.3, 5.3):
            g.cilindro((c.x + sx, c.y + sy, L.Z0), 0.15, 4.8, borda, seg=8)
    g.bloco(c.x - 8.4, c.x + 8.4, c.y - 5.9, c.y + 5.9, L.Z0 + 4.8, L.Z0 + 5.1, teto)
    for k in range(18):
        g.esfera((c.x - 8.2 + k * 16.4 / 17, c.y - 5.95, L.Z0 + 4.95), 0.12, luz, seg=6)
    arena = g.objeto("choque", col)
    surgir(arena, F("abertura", 15.5), dur=14)
    cores = [(0.9, 0.2, 0.2), (0.2, 0.5, 0.95), (0.98, 0.78, 0.1), (0.2, 0.75, 0.4), (0.95, 0.45, 0.75), (0.95, 0.55, 0.15)]
    r = random.Random(11)
    for k, cc in enumerate(cores):
        g = Malha()
        m = mat(f"carrinho_{k}", cc, rug=0.25, metal=0.3)
        g.prisma([(-0.75, -1.0), (0.75, -1.0), (0.85, 0.6), (0.4, 1.1), (-0.4, 1.1), (-0.85, 0.6)], 0.15, 0.75, m)
        g.cilindro((0, 0, 0.1), 1.05, 0.2, mat("carrinho_borracha", (0.05, 0.05, 0.05), rug=0.8), seg=16)
        g.tubo((0, -0.6, 0.75), (0, -0.6, 4.7), 0.025, borda, seg=4)
        o = g.objeto(f"carrinho_{k}", col)
        ax, ay = r.uniform(4.2, 6.2), r.uniform(2.4, 3.8)
        wx, wy = r.uniform(0.8, 1.3), r.uniform(1.1, 1.7)
        ph = r.uniform(0, 6.28)
        per = 12 * ctx.fps
        fs = list(range(0, per + 1, 4))
        locs, yaws = [], []
        for f in fs:
            t = 2 * math.pi * f / per
            x = c.x + ax * math.sin(wx * t + ph)
            y = c.y + ay * math.sin(wy * t * 2 + ph * 0.5)
            locs.append((x, y, L.Z0 + 0.3))
            dx = ax * wx * math.cos(wx * t + ph)
            dy = ay * wy * 2 * math.cos(wy * t * 2 + ph * 0.5)
            yaws.append(math.atan2(-dx, dy))
        for i in range(len(yaws) - 1):
            while yaws[i + 1] - yaws[i] > math.pi:
                yaws[i + 1] -= 2 * math.pi
            while yaws[i + 1] - yaws[i] < -math.pi:
                yaws[i + 1] += 2 * math.pi
        for i in range(2):
            fc = util.animar(o, "location", fs, [l[i] for l in locs], index=i)
            fc.modifiers.new("CYCLES")
        util.animar(o, "location", [0], [L.Z0 + 0.3], index=2)
        fc = util.animar(o, "rotation_euler", fs, yaws, index=2)
        fc.modifiers.new("CYCLES")
        mover.visivel(o, F("m01", 0.0))


def construir(ctx):
    ctx.pais = {}
    carrossel(ctx)
    comboio(ctx)
    escorrega(ctx)
    etiquetas(ctx)
    torre(ctx)
    casa_robos(ctx)
    robos(ctx)
    chavenas(ctx)
    palco(ctx)
    choque(ctx)
    roda(ctx)
    entrada_roda(ctx)
