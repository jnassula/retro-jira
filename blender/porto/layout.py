# Planta do porto (metros; z para cima; o mar fica a sul, em y < 0; o cais está em z = Z0).
#
#   oeste ──────────────────────────────────────────────────────────────────────── este
#   farol e molhe · marina e tapete rolante · torre de controlo (lugar 4) · armazém e pátio (lugar 1)
#   · grua principal (lugar 3) · doca automática (lugar 2) · torre de rádio (lugar 5) · terminal novo (lugar 6) · pontão
#
# Cada lugar tem um pátio onde cada entrega é um contentor que uma grua pousa no frame em que o contador a conta.
# Os pátios são finitos (baias × filas × camadas): com muitas entregas o pátio ganha filas para trás até ao limite
# e sobe até `camadas_max`; se ainda assim não couberem, os contentores da camada de cima vão sendo despachados
# (encolhem e saem) para dar lugar aos novos. Nunca há dois contentores no mesmo sítio.

import math

from mathutils import Vector

Z0 = 2.0  # altura do cais acima da água

# Durações (s) para que a coreografia de cada cena foi desenhada (ver `escala` em comum/base.py):
# com outras durações no roteiro, os acontecimentos e a câmara esticam ou encolhem na proporção.
DESENHO = {
    "abertura": 18.0,
    "m01": 15.5,
    "m02": 15.5,
    "m03": 15.0,
    "m04": 19.0,
    "m05": 18.0,
    "m06": 21.0,
    "m07": 19.0,
    "m08": 15.0,
    "m09": 16.0,
    "m10": 16.0,
    "m11": 21.0,
    "m12": 13.0,
    "fecho": 22.0,
}

# contentor de 20 pés
CL, CW, CH = 6.06, 2.44, 2.59
PASSO_X, PASSO_Y = CL + 0.5, CW + 0.42

# Pátios: canto sudoeste (x0, y0), baias ao longo de x, filas ao longo de y (as do desenho e o máximo que cabe
# antes de chocar com a estrada ou um edifício), camadas até onde o pátio sobe antes de ganhar filas (alvo) e no
# máximo, número e tipo de gruas.
PATIOS = {
    "lugar4": dict(x0=-148.0, y0=54.0, baias=4, filas=3, filas_max=5, alvo=5, camadas_max=6, gruas=1, grua="rtg"),
    "lugar1": dict(x0=-101.0, y0=14.0, baias=6, filas=4, filas_max=5, alvo=5, camadas_max=6, gruas=2, grua="rtg"),
    "lugar3": dict(x0=-53.0, y0=11.0, baias=4, filas=3, filas_max=6, alvo=5, camadas_max=6, gruas=1, grua="sts"),
    "lugar2": dict(x0=-16.0, y0=17.0, baias=8, filas=4, filas_max=5, alvo=5, camadas_max=6, gruas=2, grua="asc"),
    "lugar5": dict(x0=30.0, y0=46.0, baias=4, filas=3, filas_max=6, alvo=5, camadas_max=6, gruas=1, grua="rtg"),
    "lugar6": dict(x0=82.0, y0=16.0, baias=5, filas=4, filas_max=6, alvo=6, camadas_max=7, gruas=3, grua="torre"),
}

# Marcos
FAROL = Vector((-188.0, -112.0, 0.0))
MOLHE = [(-158.0, 2.0), (-166.0, -40.0), (-178.0, -80.0), (-188.0, -108.0)]
TORRE = Vector((-122.0, 30.0, Z0))  # torre de controlo (lugar 4)
TORRE_ALT = 34.0
ARMAZEM = (-100.0, -62.0, 46.0, 76.0)  # x0, x1, y0, y1 (lugar 1)
RADIO = Vector((47.0, 78.0, Z0))  # torre de rádio (lugar 5)
OFICINA = (-16.0, 6.0, 52.0, 66.0)  # oficina dos robôs (lugar 2)
MARINA_X = -145.0  # pontão da marina (de y=0 a y=-36)
PONTAO_X = 138.0  # pontão junto ao terminal novo (de y=0 a y=-30)
TAPETE = (Vector((-151.0, 9.0, Z0)), Vector((-133.0, 9.0, Z0)))  # tapete rolante junto à marina (abril)
OBRA = (68.0, 132.0, 4.0, 48.0)  # vedação da obra do lugar 6
ENTRADA_OBRA = Vector((94.5, 12.0, Z0))  # entrada da obra (abertura na vedação), à frente do terminal
ESTRADA_Y = 39.0  # estrada interior, de oeste a este
FERROVIA_Y = 112.0  # linha do comboio (setembro e novembro)
CAIS_NAVIO = Vector((-20.0, -16.0, 0.0))  # navio porta-contentores atracado (centro)
STS_X = -40.0  # posição de trabalho da grua principal
STS_TRILHOS = (1.5, 31.5)  # y dos dois carris da grua principal (a grua anda de x = -112 a x = 52)
BARCACA_X = 52.0  # onde atraca a barcaça com a grua nova (outubro), a leste da doca automática
ESTRADA_X1 = 66.0  # a estrada interior acaba na vedação da obra


def lugar(p, baia, fila, camada):
    """Centro da base do contentor."""
    return Vector((p["x0"] + (baia + 0.5) * PASSO_X, p["y0"] + (fila + 0.5) * PASSO_Y, Z0 + camada * CH))


def dimensionar(p, n):
    """Pátio para n entregas: as filas crescem (até filas_max) se o pátio passasse das camadas alvo."""
    p = dict(p)
    p["filas"] = max(p["filas"], min(p["filas_max"], math.ceil(n / (p["baias"] * p["alvo"]))))
    p["camadas"] = max(1, min(p["camadas_max"], math.ceil(n / (p["baias"] * p["filas"]))))
    p["capacidade"] = p["baias"] * p["filas"] * p["camadas_max"]
    return p


def setores(p):
    """Baias de cada grua (gruas lado a lado ao longo de x)."""
    g, b = p["gruas"], p["baias"]
    if p["grua"] == "torre":
        return [[0, 1], [3, 4], [2]]
    cortes = [round(i * b / g) for i in range(g + 1)]
    return [list(range(cortes[i], cortes[i + 1])) for i in range(g)]


def ordem(p, n):
    """Sequência de (grua, baia, fila, camada) para n entregas: camada a camada (o pátio cresce por igual);
    dentro de cada camada as gruas alternam e cada uma anda em ziguezague pelo seu setor. Quando o pátio enche
    (camadas_max), as seguintes voltam a percorrer os lugares da camada de cima, pela mesma ordem."""
    sets = setores(p)
    out = []
    topo = []
    camada = 0
    while len(out) < n:
        if camada >= p["camadas_max"]:
            out.append(topo[(len(out) - p["capacidade"]) % len(topo)])
            continue
        listas = []
        for g, baias in enumerate(sets):
            l = []
            for i, b in enumerate(baias):
                filas = range(p["filas"]) if i % 2 == 0 else reversed(range(p["filas"]))
                l += [(g, b, f, camada) for f in filas]
            if camada % 2 == 1:
                l.reverse()
            listas.append(l)
        da_camada = []
        while any(listas):
            for l in listas:
                if l:
                    da_camada.append(l.pop(0))
        out += da_camada[: n - len(out)]
        topo = da_camada
        camada += 1
    return out


def abre_obra(ctx):
    """Frame em que a obra do lugar 6 abre (vedação, bate-estacas; as gruas-torre sobem logo a seguir)."""
    return ctx.F("m06", 0.3)


def gruas_obra(ctx, i):
    """Frames em que a grua-torre i da obra começa a subir e fica pronta."""
    f0 = abre_obra(ctx) + 10 + i * 18
    return f0, f0 + round(3.5 * ctx.fps)


def entregas_por_patio(ctx):
    """{bairro: [dict(chave, frame, grua, pos, camada, baia, fila, grua_pousa, sai?)]} com o lugar de cada
    contentor. Também deixa em ctx.patios as dimensões finais de cada pátio.

    O lugar 6 só existe a partir de junho: as entregas dele que o contador conta antes de as gruas-torre estarem
    prontas aparecem já pousadas no chão da obra, umas a seguir às outras, logo que ela abre (grua_pousa=False)."""
    from . import contentores as C

    ctx.patios = {}
    res = {}
    for b, p0 in PATIOS.items():
        es = ctx.entregas(b)
        if b == "lugar6" and es:
            abre = abre_obra(ctx)
            prontas = gruas_obra(ctx, len(setores(p0)) - 1)[1] + C.QUEDA + 4
            cedo = [e for e in es if e["frame"] < prontas]
            esp = min(4.0, 100.0 / max(1, len(cedo)))
            for i, e in enumerate(cedo):
                e["frame"] = abre + 45 + round(i * esp)
                e["grua_pousa"] = False
            es.sort(key=lambda e: e["frame"])
        p = dimensionar(p0, len(es))
        ctx.patios[b] = p
        seq = ordem(p, len(es))
        lista = []
        ocupado = {}
        for e, (g, ba, fi, ca) in zip(es, seq):
            d = dict(e, grua=g, pos=lugar(p, ba, fi, ca), camada=ca, baia=ba, fila=fi)
            d.setdefault("grua_pousa", True)
            anterior = ocupado.get((ba, fi, ca))
            if anterior is not None:
                # pátio cheio: o contentor que estava aqui sai quando a grua traz o novo
                anterior["sai"] = d["frame"] - C.QUEDA
            ocupado[(ba, fi, ca)] = d
            lista.append(d)
        res[b] = lista
    return res
