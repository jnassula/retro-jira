# Câmara por planos: cada cena tem uma lista de chaves (t, cam, alvo, lente). Entre chaves a câmara desliza
# suavemente; uma chave com corte=True muda de plano de uma vez. Por omissão as coordenadas são do mundo;
# `ref` (e `ref_alvo`) nomeiam um referencial móvel registado em ctx.refs (um navio, um balão...).
# Os tempos `t` são de desenho: esticam com a cena (ver `escala` em comum/base.py).
# Uma oscilação muito leve dá a sensação de câmara à mão.

import math

import bpy
from mathutils import Vector

from rc import util


def suave(u):
    u = min(1.0, max(0.0, u))
    return u * u * u * (u * (u * 6 - 15) + 10)


def plano_id(planos, t):
    return sum(1 for p in planos if p.get("corte") and p["t"] <= t)


def no_mundo(ctx, f, ref, v):
    if ref in (None, "mundo"):
        return Vector(v)
    loc, m = ctx.refs[ref](f)
    return loc + m @ Vector(v)


def plano_em(ctx, planos, t, f):
    i = max(k for k, p in enumerate(planos) if p["t"] <= t) if t >= planos[0]["t"] else 0
    a = planos[i]

    def resolve(p):
        cam = no_mundo(ctx, f, p.get("ref"), p["cam"])
        alvo = no_mundo(ctx, f, p.get("ref_alvo", p.get("ref")), p["alvo"])
        return cam, alvo

    ca, aa = resolve(a)
    if i + 1 < len(planos) and not planos[i + 1].get("corte"):
        b = planos[i + 1]
        u = suave((t - a["t"]) / (b["t"] - a["t"]))
        cb, ab = resolve(b)
        lente = a["lente"] + (b["lente"] - a["lente"]) * u
        if b.get("zoom"):
            da, db = ca - aa, cb - ab
            dist = math.exp(math.log(da.length) + (math.log(db.length) - math.log(da.length)) * u)
            w = (dist - da.length) / (db.length - da.length) if abs(db.length - da.length) > 1e-6 else u
            alvo = aa.lerp(ab, w)
            direcao = da.normalized().slerp(db.normalized(), u)
            return alvo + direcao * dist, alvo, lente
        return ca.lerp(cb, u), aa.lerp(ab, u), lente
    return ca, aa, a["lente"]


def construir(ctx, planos_por_cena, mao=0.004, dof=True, clip=(0.1, 6000)):
    col = ctx.col("camara")
    dados = bpy.data.cameras.new("camara")
    dados.sensor_fit = "HORIZONTAL"
    dados.sensor_width = 36
    dados.clip_start, dados.clip_end = clip
    cam = util.objeto("camara", dados, col)
    alvo = util.objeto("alvo", None, col)
    con = cam.constraints.new("TRACK_TO")
    con.target = alvo
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    bpy.context.scene.camera = cam

    fps = ctx.fps
    frames, pos, tgt, lentes, fstops = [], [], [], [], []
    cortes, anterior = [], None
    for c in ctx.cena["cenas"]:
        planos = planos_por_cena[c["id"]]
        for f in range(c["inicio"], c["fim"]):
            t = (f - c["inicio"]) / fps / ctx.escala(c["id"])
            plano = (c["id"], plano_id(planos, t))
            if anterior is not None and plano != anterior:
                cortes.append(f)
            anterior = plano
            cl, al, lente = plano_em(ctx, planos, t, f)
            tt = f / fps
            d = (cl - al).length
            cl = cl + Vector((math.sin(tt * 0.9) * 0.6, math.sin(tt * 0.7 + 1.3) * 0.4, math.sin(tt * 1.1 + 2.1) * 0.5)) * (mao * d)
            frames.append(f)
            pos.append(tuple(cl))
            tgt.append(tuple(al))
            lentes.append(lente)
            fstops.append(4.0 + (16 - 4.0) * util.clamp((d - 10) / 60))
    assert frames[0] == 0 and frames == list(range(len(frames)))
    # num corte, a chave antes dele fica constante (motion blur a começar no frame: ver comum/base.py)
    for obj, vals in ((cam, pos), (alvo, tgt)):
        for k in range(3):
            fc = util.animar(obj, "location", frames, [v[k] for v in vals], index=k)
            for f in cortes:
                fc.keyframe_points[f - 1].interpolation = "CONSTANT"
    util.animar(dados, "lens", frames, lentes)
    if dof:
        dados.dof.use_dof = True
        dados.dof.focus_object = alvo
        dados.dof.aperture_blades = 7
        util.animar(dados, "dof.aperture_fstop", frames[::2], fstops[::2])
    ctx.camara = cam
    ctx.cortes = cortes
    return cam
