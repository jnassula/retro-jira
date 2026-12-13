# Andares: um por entrega do Jira. Cada lugar tem a sua arquitetura; cada andar cai do céu no frame
# calculado em src/data.ts e assenta no seu lote. A cobertura de cada prédio sobe com o último andar.
# (Os andares do lugar 6 de antes da obra caem em cascata quando a laje assenta: ver src/blender/cidade.ts.)

import math
import random

import bpy
from mathutils import Vector

from . import util
from .util import XZ, Construtor

LAJE = 0.042  # faixa da laje entre andares
LAJE_SAI = 0.012

# Arquitetura por lugar. A cor do grupo de cada lugar entra nos painéis (`painel`: a cor; `painel_escuro`: a cor
# escurecida) ou como um leve tom na parede (`tinta`).
ESTILOS = {
    "lugar1": dict(tipo="janelas", parede=("red_brick", 0.9), janelas=3, caixilho=(0.92, 0.92, 0.9), vidro=(0.05, 0.06, 0.07)),
    "lugar2": dict(tipo="vidro", parede=None, vidro=(0.05, 0.08, 0.12), caixilho=(0.62, 0.64, 0.68), painel_escuro=True),
    "lugar3": dict(tipo="janelas", parede=("rectangular_facade_tiles", 0.7), janelas=3, caixilho=(0.3, 0.32, 0.34), vidro=(0.05, 0.07, 0.08), tinta=True),
    "lugar4": dict(tipo="faixa", parede=("precast_concrete_wall", 1.3), caixilho=(0.25, 0.27, 0.3), vidro=(0.04, 0.06, 0.08)),
    "lugar5": dict(tipo="varandas", parede=("white_plaster_02", 1.0), janelas=2, caixilho=(0.95, 0.95, 0.93), vidro=(0.05, 0.06, 0.07), tinta=True),
    "lugar6": dict(tipo="vidro", parede=None, vidro=(0.05, 0.08, 0.09), caixilho=(0.88, 0.9, 0.9), painel=True, brilho=True),
}


# ---------- Materiais ----------


def material_vidro(nome, cor, brilho=False):
    """Vidro de fachada com película refletora: reflete o céu e a cidade. De dia, algumas janelas têm
    estores (mais claros e baços); à noite, parte das janelas acende-se.
    Quando o andar assenta, as janelas brilham por um instante (propriedade "flash" do objeto).
    Com `brilho`, acendem-se quase todas na inauguração (valor global "brilho_obra")."""
    m = bpy.data.materials.get(nome)
    if m:
        return m
    m = util.material(nome, (*cor, 1), rug=0.03, metal=0.0)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    # vidro com película: dieléctrico escuro (vê-se o interior) com ~17% de reflexo de frente
    b.inputs["IOR"].default_value = 2.4
    nos = util.Nos(nt)
    ctl = util.controlo_no(nos)
    jan = nos.no("ShaderNodeAttribute", attribute_type="GEOMETRY", attribute_name="jan")
    oi = nos.no("ShaderNodeObjectInfo")
    flash = nos.no("ShaderNodeAttribute", attribute_type="OBJECT", attribute_name="flash")
    sorte = nos.math("FRACT", nos.math("ADD", nos.math("MULTIPLY", jan.outputs["Fac"], 7.31), nos.math("MULTIPLY", oi.outputs["Random"], 13.7)))
    # interior escuro com o tom do bairro; estores claros e baços em ~16% das janelas
    interior = nos.mix("RGBA", 0.6, (*cor, 1), (0.02, 0.025, 0.03, 1))
    estore = nos.math("GREATER_THAN", sorte, 0.84)
    nos.liga(nos.mix("RGBA", estore, interior, (0.7, 0.66, 0.58, 1)), b.inputs["Base Color"])
    nos.liga(nos.mix("FLOAT", estore, 0.03, 0.5), b.inputs["Roughness"])
    # à noite acende-se pouco mais de um terço das janelas, cada uma com a sua intensidade
    s2 = nos.math("FRACT", nos.math("MULTIPLY", sorte, 5.7))
    intensidade = nos.math("MULTIPLY_ADD", s2, 0.8, 0.2)
    luz, limiar = ctl.outputs["noite"], 0.36
    if brilho:
        luz = nos.math("MAXIMUM", luz, nos.math("MULTIPLY", ctl.outputs["brilho_obra"], 0.9))
        limiar = nos.math("MULTIPLY_ADD", ctl.outputs["brilho_obra"], 0.4, 0.36)
    noite = nos.math("MULTIPLY", nos.math("LESS_THAN", sorte, limiar), nos.math("MULTIPLY", luz, intensidade))
    forca = nos.math("ADD", nos.math("MULTIPLY", noite, 1.3), nos.math("MULTIPLY", flash.outputs["Fac"], 9.0))
    # quase todas quentes; um escritório ou outro com luz fria
    s3 = nos.math("FRACT", nos.math("MULTIPLY", sorte, 3.3))
    quente = nos.mix("RGBA", s3, (1.0, 0.46, 0.16, 1), (1.0, 0.66, 0.34, 1))
    tom = nos.mix("RGBA", nos.math("GREATER_THAN", s3, 0.82), quente, (0.78, 0.86, 1.0, 1))
    nos.liga(tom, b.inputs["Emission Color"])
    nos.liga(forca, b.inputs["Emission Strength"])
    return m


def materiais_estilo(bid, e, cor):
    """`cor`: a cor do grupo do lugar (hex)."""
    tinta = util.hex_rgb(cor) if e.get("tinta") else None
    if e["parede"]:
        tex, escala = e["parede"]
        parede = util.material_pbr(f"parede_{bid}", tex, escala=escala, tinta=tinta, tinta_forca=0.18 if tinta else 0)
    else:
        painel = util.hex_rgb(cor)
        if e.get("painel_escuro"):
            painel = (*util.misturar(painel[:3], (0.02, 0.02, 0.03), 0.82), 1)
        parede = util.material(f"painel_{bid}", painel, rug=0.35, metal=0.6)
    return [
        parede,
        material_vidro(f"vidro_{bid}", e["vidro"], brilho=e.get("brilho", False)),
        util.material(f"caixilho_{bid}", (*e["caixilho"], 1), rug=0.35, metal=0.7),
        util.material("laje", (0.6, 0.59, 0.56, 1), rug=0.85),
        util.material_pbr("cobertura", "tarred_gravel", escala=0.8, neve=True),
        util.material("guarda", (0.6, 0.75, 0.8, 1), rug=0.05, alpha=0.35),
    ]


# ---------- Geometria de um andar ----------


def faces_do_andar(L):
    """Para cada fachada: centro, normal para fora e eixo horizontal (u)."""
    out = []
    for n in (Vector((0, -1, 0)), Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((-1, 0, 0))):
        t = Vector((-n.y, n.x, 0))
        out.append((n * (L / 2), n, t))
    return out


def modulo(bid, e, cor, L, H, rng):
    c = Construtor()
    up = Vector((0, 0, 1))
    # laje (faixa de betão por baixo, ligeiramente saliente)
    c.caixa((0, 0, LAJE / 2), (L + 2 * LAJE_SAI, L + 2 * LAJE_SAI, LAJE), 3)
    # cobertura (só se vê no último andar)
    c.quad([(-L / 2, -L / 2, H), (L / 2, -L / 2, H), (L / 2, L / 2, H), (-L / 2, L / 2, H)], 4, normal=(0, 0, 1))

    for fi, (centro, n, t) in enumerate(faces_do_andar(L)):
        off = fi * L

        def P(u, v, d=0.0):
            return centro + t * (u - L / 2) + up * v - n * d

        def parede(u0, u1, v0, v1):
            c.quad([P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)], 0, uvs=[(off + u0, v0), (off + u1, v0), (off + u1, v1), (off + u0, v1)], normal=n)

        def abertura(u0, u1, v0, v1, d, vidro=True, montante=True):
            # recesso (4 faces viradas para dentro da abertura) e vidro ao fundo
            c.quad([P(u0, v0), P(u0, v0, d), P(u0, v1, d), P(u0, v1)], 0, normal=t)
            c.quad([P(u1, v0), P(u1, v1), P(u1, v1, d), P(u1, v0, d)], 0, normal=-t)
            c.quad([P(u0, v0), P(u1, v0), P(u1, v0, d), P(u0, v0, d)], 3, normal=up)
            c.quad([P(u0, v1), P(u0, v1, d), P(u1, v1, d), P(u1, v1)], 0, normal=-up)
            if vidro:
                c.quad([P(u0, v0, d), P(u1, v0, d), P(u1, v1, d), P(u0, v1, d)], 1, jan=rng.random(), normal=n)
            if montante:
                um = (u0 + u1) / 2
                m0 = P(um, (v0 + v1) / 2, d - 0.006)
                caixa_orientada(c, m0, t, n, (0.012, 0.012, v1 - v0), 2)

        tipo = e["tipo"]
        if tipo == "vidro":
            esp = 0.06  # painel opaco por cima da laje
            parede_v1 = LAJE + esp
            parede(0, L, LAJE, parede_v1)
            # pano de vidro, recuado, em 4 módulos com montantes salientes
            nseg = 4
            for k in range(nseg):
                u0, u1 = k * L / nseg, (k + 1) * L / nseg
                c.quad([P(u0, parede_v1, 0.006), P(u1, parede_v1, 0.006), P(u1, H, 0.006), P(u0, H, 0.006)], 1, jan=rng.random(), normal=n)
            for k in range(nseg + 1):
                u = k * L / nseg
                caixa_orientada(c, P(u, (LAJE + H) / 2, -0.004), t, n, (0.02, 0.02, H - LAJE), 2)
            # topo do painel (pequena face horizontal entre o painel e o vidro recuado)
            c.quad([P(0, parede_v1), P(0, parede_v1, 0.006), P(L, parede_v1, 0.006), P(L, parede_v1)], 0, normal=up)
        elif tipo == "faixa":
            v0, v1 = LAJE + 0.1, H - 0.055
            u0, u1 = 0.05, L - 0.05
            parede(0, L, LAJE, v0)
            parede(0, L, v1, H)
            parede(0, u0, v0, v1)
            parede(u1, L, v0, v1)
            abertura(u0, u1, v0, v1, 0.03, montante=False)
            for k in range(1, 4):
                caixa_orientada(c, P(u0 + k * (u1 - u0) / 4, (v0 + v1) / 2, 0.024), t, n, (0.012, 0.012, v1 - v0), 2)
        else:
            nj = e["janelas"]
            if tipo == "varandas":
                ww, wh, v0 = 0.26, 0.27, LAJE + 0.035
            else:
                ww, wh, v0 = 0.2, 0.2, LAJE + 0.09
            v1 = v0 + wh
            us = [0.0]
            for k in range(nj):
                uc = L * (k + 0.5) / nj
                us += [uc - ww / 2, uc + ww / 2]
            us.append(L)
            for i in range(len(us) - 1):
                a, b = us[i], us[i + 1]
                if i % 2 == 1:  # janela
                    parede(a, b, LAJE, v0)
                    parede(a, b, v1, H)
                    abertura(a, b, v0, v1, 0.035, montante=tipo != "varandas")
                    if tipo == "varandas":
                        # varanda: laje saliente e guarda de vidro
                        caixa_orientada(c, P((a + b) / 2, v0 - 0.006, -0.05), t, n, (ww + 0.08, 0.1, 0.014), 3)
                        caixa_orientada(c, P((a + b) / 2, v0 + 0.045, -0.098), t, n, (ww + 0.08, 0.004, 0.08), 5)
                    else:
                        # peitoril
                        caixa_orientada(c, P((a + b) / 2, v0 - 0.006, -0.012), t, n, (ww + 0.035, 0.03, 0.012), 3)
                else:
                    parede(a, b, LAJE, H)
    return c.malha(f"andar_{bid}", materiais_estilo(bid, e, cor))


def caixa_orientada(c, centro, t, n, s, mat):
    """Caixa alinhada com uma fachada: s = (largura ao longo de t, profundidade ao longo de n, altura)."""
    up = Vector((0, 0, 1))
    hx, hy, hz = s[0] / 2, s[1] / 2, s[2] / 2
    P = lambda a, b, cc: centro + t * (a * hx) + n * (b * hy) + up * (cc * hz)
    for nn, pts in (
        (n, [P(-1, 1, -1), P(1, 1, -1), P(1, 1, 1), P(-1, 1, 1)]),
        (-n, [P(1, -1, -1), P(-1, -1, -1), P(-1, -1, 1), P(1, -1, 1)]),
        (t, [P(1, 1, -1), P(1, -1, -1), P(1, -1, 1), P(1, 1, 1)]),
        (-t, [P(-1, -1, -1), P(-1, 1, -1), P(-1, 1, 1), P(-1, -1, 1)]),
        (up, [P(-1, -1, 1), P(-1, 1, 1), P(1, 1, 1), P(1, -1, 1)]),
        (-up, [P(-1, 1, -1), P(-1, -1, -1), P(1, -1, -1), P(1, 1, -1)]),
    ):
        c.quad(pts, mat, normal=nn)


# ---------- Coberturas ----------


def coberturas(L, rng):
    """Três variantes: platibanda com máquinas de ar condicionado, depósito de água ou claraboia."""
    mats = [util.material("laje", (0.6, 0.59, 0.56, 1), rug=0.85), util.material("maquinas", (0.7, 0.72, 0.74, 1), rug=0.4, metal=0.6), util.material("deposito", (0.35, 0.37, 0.4, 1), rug=0.5, metal=0.3)]
    out = []
    for v in range(3):
        c = Construtor()
        e, h = 0.025, 0.045
        for (cx, cy, sx, sy) in ((0, -L / 2 + e / 2, L, e), (0, L / 2 - e / 2, L, e), (-L / 2 + e / 2, 0, e, L - 2 * e), (L / 2 - e / 2, 0, e, L - 2 * e)):
            c.caixa((cx, cy, h / 2), (sx, sy, h), 0, sem=("-z",))
        if v == 0:
            c.caixa((0.18, 0.12, 0.05), (0.22, 0.16, 0.1), 1, sem=("-z",))
            c.caixa((-0.2, -0.15, 0.04), (0.16, 0.16, 0.08), 1, sem=("-z",))
        elif v == 1:
            # depósito (prisma de 8 lados) sobre pernas
            import math as _m

            r, z0, z1 = 0.13, 0.06, 0.2
            for k in range(8):
                a0, a1 = k * _m.pi / 4, (k + 1) * _m.pi / 4
                p0 = (r * _m.cos(a0) - 0.15, r * _m.sin(a0) + 0.1)
                p1 = (r * _m.cos(a1) - 0.15, r * _m.sin(a1) + 0.1)
                c.quad([(p0[0], p0[1], z0), (p1[0], p1[1], z0), (p1[0], p1[1], z1), (p0[0], p0[1], z1)], 2, normal=(_m.cos((a0 + a1) / 2), _m.sin((a0 + a1) / 2), 0))
            pts = [(r * _m.cos(k * _m.pi / 4) - 0.15, r * _m.sin(k * _m.pi / 4) + 0.1, z1) for k in range(8)]
            vs = [c.bm.verts.new(p) for p in pts]
            f = c.bm.faces.new(vs)
            f.material_index = 2
            for dx, dy in ((-0.08, -0.08), (0.08, -0.08), (0.08, 0.08), (-0.08, 0.08)):
                c.caixa((dx - 0.15, dy + 0.1, z0 / 2), (0.02, 0.02, z0), 1, sem=("-z", "+z"))
            c.caixa((0.25, -0.2, 0.035), (0.14, 0.12, 0.07), 1, sem=("-z",))
        else:
            c.caixa((0, 0, 0.03), (0.4, 0.3, 0.06), 1, sem=("-z",))
            c.caixa((-0.3, 0.3, 0.06), (0.1, 0.1, 0.12), 1, sem=("-z",))
        out.append(c.malha(f"cobertura_{v}", mats))
    return out


# ---------- Animação ----------


def ease_in_quad(t):
    return t * t


def construir(ctx):
    cena = ctx.cena
    p = cena["planta"]
    L, H, Q = p["lote"], p["andar"], p["quedaAltura"]
    rng = random.Random(11)
    cores = {b["id"]: b["cor"] for b in cena["bairros"]}
    modulos = {bid: modulo(bid, e, cores[bid], L, H, rng) for bid, e in ESTILOS.items()}
    tops = coberturas(L, rng)
    col = ctx.col("andares")
    col_top = ctx.col("coberturas")
    SQUASH = 8
    AMPL = 0.08

    def squash(f, assenta):
        sq = util.progresso(f, assenta, assenta + SQUASH)
        return 1 - AMPL * math.sin(sq * math.pi) * (1 - sq)

    def z_andar(a, f):
        if f < a["assenta"]:
            fall = util.progresso(f, a["cai"], a["assenta"])
            return a["y"] + (1 - ease_in_quad(fall)) * Q
        return a["y"]

    lotes = {}
    for a in cena["andares"]:
        me = modulos[a["bairro"]]
        o = bpy.data.objects.new(f"andar_{a['chave']}", me)
        col.objects.link(o)
        o.location = XZ(a["x"], a["z"], a["y"] + Q)
        k = 0.92 + a["tom"] * 0.16
        o.color = (k, k, k * (0.98 + a["tom"] * 0.04), 1)
        o.rotation_euler[2] = (int(a["tom"] * 4) % 4) * math.pi / 2
        o["flash"] = 0.0
        # escondido até cair
        util.animar(o, "hide_render", [0, a["cai"]], [1, 0], interp="CONSTANT")
        util.animar(o, "hide_viewport", [0, a["cai"]], [1, 0], interp="CONSTANT")
        fs = list(range(a["cai"], a["assenta"] + 1))
        util.animar(o, "location", fs, [z_andar(a, f) for f in fs], index=2)
        fs = list(range(a["assenta"], a["assenta"] + SQUASH + 1))
        sq = [squash(f, a["assenta"]) for f in fs]
        util.animar(o, "scale", fs, [1 + (1 - s) * 0.5 for s in sq], index=0)
        util.animar(o, "scale", fs, [1 + (1 - s) * 0.5 for s in sq], index=1)
        util.animar(o, "scale", fs, sq, index=2)
        util.animar(o, '["flash"]', [a["assenta"] - 1, a["assenta"], a["assenta"] + 14], [0, 1, 0])
        lotes.setdefault((a["bairro"], a["x"], a["z"]), []).append(a)

    # Cobertura de cada prédio: acompanha o andar de cima (cai com ele e assenta com ele).
    for (bid, x, z), andares in lotes.items():
        andares.sort(key=lambda a: a["nivel"])
        v = int(abs(hash((round(x, 2), round(z, 2)))) % 3)
        o = bpy.data.objects.new(f"cobertura_{bid}_{x:.1f}_{z:.1f}", tops[v])
        col_top.objects.link(o)
        o.location = XZ(x, z, andares[0]["y"] + Q + H)
        o.rotation_euler[2] = rng.choice([0, 1, 2, 3]) * math.pi / 2
        util.animar(o, "hide_render", [0, andares[0]["cai"]], [1, 0], interp="CONSTANT")
        util.animar(o, "hide_viewport", [0, andares[0]["cai"]], [1, 0], interp="CONSTANT")
        # Em cada frame, a cobertura está em cima do andar mais alto que já começou a cair.
        fs = set()
        for a in andares:
            fs.add(a["cai"] - 1)
            fs.update(range(a["cai"], a["assenta"] + SQUASH + 1))

        def z_topo(f):
            caidos = [a for a in andares if a["cai"] <= f]
            if not caidos:
                return andares[0]["y"] + Q + H
            a = caidos[-1]
            return z_andar(a, f) + H * (squash(f, a["assenta"]) if f >= a["assenta"] else 1)

        fs = sorted(fs)
        util.animar(o, "location", fs, [z_topo(f) for f in fs], index=2)
    ctx.lotes = lotes
