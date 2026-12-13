# Edifícios e marcos do porto, cada um com o seu momento:
#   lugar 1: armazém (o letreiro com o nome do grupo acende-se em janeiro; em outubro cresce para trás).
#   lugar 4: torre de controlo construída em março, com ecrãs.
#   lugar 5: torre de rádio e armários; em abril, o tapete rolante junto à marina.
#   lugar 2: oficina dos robôs (a porta abre-se em maio).
#   lugar 6: pórtico de leitura dos camiões (agosto), painel de partidas (setembro), ecrã grande (dezembro).
# Os letreiros usam o nome curto do grupo de cada lugar; um lugar sem grupo fica sem letreiro.

import math
import random

import bpy
from mathutils import Matrix, Vector

from comum import mover
from comum.geo import Malha, mat, mat_luz, vazio
from rc import util

from . import layout as L


def texto(nome, s, col, loc, tam, material, peso=800, extr=0.12, rot_z=0.0, pai=None, alinhar="CENTER"):
    """Letras em pé viradas para -y (para o mar), base em loc."""
    me = util.texto_malha(s, util.fonte(peso), tamanho=tam, extrusao=extr, alinhar=alinhar)
    me.materials.append(material)
    o = util.objeto(nome, me, col, loc)
    o.rotation_euler = (math.pi / 2, 0, rot_z)
    if pai:
        o.parent = pai
    return o


def malha_texto(s, tam, largura_max, peso=800, extr=0.12, alinhar="CENTER"):
    """Malha de texto com o tamanho `tam`, encolhida por igual se ficar mais larga do que `largura_max` (m)."""
    me = util.texto_malha(s, util.fonte(peso), tamanho=tam, extrusao=extr, alinhar=alinhar)
    xs = [v.co.x for v in me.vertices]
    if xs and max(xs) - min(xs) > largura_max:
        k = largura_max / (max(xs) - min(xs))
        me.transform(Matrix.Diagonal(Vector((k, k, 1.0, 1.0))))
    return me


def letreiro(nome, s, col, loc, tam, largura_max, material, pai=None, extr=0.12):
    """Letreiro em pé virado para -y, com o texto a caber em `largura_max`."""
    me = malha_texto(s, tam, largura_max, extr=extr)
    me.materials.append(material)
    o = util.objeto(nome, me, col, loc)
    o.rotation_euler = (math.pi / 2, 0, 0)
    if pai:
        o.parent = pai
    return o


def crescer(obj, f0, f1, eixo=2):
    """Escala de 0 a 1 num eixo entre f0 e f1 (obra a subir)."""
    fs = [0, f0, f1]
    vs = [0.001, 0.001, 1.0]
    util.animar(obj, "scale", fs, vs, index=eixo, interp="BEZIER")
    mover.visivel(obj, f0)


def emissao(m, frames, valores, interp="BEZIER"):
    b = m.node_tree.nodes["Principled BSDF"]
    for l in list(m.node_tree.links):
        if l.to_socket == b.inputs["Emission Strength"]:
            m.node_tree.links.remove(l)
    util.animar(m.node_tree, 'nodes["Principled BSDF"].inputs["Emission Strength"].default_value', frames, valores, interp=interp)


# ---------------------------------------------------------------- lugar 1: armazém


def armazem(ctx):
    col = ctx.col("marcos")
    x0, x1, y0, y1 = L.ARMAZEM
    z = L.Z0
    cor = ctx.cores["lugar1"]
    chapa = util.material_pbr("armazem_chapa", "corrugated_iron_02", escala=3.0, coords="Object", tinta=(0.78, 0.8, 0.82, 1), tinta_forca=0.6)
    faixa = mat("armazem_faixa", cor, rug=0.5, metal=0.2)
    porta = util.material_pbr("armazem_porta", "corrugated_iron_02", escala=1.5, coords="Object", tinta=(0.35, 0.36, 0.38, 1), tinta_forca=0.8)
    escuro = mat("armazem_doca", (0.06, 0.06, 0.07), rug=0.8)
    g = Malha()
    h = 12.0
    g.bloco(x0, x1, y0, y1, z, z + h, chapa)
    # telhado em duas águas
    g.poligono([(x0 - 0.5, y0 - 0.5, z + h), (x1 + 0.5, y0 - 0.5, z + h), (x1 + 0.5, (y0 + y1) / 2, z + h + 3.5), (x0 - 0.5, (y0 + y1) / 2, z + h + 3.5)], chapa)
    g.poligono([(x1 + 0.5, y1 + 0.5, z + h), (x0 - 0.5, y1 + 0.5, z + h), (x0 - 0.5, (y0 + y1) / 2, z + h + 3.5), (x1 + 0.5, (y0 + y1) / 2, z + h + 3.5)], chapa)
    g.poligono([(x0, y0, z + h), (x0, (y0 + y1) / 2, z + h + 3.5), (x0, y1, z + h)], chapa)
    g.poligono([(x1, y1, z + h), (x1, (y0 + y1) / 2, z + h + 3.5), (x1, y0, z + h)], chapa)
    g.bloco(x0 - 0.05, x1 + 0.05, y0 - 0.06, y0 + 0.2, z + h - 2.4, z + h - 1.2, faixa)
    # cais de carga com portas de enrolar
    n = 6
    for i in range(n):
        x = x0 + 3.5 + i * (x1 - x0 - 7) / (n - 1)
        g.bloco(x - 2.0, x + 2.0, y0 - 0.12, y0 + 0.1, z + 1.2, z + 5.6, porta)
        g.bloco(x - 2.4, x + 2.4, y0 - 2.5, y0, z, z + 1.2, escuro)
    g.objeto("armazem", col)
    # letreiro com o nome do grupo: acende-se em janeiro
    if ctx.tem_grupo("lugar1"):
        m = mat_luz("letreiro_lugar1", cor, 0.0)
        letreiro("letreiro_lugar1", ctx.curto("lugar1").upper(), col, ((x0 + x1) / 2, y0 - 0.3, z + h - 6.6), 3.2, x1 - x0 - 6.0, m)
        f = ctx.F("m01", 8.6)
        emissao(m, [0, f, f + 10, f + 18, f + 30], [0.0, 0.0, 9.0, 3.0, 4.0])
    ctx.armazem_frente = Vector(((x0 + x1) / 2, y0, z))

    # outubro: o armazém cresce para trás: seis módulos iguais encostados à fachada norte (fora do caminho dos
    # camiões), com as portas na cor do grupo, a crescer a seguir uns aos outros
    fo = ctx.F("m10", 9.0)
    branco = mat("ampliacao_branco", (0.9, 0.92, 0.95), rug=0.4)
    for i in range(6):
        mod = Malha()
        mod.bloco(0.0, 5.5, 0.0, 3.6, 0.0, 3.2, branco)
        mod.bloco(1.2, 4.3, 3.6, 3.65, 0.3, 2.7, faixa)
        mod.bloco(-0.02, 5.52, 0.0, 3.62, 3.2, 3.45, faixa)
        o = mod.objeto(f"ampliacao_{i}", col, loc=(x1 - 6.5 - i * 6.0, y1 + 0.6, z))
        crescer(o, fo + 6 + i * 9, fo + 26 + i * 9)


# ---------------------------------------------------------------- lugar 4: torre de controlo


def torre_controlo(ctx):
    """Torre de controlo: fuste de betão e cabine de vidro em octógono, com ecrãs. Sobe em março."""
    col = ctx.col("marcos")
    p = L.TORRE
    h = L.TORRE_ALT
    betao = util.material_pbr("torre_betao", "concrete_panels", escala=4.0, coords="Object", variacao=0.15)
    faixa = mat("torre_faixa", ctx.cores["lugar4"], rug=0.4, metal=0.3)
    cobre = mat("torre_telhado", (0.2, 0.22, 0.25), rug=0.5, metal=0.5)
    vidro = mat("torre_vidro", (0.08, 0.12, 0.16), rug=0.04, **{"Coat Weight": 1.0})
    raiz = vazio("torre", col, loc=p)
    g = Malha()
    g.bloco(-5, 5, -5, 5, 0, 3.5, betao)
    g.cilindro((0, 0, 0), 3.0, h, betao, seg=16, raio_topo=2.6, liso=True)
    g.cilindro((0, 0, h), 6.2, 0.6, faixa, seg=8)
    g.cilindro((0, 0, h + 4.8), 6.6, 0.5, faixa, seg=8)
    g.cilindro((0, 0, h + 5.3), 6.0, 1.6, cobre, seg=8, raio_topo=1.0)
    g.tubo((0, 0, h + 6.9), (0, 0, h + 13.0), 0.12, cobre)
    g.tubo((1.5, 0, h + 6.2), (1.5, 0, h + 10.0), 0.08, cobre)
    g.esfera((0, 0, h + 13.1), 0.3, mat_luz("torre_aviso", (1, 0.1, 0.05), 25.0, noite=True, base=3.0))
    # cabine: oito vidros inclinados, com a luz de dentro (mais forte à noite)
    janelas = mat_luz("torre_janelas", (1.0, 0.86, 0.66), 2.4, noite=True, base=0.6)
    b_ = janelas.node_tree.nodes["Principled BSDF"]
    b_.inputs["Base Color"].default_value = (0.06, 0.07, 0.08, 1)
    b_.inputs["Roughness"].default_value = 0.06
    b_.inputs["Coat Weight"].default_value = 1.0
    ecras = mat_luz("torre_ecras", "#3ddc97", 0.0)
    for i in range(8):
        a0 = 2 * math.pi * (i - 0.5) / 8 - math.pi / 2
        a1 = 2 * math.pi * (i + 0.5) / 8 - math.pi / 2
        r0, r1 = 5.6, 6.2
        q = [(r0 * math.cos(a0), r0 * math.sin(a0), h + 0.6), (r0 * math.cos(a1), r0 * math.sin(a1), h + 0.6), (r1 * math.cos(a1), r1 * math.sin(a1), h + 4.8), (r1 * math.cos(a0), r1 * math.sin(a0), h + 4.8)]
        g.poligono(q, janelas)
        g.poligono([(x * 0.97, y * 0.97, zz) for x, y, zz in reversed(q)], vidro)
        # montante entre vidros
        g.tubo((r0 * math.cos(a0), r0 * math.sin(a0), h + 0.6), (r1 * math.cos(a0), r1 * math.sin(a0), h + 4.8), 0.12, cobre, seg=4)
    # ecrãs na parede de trás da cabine, virados para sul
    for i in range(3):
        g.bloco(-3.0 + i * 2.1, -1.2 + i * 2.1, 2.6, 2.8, h + 2.0, h + 3.4, ecras)
    g.objeto("torre_m", col, raiz)
    # março: a torre sobe; depois acendem-se os ecrãs
    f0, f1 = ctx.F("m03", 0.6), ctx.F("m03", 6.0)
    crescer(raiz, f0, f1)
    emissao(ecras, [0, f1, f1 + 20], [0.0, 0.0, 6.0])
    # um ecrã exterior com gráficos na base, a acender-se com os ecrãs
    painel = mat_luz("torre_painel", ctx.cores["lugar4"], 0.0)
    g = Malha()
    g.bloco(-4.0, 4.0, -5.4, -5.2, 4.5, 8.5, mat("painel_moldura", (0.08, 0.08, 0.09)))
    for i in range(8):
        hh = 0.6 + 2.6 * abs(math.sin(i * 1.7 + 0.4))
        g.bloco(-3.5 + i * 0.9, -2.9 + i * 0.9, -5.5, -5.4, 5.0, 5.0 + hh, painel)
    g.objeto("torre_painel_m", col, raiz)
    emissao(painel, [0, f1 + 10, f1 + 30], [0.0, 0.0, 5.0])


# ---------------------------------------------------------------- lugar 5 e lugar 2


def radio(ctx):
    col = ctx.col("marcos")
    p = L.RADIO
    vermelho = mat("radio_vermelho", ctx.cores["lugar5"], rug=0.5, metal=0.3)
    branco = mat("radio_branco", (0.9, 0.9, 0.9), rug=0.5, metal=0.3)
    cinza = mat("radio_cinza", (0.55, 0.56, 0.58), rug=0.5, metal=0.5)
    g = Malha()
    h = 36.0
    n = 6
    for i in range(n):
        a = p + Vector((0, 0, h * i / n))
        b = p + Vector((0, 0, h * (i + 1) / n))
        larg = 3.2 - 1.8 * i / n
        g.trelica(a, b, larg, larg, vermelho if i % 2 == 0 else branco, passo=2.0, r=0.06)
    for k, zz in enumerate((14.0, 22.0, 29.0)):
        a = k * 2.1
        c = p + Vector((math.cos(a) * 1.8, math.sin(a) * 1.8 - 0.5, zz))
        g.cilindro(c, 1.4 - k * 0.25, 0.5, branco, seg=16, eixo="Y", raio_topo=0.2)
    g.tubo(p + Vector((0, 0, h)), p + Vector((0, 0, h + 6)), 0.1, cinza)
    g.esfera(p + Vector((0, 0, h + 6.2)), 0.35, mat_luz("radio_aviso", (1, 0.08, 0.05), 30.0, noite=True, base=4.0))
    # armários e painéis das integrações, ligados por calhas
    for i in range(6):
        x = p.x - 14 + i * 2.6
        g.bloco(x, x + 2.0, p.y - 9, p.y - 7.6, L.Z0, L.Z0 + 2.4, cinza)
        g.bloco(x + 0.2, x + 1.8, p.y - 9.05, p.y - 9.0, L.Z0 + 1.6, L.Z0 + 2.2, mat_luz("armario_led", ctx.cores["lugar5"], 4.0))
    g.objeto("radio", col)


def oficina(ctx):
    """Oficina dos robôs (lugar 2): pavilhão com uma porta grande, de onde saem robôs novos em maio."""
    col = ctx.col("marcos")
    x0, x1, y0, y1 = L.OFICINA
    z = L.Z0
    violeta = ctx.cores["lugar2"]
    chapa = util.material_pbr("oficina_chapa", "corrugated_iron_02", escala=2.5, coords="Object", tinta=(0.88, 0.88, 0.9, 1), tinta_forca=0.7)
    faixa = mat("oficina_faixa", violeta, rug=0.5)
    g = Malha()
    g.bloco(x0, x1, y0, y1, z, z + 9.0, chapa)
    g.prisma([(x0 - 0.4, y0 - 0.4), (x1 + 0.4, y0 - 0.4), (x1 + 0.4, y1 + 0.4), (x0 - 0.4, y1 + 0.4)], z + 9.0, z + 9.4, faixa)
    g.bloco(x0 + 5, x1 - 5, y0 - 0.1, y0, z, z + 7.0, mat("oficina_interior", (0.02, 0.02, 0.03), rug=0.9))
    g.bloco(x0 - 0.05, x1 + 0.05, y0 - 0.12, y0, z + 7.4, z + 8.4, faixa)
    g.objeto("oficina", col)
    if ctx.tem_grupo("lugar2"):
        m = mat_luz("letreiro_lugar2", violeta, 5.0, noite=True, base=3.0)
        letreiro("letreiro_lugar2", ctx.curto("lugar2").upper(), col, ((x0 + x1) / 2, y0 - 0.3, z + 7.45), 0.85, x1 - x0 - 1.0, m)
    # porta de enrolar: sobe em maio
    porta = Malha()
    porta.bloco(x0 + 5, x1 - 5, y0 - 0.3, y0 - 0.15, 0.0, 7.0, util.material_pbr("oficina_porta", "corrugated_iron_02", escala=1.2, coords="Object", tinta=(0.4, 0.4, 0.42, 1), tinta_forca=0.7))
    po = porta.objeto("oficina_porta", col, loc=(0, 0, z))
    f = ctx.F("m05", 0.8)
    util.animar(po, "location", [0, f, f + 40], [z, z, z + 6.6], index=2, interp="BEZIER")
    ctx.oficina_porta = Vector(((x0 + x1) / 2, y0 - 1.5, z))


# ---------------------------------------------------------------- lugar 6: terminal novo


def painel_partidas(ctx):
    """Setembro: painel de partidas à frente do terminal, com uma linha por épico do lugar 6 (de 3 a 7);
    a meio de setembro ficam todas na cor do grupo, numa onda de cima para baixo."""
    col = ctx.col("marcos")
    pt = ctx.patios["lugar6"]
    loc = Vector((pt["x0"] - 9.0, 12.0, L.Z0))
    raiz = vazio("painel_partidas", col, loc=loc)
    moldura = mat("partidas_moldura", (0.06, 0.06, 0.07), rug=0.5)
    titulo = mat_luz("partidas_titulo", (1.0, 0.78, 0.3), 5.0)
    g = Malha()
    g.bloco(-0.3, 0.3, -0.3, 0.3, 0.0, 4.0, moldura)
    g.bloco(-5.5, 5.5, -0.4, 0.4, 4.0, 12.6, moldura)
    g.objeto("partidas_m", col, raiz)
    texto("partidas_titulo", "PARTIDAS", col, (-5.0, -0.45, 11.4), 0.9, titulo, pai=raiz, alinhar="LEFT")
    n = max(3, min(7, len(ctx.cena.get("epicosObra") or []) or 5))
    passo = 6.4 / n
    f_verde = ctx.F("m09", 4.6)
    cor_final = util.hex_rgb(ctx.cores["lugar6"])[:3]
    for i in range(n):
        z = 10.4 - i * passo
        alt = min(0.6, passo * 0.65)
        lin = mat_luz(f"partidas_linha_{i}", (1.0, 0.7, 0.2), 4.0)
        g = Malha()
        for k in range(9):
            g.bloco(-5.0 + k * 0.62, -4.5 + k * 0.62, -0.46, -0.42, z, z + alt, lin)
        g.objeto(f"partidas_linha_{i}", col, raiz)
        estado = mat_luz(f"partidas_estado_{i}", (1.0, 0.7, 0.2), 4.0)
        g = Malha()
        g.bloco(1.2, 5.0, -0.46, -0.42, z, z + alt, estado)
        g.objeto(f"partidas_estado_{i}", col, raiz)
        f = f_verde + i * 2
        for k, (c0, c1) in enumerate(zip((1.0, 0.7, 0.2), cor_final)):
            util.animar(estado.node_tree, 'nodes["Principled BSDF"].inputs["Emission Color"].default_value', [0, f, f + 3], [c0, c0, c1], index=k, interp="CONSTANT")
        emissao(estado, [0, f, f + 2, f + 10], [4.0, 4.0, 16.0, 7.0])
    mover.visivel(raiz, ctx.F("m08", 12.0))
    ctx.painel_partidas = raiz


def portico_leitura(ctx):
    """Agosto: pórtico de leitura (scanner) na entrada dos camiões do terminal; verde quase sempre, vermelho às vezes."""
    col = ctx.col("marcos")
    x, y = 64.0, 62.0
    aco = mat("scanner_aco", (0.8, 0.8, 0.82), rug=0.35, metal=0.8)
    luz = mat_luz("scanner_luz", (0.2, 1.0, 0.45), 6.0)
    raiz = vazio("scanner", col, loc=(x, y, L.Z0))
    g = Malha()
    for sx in (-1, 1):
        g.bloco(sx * 5.2 - 0.5, sx * 5.2 + 0.5, -1.2, 1.2, 0.0, 6.5, aco)
    g.bloco(-5.7, 5.7, -1.3, 1.3, 6.5, 8.0, aco)
    g.bloco(-4.6, 4.6, -1.35, -1.3, 6.7, 7.8, luz)
    g.bloco(-4.6, 4.6, 1.3, 1.35, 6.7, 7.8, luz)
    g.objeto("scanner_m", col, raiz)
    rot = mat_luz("scanner_texto", (1, 1, 1), 3.0)
    texto("scanner_txt", "ENTRADA", col, (0, -1.4, 6.95), 0.6, rot, pai=raiz)
    f0 = ctx.F("m08", 0.0)
    mover.visivel(raiz, f0 - 30)
    util.animar(raiz, "scale", [0, f0 - 30, f0], [0.001, 0.001, 1.0], index=2, interp="BEZIER")
    # vermelho em duas leituras de agosto e verde no resto
    ns = luz.node_tree
    vermelhos = [ctx.F("m08", 5.2), ctx.F("m08", 10.8)]
    fs, rs, gs_ = [0], [0.2], [1.0]
    for f in vermelhos:
        fs += [f - 1, f, f + 20, f + 21]
        rs += [0.2, 1.0, 1.0, 0.2]
        gs_ += [1.0, 0.08, 0.08, 1.0]
    util.animar(ns, 'nodes["Principled BSDF"].inputs["Emission Color"].default_value', fs, rs, index=0, interp="CONSTANT")
    util.animar(ns, 'nodes["Principled BSDF"].inputs["Emission Color"].default_value', fs, gs_, index=1, interp="CONSTANT")
    ctx.scanner = Vector((x, y, L.Z0))


def ecra_terminal(ctx):
    """Dezembro: ecrã grande num pórtico próprio ao lado do terminal, com barras a subir nas cores dos grupos."""
    col = ctx.col("marcos")
    pt = ctx.patios["lugar6"]
    x = pt["x0"] + pt["baias"] * L.PASSO_X + 0.6
    y = pt["y0"] + pt["filas"] * L.PASSO_Y / 2
    raiz = vazio("ecra_terminal", col, loc=(x, y, L.Z0 + 4.0))
    moldura = mat("ecra_moldura", (0.04, 0.04, 0.05), rug=0.4)
    fundo = mat_luz("ecra_fundo", (0.05, 0.08, 0.12), 1.0)
    g = Malha()
    g.bloco(0.0, 0.3, -5.5, 5.5, 0.0, 7.0, moldura)
    g.bloco(0.3, 0.32, -5.2, 5.2, 0.3, 6.7, fundo)
    # duas pernas até ao chão: fica de pé com o terminal de qualquer altura
    for sy in (-1, 1):
        g.bloco(0.0, 0.3, sy * 4.6 - 0.25, sy * 4.6 + 0.25, -4.0, 0.0, moldura)
    g.objeto("ecra_m", col, raiz)
    f0 = ctx.F("m12", 1.0)
    outros = [b for b in ("lugar1", "lugar2", "lugar3", "lugar4", "lugar5") if ctx.tem_grupo(b)] or ["lugar6"]
    cores = [ctx.cores["lugar6"] if i % 2 == 0 else ctx.cores[outros[(i // 2) % len(outros)]] for i in range(6)]
    for i in range(6):
        m = mat_luz(f"ecra_barra_{i}", cores[i], 6.0)
        b = Malha()
        b.bloco(0.33, 0.36, -4.6 + i * 1.6, -3.6 + i * 1.6, 0.0, 1.0, m)
        o = b.objeto(f"ecra_barra_{i}", col, raiz, loc=(0, 0, 0.8))
        alt = 1.2 + 4.2 * (i + 1) / 6 + (0.6 if i % 2 else 0)
        util.animar(o, "scale", [0, f0 + i * 6, f0 + 40 + i * 6], [0.01, 0.01, alt], index=2, interp="BEZIER")
    mover.visivel(raiz, f0 - 10)
    ctx.ecra = raiz


# ---------------------------------------------------------------- abril: tapete rolante junto à marina


def tapete(ctx):
    """Tapete rolante ao lado da marina: liga-se em abril e as caixas seguem para a carrinha."""
    col = ctx.col("marcos")
    a, b = L.TAPETE
    ferro = mat("tapete_ferro", (0.25, 0.27, 0.3), rug=0.5, metal=0.7)
    banda = mat("tapete_banda", (0.05, 0.05, 0.05), rug=0.8)
    vermelho = mat("tapete_cor", ctx.cores["lugar5"], rug=0.5)
    g = Malha()
    g.bloco(a.x, b.x, a.y - 0.7, a.y + 0.7, a.z + 0.9, a.z + 1.05, banda)
    g.bloco(a.x, b.x, a.y - 0.8, a.y - 0.7, a.z + 0.75, a.z + 1.15, ferro)
    g.bloco(a.x, b.x, a.y + 0.7, a.y + 0.8, a.z + 0.75, a.z + 1.15, ferro)
    x = a.x + 0.5
    while x < b.x:
        for sy in (-0.75, 0.75):
            g.bloco(x - 0.06, x + 0.06, a.y + sy - 0.06, a.y + sy + 0.06, a.z, a.z + 0.8, ferro)
        x += 2.5
    # caixa de comando com o botão
    g.bloco(a.x + 1.0, a.x + 1.8, a.y - 2.0, a.y - 1.3, a.z, a.z + 1.2, vermelho)
    g.objeto("tapete", col)
    botao = mat_luz("tapete_botao", (0.2, 1.0, 0.3), 0.0)
    gb = Malha()
    gb.cilindro((a.x + 1.4, a.y - 2.05, a.z + 0.95), 0.12, 0.08, botao, seg=10, eixo="Y")
    gb.objeto("tapete_botao", col)
    # faixa de luz ao longo do tapete, que se acende com ele
    luz = mat_luz("tapete_luz", ctx.cores["lugar5"], 0.0)
    gl = Malha()
    gl.bloco(a.x, b.x, a.y - 0.83, a.y - 0.8, a.z + 0.8, a.z + 1.0, luz)
    gl.objeto("tapete_faixa", col)
    liga = ctx.F("m04", 11.0)
    emissao(botao, [0, liga - 1, liga, liga + 20], [0.0, 0.0, 12.0, 5.0], interp="CONSTANT")
    emissao(luz, [0, liga, liga + 12], [0.0, 0.0, 2.2])
    # caixas de cartão a andar no tapete desde que é ligado
    caixa_m = mat("tapete_caixa", (0.6, 0.45, 0.28), rug=0.85)
    n = 9
    periodo = 90
    for i in range(n):
        g = Malha()
        g.bloco(-0.4, 0.4, -0.35, 0.35, 0.0, 0.55, caixa_m)
        o = g.objeto(f"tapete_caixa_{i}", col, loc=(a.x, a.y, a.z + 1.05))
        f0 = liga + 6 - i * periodo // n
        fc = util.animar(o, "location", [f0, f0 + periodo], [a.x + 0.4, b.x - 0.4], index=0)
        fc.modifiers.new("CYCLES")
        mover.visivel(o, liga + 6 + i * periodo // n)
    # carrinha no fim do tapete, na cor do grupo
    van = Malha()
    van.bloco(b.x + 1.0, b.x + 6.0, a.y - 1.1, a.y + 1.1, a.z + 0.5, a.z + 2.9, vermelho)
    van.bloco(b.x + 6.0, b.x + 7.4, a.y - 1.1, a.y + 1.1, a.z + 0.5, a.z + 2.2, vermelho)
    van.bloco(b.x + 6.6, b.x + 7.42, a.y - 0.9, a.y + 0.9, a.z + 1.4, a.z + 2.1, mat("vidro_carro", (0.05, 0.07, 0.09), rug=0.05))
    for xx in (b.x + 2.2, b.x + 6.2):
        for sy in (-1.12, 1.12):
            van.cilindro((xx, a.y + sy, a.z + 0.45), 0.45, 0.3, mat("pneu", (0.03, 0.03, 0.03), rug=0.8), seg=12, eixo="Y")
    van.objeto("carrinha_tapete", col)
    ctx.tapete_botao = Vector((a.x + 1.4, a.y - 2.6, a.z))


# ---------------------------------------------------------------- edifícios de fundo


def fundo(ctx):
    """Escritórios, cantina e armazéns pequenos na zona de trás do cais (só para o porto parecer vivo)."""
    col = ctx.col("marcos")
    r = random.Random(3)
    fachada = util.material_pbr("escritorio_fachada", "rectangular_facade_tiles", escala=3.0, coords="Object", variacao=0.15)
    chapa = util.material_pbr("pavilhao_chapa", "corrugated_iron_02", escala=3.0, coords="Object", tinta=(0.7, 0.72, 0.74, 1), tinta_forca=0.6)
    janelas = mat_luz("escritorio_janelas", (1.0, 0.85, 0.6), 3.0, noite=True, base=0.2)
    vidro = mat("escritorio_vidro", (0.08, 0.1, 0.13), rug=0.05, **{"Coat Weight": 1.0})
    g = Malha()
    # edifício administrativo junto à entrada (x ≈ -30, atrás da estrada)
    g.bloco(-40, -18, 58, 76, L.Z0, L.Z0 + 13, fachada)
    for k in range(3):
        g.bloco(-39.5, -18.5, 57.9, 58.0, L.Z0 + 1.5 + k * 4.0, L.Z0 + 3.8 + k * 4.0, vidro)
        g.bloco(-39.0, -19.0, 58.05, 58.1, L.Z0 + 1.7 + k * 4.0, L.Z0 + 3.6 + k * 4.0, janelas)
    # pavilhões
    for x0, x1, y0, y1, h in ((70, 88, 70, 90, 8), (-150, -132, 72, 90, 7), (-48, -34, 80, 92, 6), (12, 28, 64, 80, 7)):
        g.bloco(x0, x1, y0, y1, L.Z0, L.Z0 + h, chapa)
        g.poligono([(x0 - 0.4, y0 - 0.4, L.Z0 + h), (x1 + 0.4, y0 - 0.4, L.Z0 + h), (x1 + 0.4, (y0 + y1) / 2, L.Z0 + h + 2), (x0 - 0.4, (y0 + y1) / 2, L.Z0 + h + 2)], chapa)
        g.poligono([(x1 + 0.4, y1 + 0.4, L.Z0 + h), (x0 - 0.4, y1 + 0.4, L.Z0 + h), (x0 - 0.4, (y0 + y1) / 2, L.Z0 + h + 2), (x1 + 0.4, (y0 + y1) / 2, L.Z0 + h + 2)], chapa)
        g.poligono([(x0, y0, L.Z0 + h), (x0, (y0 + y1) / 2, L.Z0 + h + 2), (x0, y1, L.Z0 + h)], chapa)
        g.poligono([(x1, y1, L.Z0 + h), (x1, (y0 + y1) / 2, L.Z0 + h + 2), (x1, y0, L.Z0 + h)], chapa)
    g.objeto("fundo", col)


def construir(ctx):
    armazem(ctx)
    torre_controlo(ctx)
    radio(ctx)
    oficina(ctx)
    painel_partidas(ctx)
    portico_leitura(ctx)
    ecra_terminal(ctx)
    tapete(ctx)
    fundo(ctx)
