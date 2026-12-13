# Céu, luz e estações: um céu real (HDRI do Poly Haven) por mês, com transições suaves entre cenas.
# O EEVEE extrai o sol do próprio céu, por isso as sombras batem certo com as nuvens e a hora do dia.
# Também cria o grupo "Controlo", com os valores globais que os materiais leem (noite, neve, outono...).

import json
import math
import os

import bpy
import numpy as np

from . import util

BLEND_S = 2.2  # igual ao src/city/look.ts

# Céu e ambiente de cada cena. `forca`: intensidade do céu; `expo`: exposição da câmara.
# Os céus do Poly Haven vêm normalizados (o da noite é tão claro como o de dia), por isso a forca
# é que faz a hora: ao anoitecer ~0.3, de noite ~0.06, e quem ilumina são as janelas e os candeeiros.
LOOKS = {
    "abertura": dict(ceu="qwantani_dusk_2_puresky", forca=0.35, expo=-0.1, noite=0.5, neve=1.0, queda_neve=0.25),
    # inverno de sol baixo: sombras compridas na neve (um céu de nevoeiro com neve ficava tudo branco)
    "m01": dict(ceu="qwantani_morning_puresky", expo=-0.55, neve=1.0, queda_neve=0.45),
    "m02": dict(ceu="qwantani_mid_morning_puresky", expo=-0.4, neve=0.7, queda_neve=0.0),
    "m03": dict(ceu="qwantani_mid_morning_puresky"),
    "m04": dict(ceu="qwantani_noon_puresky"),
    "m05": dict(ceu="kloofendal_38d_partly_cloudy_puresky", expo=0.1),
    "m06": dict(ceu="kloofendal_48d_partly_cloudy_puresky"),
    "m07": dict(ceu="kloofendal_48d_partly_cloudy_puresky", expo=0.1),
    "m08": dict(ceu="qwantani_afternoon_puresky"),
    "m09": dict(ceu="qwantani_late_afternoon_puresky", outono=0.3, folhas=0.2),
    "m10": dict(ceu="qwantani_late_afternoon_puresky", outono=1.0, folhas=1.0),
    "m11": dict(ceu="qwantani_sunset_puresky", forca=0.7, expo=0.2, noite=0.45, outono=0.8, folhas=0.6),
    "m12": dict(ceu="qwantani_night_puresky", forca=0.07, expo=0.3, noite=0.9, neve=1.0, queda_neve=1.0),
    "fecho": dict(ceu="qwantani_night_puresky", forca=0.06, expo=0.4, noite=1.0, neve=1.0, queda_neve=0.35),
}

# Mudanças de céu a meio de uma cena: (cena, segundos, duração, alterações).
EVENTOS_CEU = []

PADRAO = dict(forca=1.0, expo=0.0, noite=0.0, neve=0.0, queda_neve=0.0, outono=0.0, folhas=0.0)
GLOBAIS = ["noite", "neve", "outono", "queda_neve", "folhas", "brilho_obra"]

# Azimute (Blender, atan2(y, x)) para onde rodar o sol de cada céu: a sudoeste, de frente-esquerda para a câmara.
SOL_ALVO = math.radians(-128)


def ceus():
    return json.load(open(os.path.join(util.RAIZ, "assets.json")))["ceus"]


def caminho_ceu(nome):
    res = ceus()["_resolucao"]
    return os.path.join(util.ASSETS, "ceus", f"{nome}_{res}.hdr")


def sol_do_ceu(nome, img):
    """Azimute do ponto mais brilhante do céu (o sol), em cache."""
    cache_f = os.path.join(util.ASSETS, "cache", "sol.json")
    cache = json.load(open(cache_f)) if os.path.exists(cache_f) else {}
    if nome not in cache or "horizonte" not in cache[nome]:
        w, h = img.size
        px = np.empty(w * h * 4, np.float32)
        img.pixels.foreach_get(px)
        px = px.reshape(h, w, 4)
        lum = px[..., 0] * 0.2126 + px[..., 1] * 0.7152 + px[..., 2] * 0.0722
        lum[: h // 2] = 0  # só acima do horizonte
        y, x = np.unravel_index(np.argmax(lum), lum.shape)
        u = (x + 0.5) / w
        v = (y + 0.5) / h
        phi = (u - 0.5) * 2 * math.pi  # = atan2(dy, -dx)
        beta = math.pi - phi  # azimute Blender atan2(dy, dx)
        elev = (v - 0.5) * math.pi
        # cor média da faixa logo acima do horizonte, para a neblina
        faixa = px[h // 2 : h // 2 + max(1, h // 32), :, :3].reshape(-1, 3)
        horizonte = [float(c) for c in np.median(faixa, axis=0)]
        cache[nome] = dict(azimute=beta, elevacao=elev, brilho=float(lum.max()), horizonte=horizonte)
        os.makedirs(os.path.dirname(cache_f), exist_ok=True)
        json.dump(cache, open(cache_f, "w"), indent=1)
    return cache[nome]


def criar_controlo():
    ng = bpy.data.node_groups.new("Controlo", "ShaderNodeTree")
    saida = ng.nodes.new("NodeGroupOutput")
    for i, nome in enumerate(GLOBAIS):
        ng.interface.new_socket(nome, in_out="OUTPUT", socket_type="NodeSocketFloat")
        v = ng.nodes.new("ShaderNodeValue")
        v.name = v.label = nome
        v.location = (-300, -i * 120)
        v.outputs[0].default_value = 0.0
        ng.links.new(v.outputs[0], saida.inputs[i])
    return ng


def criar_mundo(nomes_ceu):
    w = bpy.data.worlds.new("Céu")
    bpy.context.scene.world = w
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.name = "fundo"
    nt.links.new(bg.outputs[0], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    acc = None
    for i, nome in enumerate(nomes_ceu):
        img = bpy.data.images.load(caminho_ceu(nome), check_existing=True)
        sol = sol_do_ceu(nome, img)
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Rotation"].default_value[2] = sol["azimute"] - SOL_ALVO
        nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = img
        nt.links.new(mp.outputs[0], env.inputs[0])
        peso = nt.nodes.new("ShaderNodeValue")
        peso.name = peso.label = f"peso:{nome}"
        sc = nt.nodes.new("ShaderNodeVectorMath")
        sc.operation = "SCALE"
        nt.links.new(env.outputs[0], sc.inputs[0])
        nt.links.new(peso.outputs[0], sc.inputs["Scale"])
        if acc is None:
            acc = sc.outputs[0]
        else:
            add = nt.nodes.new("ShaderNodeVectorMath")
            add.operation = "ADD"
            nt.links.new(acc, add.inputs[0])
            nt.links.new(sc.outputs[0], add.inputs[1])
            acc = add.outputs[0]
        for j, n in enumerate((mp, env, peso, sc)):
            n.location = (-1200 + j * 220, -i * 260)
    # à noite o céu (e o sol que o EEVEE extrai dele) puxa para azul: "noite americana"
    nos = util.Nos(nt)
    ctl = util.controlo_no(nos)
    azul = nos.mix("RGBA", ctl.outputs["noite"], (1, 1, 1, 1), (*AZUL_NOITE, 1))
    tingido = nt.nodes.new("ShaderNodeVectorMath")
    tingido.operation = "MULTIPLY"
    nt.links.new(acc, tingido.inputs[0])
    nt.links.new(azul, tingido.inputs[1])
    nt.links.new(tingido.outputs[0], bg.inputs["Color"])

    # O EEVEE transforma o ponto mais brilhante do céu num sol com sombras.
    w.sun_threshold = 8.0
    w.sun_angle = math.radians(1.2)
    w.use_sun_shadow = True
    w.sun_shadow_maximum_resolution = 0.002
    w.use_sun_shadow_jitter = True
    return w


AZUL_NOITE = (0.5, 0.62, 1.0)


def neblina(amostras, nomes):
    """Perspetiva atmosférica na composição (passe Mist): ao longe, a imagem puxa para a cor do horizonte
    do céu de cada mês. Custa quase nada; um volume com a mesma função custava ~2 s por frame."""
    sc = bpy.context.scene
    sc.view_layers[0].use_pass_mist = True
    ms = sc.world.mist_settings
    ms.start = 25.0
    ms.depth = 260.0
    ms.falloff = "QUADRATIC"
    horiz = {n: sol_do_ceu(n, bpy.data.images.load(caminho_ceu(n), check_existing=True))["horizonte"] for n in nomes}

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
    L.new(mix.outputs[2], out.inputs[0])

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
    util.animar(ng, 'nodes["intensidade"].inputs[1].default_value', frames, [0.5 - 0.15 * valor(a, b, t, "noite") for _, a, b, t in amostras])


def amostras_look(cena):
    """Sequência de (frame, look) com transições suaves, para animar tudo de uma vez."""
    fps = cena["fps"]
    blend = round(BLEND_S * fps)
    # look "alvo" em cada ponto de mudança
    mudancas = []  # (frame inicio, frames de transição, look)
    for s in cena["cenas"]:
        mudancas.append((s["inicio"], blend, {**PADRAO, **LOOKS[s["id"]]}))
        for cid, seg, dur, alt in EVENTOS_CEU:
            if cid == s["id"]:
                mudancas.append((s["inicio"] + round(seg * fps), round(dur * fps), {**PADRAO, **LOOKS[s["id"]], **alt}))
    mudancas.sort(key=lambda m: m[0])
    amostras = [(0, mudancas[0][2], mudancas[0][2], 1.0)]
    atual = mudancas[0][2]
    for inicio, dur, alvo in mudancas[1:]:
        for k in range(0, dur + 1, 3):
            t = util.ease_in_out_sine(min(1.0, k / dur))
            amostras.append((inicio + k, atual, alvo, t))
        amostras.append((inicio + dur, atual, alvo, 1.0))
        atual = alvo
    return amostras


def valor(look_a, look_b, t, chave):
    return look_a[chave] + (look_b[chave] - look_a[chave]) * t


def construir(ctx):
    cena = ctx.cena
    criar_controlo()
    nomes = []
    for l in list(LOOKS.values()) + [e[3] for e in EVENTOS_CEU]:
        if l.get("ceu") and l["ceu"] not in nomes:
            nomes.append(l["ceu"])
    w = criar_mundo(nomes)

    amostras = amostras_look(cena)
    frames = [a[0] for a in amostras]
    nt = w.node_tree
    for nome in nomes:
        pesos = [(1 - t) * (a["ceu"] == nome) + t * (b["ceu"] == nome) for _, a, b, t in amostras]
        util.animar(w.node_tree, f'nodes["peso:{nome}"].outputs[0].default_value', frames, pesos)
    util.animar(nt, 'nodes["fundo"].inputs[1].default_value', frames, [valor(a, b, t, "forca") for _, a, b, t in amostras])
    sc = bpy.context.scene
    util.animar(sc, "view_settings.exposure", frames, [valor(a, b, t, "expo") for _, a, b, t in amostras])
    ctl = bpy.data.node_groups["Controlo"]
    for g in ["noite", "neve", "outono", "queda_neve", "folhas"]:
        util.animar(ctl, f'nodes["{g}"].outputs[0].default_value', frames, [valor(a, b, t, g) for _, a, b, t in amostras])
    # A obra do lugar 6 brilha na inauguração.
    i0, i1 = cena["eventos"]["inauguracao"]
    util.animar(ctl, 'nodes["brilho_obra"].outputs[0].default_value', [0, i0, i1], [0, 0, 1], interp="BEZIER")
    neblina(amostras, nomes)
    ctx.amostras_look = amostras
