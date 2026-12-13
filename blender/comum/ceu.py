# Céu real (HDRI do Poly Haven) por cena, com transições suaves, e a composição: neblina ao longe
# (passe Mist) e brilho nas luzes fortes. Cada tema dá os seus LOOKS por cena.
#
# Um look: ceu (nome do HDRI), forca (intensidade do céu), expo (exposição), noite (0..1, puxa para azul)
# e outros valores globais que os materiais leem do grupo "Controlo" (ex.: natal, chuva).

import math

import bpy

from rc import mundo as rcm
from rc import util

BLEND_S = 2.2
AZUL_NOITE = rcm.AZUL_NOITE


def criar_controlo(globais):
    ng = bpy.data.node_groups.new("Controlo", "ShaderNodeTree")
    saida = ng.nodes.new("NodeGroupOutput")
    for i, nome in enumerate(globais):
        ng.interface.new_socket(nome, in_out="OUTPUT", socket_type="NodeSocketFloat")
        v = ng.nodes.new("ShaderNodeValue")
        v.name = v.label = nome
        v.location = (-300, -i * 120)
        v.outputs[0].default_value = 0.0
        ng.links.new(v.outputs[0], saida.inputs[i])
    return ng


def amostras_look(cena, looks, padrao, eventos=()):
    """Sequência de (frame, look_a, look_b, t) com transições suaves entre cenas e eventos a meio de uma cena
    (`eventos`: (cena, segundos, duração, alterações))."""
    fps = cena["fps"]
    blend = round(BLEND_S * fps)
    mudancas = []
    for s in cena["cenas"]:
        base = {**padrao, **looks[s["id"]]}
        mudancas.append((s["inicio"], blend, base))
        for cid, seg, dur, alt in eventos:
            if cid == s["id"]:
                mudancas.append((s["inicio"] + round(seg * fps), round(dur * fps), {**base, **alt}))
    mudancas.sort(key=lambda m: m[0])
    amostras = [(0, mudancas[0][2], mudancas[0][2], 1.0)]
    atual = mudancas[0][2]
    for inicio, dur, alvo in mudancas[1:]:
        dur = max(1, dur)
        for k in range(0, dur + 1, 3):
            t = util.ease_in_out_sine(min(1.0, k / dur))
            amostras.append((inicio + k, atual, alvo, t))
        amostras.append((inicio + dur, atual, alvo, 1.0))
        atual = alvo
    return amostras


def valor(a, b, t, chave):
    return a[chave] + (b[chave] - a[chave]) * t


def composicao(amostras, nomes, mist=(30.0, 420.0), bloom=0.5):
    """Neblina (cor do horizonte do céu de cada cena) e brilho das luzes fortes."""
    sc = bpy.context.scene
    sc.view_layers[0].use_pass_mist = True
    ms = sc.world.mist_settings
    ms.start, ms.depth = mist
    ms.falloff = "QUADRATIC"
    horiz = {n: rcm.sol_do_ceu(n, bpy.data.images.load(rcm.caminho_ceu(n), check_existing=True))["horizonte"] for n in nomes}

    ng = bpy.data.node_groups.new("Composição", "CompositorNodeTree")
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    sc.compositing_node_group = ng
    N, L = ng.nodes, ng.links
    rl = N.new("CompositorNodeRLayers")
    out = N.new("NodeGroupOutput")
    cor = N.new("CompositorNodeRGB")
    cor.name = "cor_neblina"
    fator = N.new("ShaderNodeMath")
    fator.name = "intensidade"
    fator.operation = "MULTIPLY"
    fator.use_clamp = True
    L.new(rl.outputs["Mist"], fator.inputs[0])
    mix = N.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    L.new(fator.outputs[0], mix.inputs[0])
    L.new(rl.outputs["Image"], mix.inputs[6])
    L.new(cor.outputs[0], mix.inputs[7])
    g = N.new("CompositorNodeGlare")
    g.name = "brilho"
    g.inputs["Type"].default_value = "Bloom"
    g.inputs["Quality"].default_value = "Medium"
    g.inputs["Threshold"].default_value = 1.0
    g.inputs["Smoothness"].default_value = 0.3
    g.inputs["Strength"].default_value = bloom
    g.inputs["Size"].default_value = 0.6
    L.new(mix.outputs[2], g.inputs["Image"])
    L.new(g.outputs["Image"], out.inputs[0])

    def cor_look(lk):
        hz = horiz[lk["ceu"]]
        return [hz[i] * lk["forca"] * (1 + (AZUL_NOITE[i] - 1) * lk["noite"]) for i in range(3)]

    frames = [a[0] for a in amostras]
    cores = []
    for _, la, lb, t in amostras:
        ca, cb = cor_look(la), cor_look(lb)
        cores.append([ca[i] + (cb[i] - ca[i]) * t for i in range(3)])
    for i in range(3):
        util.animar(ng, 'nodes["cor_neblina"].outputs[0].default_value', frames, [c[i] for c in cores], index=i)
    util.animar(ng, 'nodes["intensidade"].inputs[1].default_value', frames, [valor(a, b, t, "neblina") for _, a, b, t in amostras])
    return ng


def construir(ctx, looks, globais, eventos=(), mist=(30.0, 420.0), bloom=0.5, sol_alvo=None):
    """Monta o céu e a composição. `globais`: nomes dos valores do grupo Controlo animados pelos looks."""
    padrao = dict(forca=1.0, expo=0.0, noite=0.0, neblina=0.5)
    for g in globais:
        padrao.setdefault(g, 0.0)
    cena = ctx.cena
    criar_controlo(["noite"] + [g for g in globais if g != "noite"])
    nomes = []
    for l in list(looks.values()) + [e[3] for e in eventos]:
        if l.get("ceu") and l["ceu"] not in nomes:
            nomes.append(l["ceu"])
    if sol_alvo is not None:
        rcm.SOL_ALVO = sol_alvo
    w = rcm.criar_mundo(nomes)
    amostras = amostras_look(cena, looks, padrao, eventos)
    frames = [a[0] for a in amostras]
    nt = w.node_tree
    for nome in nomes:
        pesos = [(1 - t) * (a["ceu"] == nome) + t * (b["ceu"] == nome) for _, a, b, t in amostras]
        util.animar(nt, f'nodes["peso:{nome}"].outputs[0].default_value', frames, pesos)
    util.animar(nt, 'nodes["fundo"].inputs[1].default_value', frames, [valor(a, b, t, "forca") for _, a, b, t in amostras])
    sc = bpy.context.scene
    util.animar(sc, "view_settings.exposure", frames, [valor(a, b, t, "expo") for _, a, b, t in amostras])
    ctl = bpy.data.node_groups["Controlo"]
    for g in ["noite"] + [g for g in globais if g != "noite"]:
        util.animar(ctl, f'nodes["{g}"].outputs[0].default_value', frames, [valor(a, b, t, g) for _, a, b, t in amostras])
    composicao(amostras, nomes, mist=mist, bloom=bloom)
    ctx.amostras_look = amostras
    return amostras


def global_em(ctx, nome, f):
    """Valor de um global do Controlo no frame f (a partir das amostras)."""
    am = ctx.amostras_look
    k = max(i for i, a in enumerate(am) if a[0] <= f) if f >= am[0][0] else 0
    _, a, b, t = am[k]
    return valor(a, b, t, nome)
