# Câmara: planos por cena, com a posição e o alvo no referencial da nave (x direita, y frente, z cima),
# do anel do portal, da nave congelada num instante (`fixo:<cena>:<s>`) ou do mundo.
# Entre chaves a câmara desliza suavemente; uma chave com corte=True muda de plano de uma vez.
# Uma oscilação muito leve dá a sensação de câmara à mão, sem tremer.

import math

import bpy
from mathutils import Vector

from rc import util

# Planos de cada cena. `t` são segundos da coreografia (DESENHO, em construir.py): na cena real esticam na
# proporção da duração do roteiro. O painel de destaques cobre o terço direito do ecrã até ~58% da altura e a
# legenda fica em baixo, ao centro: a ação fica à esquerda ou em baixo.
PLANOS = {
    "abertura": [
        dict(t=0.0, cam=(-62, -118, 44), alvo=(0, 2, -2), lente=30),
        dict(t=8.3, cam=(-48, -90, 32), alvo=(0, 4, -1), lente=30),
        dict(t=8.4, corte=True, cam=(-12, -60, 11), alvo=(0, 6, 1.5), lente=35),
        dict(t=18.0, cam=(-8, -50, 8.5), alvo=(0, 10, 1), lente=35),
    ],
    "m01": [
        dict(t=0.0, cam=(24, -46, 11), alvo=(-8, 20, -2), lente=30),
        dict(t=8.4, cam=(20, -42, 8), alvo=(-10, 28, -3), lente=30),
        # o planeta-armazém, com os cargueiros em órbita (referencial da nave aos 8 s, fixo no espaço)
        dict(t=8.5, corte=True, ref="fixo:m01:8.0", cam=(-200, 180, 60), alvo=(-700, 440, -120), lente=30),
        dict(t=15.5, ref="fixo:m01:8.0", cam=(-215, 250, 50), alvo=(-700, 440, -120), lente=30),
    ],
    "m02": [
        # atrás e por cima: a luz, à frente e à esquerda, divide-se em naves pequenas; a nave fica em baixo,
        # à direita, por baixo do painel
        dict(t=0.0, cam=(-10, -55, 30), alvo=(-18, 30, 4), lente=30),
        dict(t=15.5, cam=(-18, -50, 26), alvo=(-22, 30, 4), lente=30),
    ],
    "m03": [
        # a estação-observatório à frente; a cúpula abre-se (2,5–4,5 s)
        dict(t=0.0, cam=(25, -50, 12), ref_alvo="fixo:m03:7.0", alvo=(-60, 210, 30), lente=45),
        dict(t=8.8, cam=(22, -56, 10), ref_alvo="fixo:m03:7.0", alvo=(-60, 210, 30), lente=45),
        # atrás e à direita da rota: a estação fica à esquerda e a nave passa por ela e segue em frente
        dict(t=8.9, corte=True, ref="fixo:m03:7.0", cam=(60, 20, 30), alvo=(-40, 260, 20), lente=35),
        dict(t=15.0, ref="fixo:m03:7.0", cam=(56, 30, 28), alvo=(-40, 260, 20), lente=35),
    ],
    "m04": [
        # a nebulosa brilha: plano largo do lado esquerdo, com a nebulosa por trás da nave
        dict(t=0.0, cam=(-40, 34, 9), alvo=(0, -2, 0), lente=32),
        dict(t=9.5, cam=(-44, 12, 7), alvo=(0, -4, 0), lente=32),
        # as balizas acendem-se à frente, à esquerda, uma a uma, ligadas por raios
        dict(t=9.6, corte=True, cam=(6, -86, 26), alvo=(-10, 200, -4), lente=28),
        dict(t=18.0, cam=(8, -78, 23), alvo=(-12, 200, -5), lente=28),
    ],
    "m05": [
        dict(t=0.0, cam=(-34, -28, 10), alvo=(0, 0, 0), lente=32),
        dict(t=8.9, cam=(-30, -48, 8), alvo=(0, 2, 0), lente=32),
        # à frente e por baixo da nave, a olhar para trás: o rasto de estrelas acesas que fica pelo caminho
        # (a rota curva para a esquerda, por isso o rasto aparece em baixo, à direita, por baixo do painel)
        dict(t=9.0, corte=True, cam=(14, 62, -20), alvo=(-24, -40, 16), lente=26),
        dict(t=18.0, cam=(12, 54, -17), alvo=(-24, -40, 16), lente=26),
    ],
    "m06": [
        # o andaime do anel, à frente e à esquerda da nave
        dict(t=0.0, cam=(40, -90, 22), alvo=(-12, 205, 25), lente=28),
        dict(t=8.5, cam=(36, -100, 18), alvo=(-12, 205, 25), lente=28),
        # o primeiro segmento chega a voar (10,4 s)
        dict(t=8.6, corte=True, ref="anel", cam=(26, -48, -68), alvo=(-2, 0, -88), lente=32),
        dict(t=14.9, ref="anel", cam=(20, -44, -72), alvo=(-2, 0, -88), lente=32),
        # de cima e de trás: a nave em baixo e o anel em construção à frente, à esquerda
        dict(t=15.0, corte=True, cam=(-10, -150, 90), alvo=(-70, 170, 0), lente=22),
        dict(t=21.0, cam=(-16, -138, 82), alvo=(-72, 170, 2), lente=22),
    ],
    "m07": [
        # o anel a crescer, ao lado da nave
        dict(t=0.0, cam=(40, -90, 22), alvo=(-12, 205, 25), lente=28),
        dict(t=5.9, cam=(36, -96, 20), alvo=(-12, 205, 25), lente=28),
        # o segmento de baixo: o letreiro aparece e acende-se (7,5 s)
        dict(t=6.0, corte=True, ref="anel", cam=(-4, -44, -83), alvo=(7, 0, -90.5), lente=34),
        dict(t=11.9, ref="anel", cam=(-2, -40, -84), alvo=(7, 0, -90.5), lente=34),
        # e a nave volta a acelerar
        dict(t=12.0, corte=True, cam=(36, -80, 18), alvo=(-14, 210, 22), lente=26),
        dict(t=18.0, cam=(30, -100, 14), alvo=(-14, 210, 22), lente=26),
    ],
    "m08": [
        # o anel de frente: os segmentos chegam a voar e encaixam
        dict(t=0.0, ref="anel", cam=(-70, -420, 20), alvo=(60, 0, -25), lente=30),
        dict(t=8.7, ref="anel", cam=(-85, -400, 28), alvo=(60, 0, -25), lente=30),
        dict(t=8.8, corte=True, cam=(40, -90, 22), alvo=(-12, 205, 25), lente=28),
        dict(t=15.0, cam=(34, -104, 18), alvo=(-12, 205, 25), lente=28),
    ],
    "m09": [
        # as luzes do anel acendem-se pela primeira vez, numa onda a partir de baixo (3 s)
        # de frente e de cima, a olhar para o arco de baixo: vê-se a face de dentro, que é a que acende
        dict(t=0.0, ref="anel", cam=(-80, -160, 60), alvo=(25, 0, -70), lente=30),
        dict(t=7.4, ref="anel", cam=(-90, -150, 52), alvo=(25, 0, -70), lente=30),
        dict(t=7.5, corte=True, cam=(44, -84, 26), alvo=(-10, 205, 25), lente=28),
        dict(t=16.0, cam=(38, -98, 20), alvo=(-10, 205, 25), lente=28),
    ],
    "m10": [
        # troca do motor do centro (2,6–5,8 s), com o planeta dos anéis ao fundo
        dict(t=0.0, cam=(16, -50, 8), alvo=(-2, -20, 0), lente=34),
        dict(t=8.3, cam=(19, -46, 6), alvo=(-2, -20, 0), lente=34),
        # os módulos arrumam-se numa grelha
        dict(t=8.4, corte=True, cam=(-18, 30, 16), alvo=(-45, 100, 14), lente=32),
        dict(t=16.0, cam=(-14, 22, 14), alvo=(-45, 100, 14), lente=32),
    ],
    "m11": [
        # plano baixo e largo, a olhar em frente (no mês recorde a poeira vira riscas)
        dict(t=0.0, cam=(12, -46, 6), alvo=(-24, 60, 4), lente=24),
        dict(t=9.3, cam=(10, -40, 4), alvo=(-24, 60, 4), lente=24),
        dict(t=9.4, corte=True, ref="anel", cam=(-30, -250, 40), alvo=(45, 0, 0), lente=32),
        dict(t=15.9, ref="anel", cam=(-45, -238, 48), alvo=(45, 0, 0), lente=32),
        dict(t=16.0, corte=True, cam=(-13, 48, -5), alvo=(0, 0, 0), lente=24),
        dict(t=21.0, cam=(-11, 40, -3), alvo=(0, 0, 0), lente=24),
    ],
    "m12": [
        # o anel parado à frente, a abrir-se
        dict(t=0.0, cam=(8, -42, 10), alvo=(40, 220, 10), lente=26),
        dict(t=13.0, cam=(6, -36, 8), alvo=(30, 220, 6), lente=26),
    ],
}

# Fecho: atravessa o anel (2 s), abranda; depois a câmara recua até se ver a galáxia (planos em construir)
FECHO_INICIO = [
    dict(t=0.0, cam=(0, -40, 9), alvo=(0, 60, 2), lente=26),
    dict(t=4.8, cam=(4, -34, 10), alvo=(0, 20, 0), lente=28),
]


def padrao(i):
    """Plano lateral simples, alternando o lado, para as cenas ainda sem planos próprios."""
    lado = 1 if i % 2 else -1
    return [
        dict(t=0.0, cam=(lado * 38, 22, 9), alvo=(0, 0, 0), lente=32),
        dict(t=60.0, cam=(lado * 34, -30, 7), alvo=(0, 0, 0), lente=32),
    ]


def suave(u):
    u = min(1.0, max(0.0, u))
    return u * u * u * (u * (u * 6 - 15) + 10)


def plano_id(planos, t):
    """Quantos cortes já passaram até t: muda de valor em cada corte."""
    return sum(1 for p in planos if p.get("corte") and p["t"] <= t)


def plano_em(planos, t, mundo):
    """Posição da câmara e do alvo (mundo) e lente em t. `mundo(ref, ponto)` converte do referencial da chave.
    Entre duas chaves a câmara desliza; se a segunda tiver zoom=True, a distância ao alvo cresce em escala
    logarítmica (para recuar de dezenas de metros até milhares sem a nave fugir de repente)."""
    i = max(k for k, p in enumerate(planos) if p["t"] <= t) if t >= planos[0]["t"] else 0
    a = planos[i]

    def resolve(p):
        cam = mundo(p.get("ref", "nave"), p["cam"])
        alvo = mundo(p.get("ref_alvo", p.get("ref", "nave")), p["alvo"])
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
            w = (dist - da.length) / (db.length - da.length)
            alvo = aa.lerp(ab, w)
            direcao = da.normalized().slerp(db.normalized(), u)
            return alvo + direcao * dist, alvo, lente
        return ca.lerp(cb, u), aa.lerp(ab, u), lente
    return ca, aa, a["lente"]


def no_mundo(ctx, f, ref, v):
    """Converte um ponto de um referencial em coordenadas do mundo, no frame f."""
    if ref == "nave":
        return ctx.rota.mundo(f, v)
    if ref == "anel":
        return ctx.anel_mundo(f, v)
    if ref == "mundo":
        return Vector(v)
    if ref.startswith("fixo:"):
        # fixo no espaço: o referencial da nave congelado num instante (cena, segundos)
        _, cena, seg = ref.split(":")
        return ctx.rota.mundo(ctx.rota.frame(cena, float(seg)), v)
    raise ValueError(ref)


def planos_fecho(ctx):
    """O recuo final: de trás da nave até bem alto, por cima do centro da espiral, com a galáxia inteira."""
    from .rota import CENTRO

    centro = Vector(CENTRO)
    longe = dict(t=14.0, zoom=True, ref="mundo", cam=tuple(centro + Vector((600, -5000, 6600))), alvo=tuple(centro + Vector((0, -350, 0))), lente=30)
    fim = dict(t=22.0, ref="mundo", cam=tuple(centro + Vector((1200, -5200, 6900))), alvo=tuple(centro + Vector((0, -350, 0))), lente=30)
    return FECHO_INICIO + [longe, fim]


def construir(ctx):
    col = ctx.col("camara")
    dados = bpy.data.cameras.new("camara")
    dados.sensor_fit = "HORIZONTAL"
    dados.sensor_width = 36
    dados.clip_start = 0.1
    dados.clip_end = 30000
    cam = util.objeto("camara", dados, col)
    alvo = util.objeto("alvo", None, col)
    con = cam.constraints.new("TRACK_TO")
    con.target = alvo
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    bpy.context.scene.camera = cam

    rota = ctx.rota
    fps = ctx.cena["fps"]
    planos_todos = dict(PLANOS)
    planos_todos["fecho"] = planos_fecho(ctx)
    frames, pos, tgt, lentes, fstops = [], [], [], [], []
    cortes, anterior = [], None
    for i, c in enumerate(ctx.cena["cenas"]):
        planos = planos_todos.get(c["id"]) or padrao(i)
        for f in range(c["inicio"], c["fim"]):
            t = rota.segundos(c["id"], f)  # segundos da coreografia
            plano = (c["id"], plano_id(planos, t))
            if anterior is not None and plano != anterior:
                cortes.append(f)
            anterior = plano
            cl, al, lente = plano_em(planos, t, lambda ref, v: no_mundo(ctx, f, ref, v))
            # câmara à mão, muito leve
            tt = f / fps
            d = (cl - al).length
            cl = cl + Vector((math.sin(tt * 0.9) * 0.6, math.sin(tt * 0.7 + 1.3) * 0.4, math.sin(tt * 1.1 + 2.1) * 0.5)) * (0.004 * d)
            frames.append(f)
            pos.append(tuple(cl))
            tgt.append(tuple(al))
            lentes.append(lente)
            fstops.append(2.8 + (11 - 2.8) * util.clamp((d - 8) / 30))
    # num corte, a chave antes dele é constante: com o motion blur a começar no frame (render.motion_blur_position
    # = START), o frame do corte já não mistura a posição do plano anterior com a do novo
    assert frames[0] == 0 and frames == list(range(len(frames)))
    for obj, vals in ((cam, pos), (alvo, tgt)):
        for k in range(3):
            fc = util.animar(obj, "location", frames, [v[k] for v in vals], index=k)
            for f in cortes:
                fc.keyframe_points[f - 1].interpolation = "CONSTANT"
    util.animar(dados, "lens", frames, lentes)
    dados.dof.use_dof = True
    dados.dof.focus_object = alvo
    dados.dof.aperture_blades = 7
    util.animar(dados, "dof.aperture_fstop", frames[::2], fstops[::2])
    ctx.camara = cam
