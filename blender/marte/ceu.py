# Céu de Marte: céus reais (HDRI) passados a tons de pêssego e caramelo; o pôr do sol de setembro é azul, como os
# de Marte; tempestade de poeira em novembro; estrelas à noite. No céu, a Terra (um ponto azul que cresce até
# dezembro) e as duas luas, Fobos (atravessa o céu depressa) e Deimos.

import math

import bpy
from mathutils import Vector

from comum import ceu
from comum.geo import Malha, mat_luz
from rc import util

GLOBAIS = ["noite", "tempestade", "natal", "azul"]

LOOKS = {
    "abertura": dict(ceu="qwantani_morning_puresky", forca=0.35, expo=-0.1, noite=0.55, neblina=0.7),
    "m01": dict(ceu="qwantani_mid_morning_puresky", expo=-0.3, neblina=0.45),
    "m02": dict(ceu="qwantani_noon_puresky", expo=-0.3, neblina=0.4),
    "m03": dict(ceu="kloofendal_38d_partly_cloudy_puresky", expo=-0.15, neblina=0.45),
    "m04": dict(ceu="qwantani_noon_puresky", expo=-0.25, neblina=0.4),
    "m05": dict(ceu="qwantani_afternoon_puresky", expo=-0.2, neblina=0.45),
    "m06": dict(ceu="qwantani_late_afternoon_puresky", expo=-0.1, neblina=0.5),
    "m07": dict(ceu="qwantani_dusk_2_puresky", forca=0.6, expo=0.1, noite=0.5, neblina=0.5),
    "m08": dict(ceu="qwantani_night_puresky", forca=0.12, expo=0.3, noite=0.9, neblina=0.3),
    "m09": dict(ceu="qwantani_sunset_puresky", forca=0.8, expo=0.0, noite=0.3, azul=1.0, neblina=0.45),
    "m10": dict(ceu="qwantani_mid_morning_puresky", expo=-0.3, neblina=0.45),
    "m11": dict(ceu="kloofendal_overcast_puresky", forca=0.35, expo=0.25, noite=0.6, tempestade=1.0, neblina=0.85),
    "m12": dict(ceu="qwantani_night_puresky", forca=0.1, expo=0.35, noite=0.95, natal=1.0, neblina=0.3),
    "fecho": dict(ceu="qwantani_night_puresky", forca=0.08, expo=0.4, noite=1.0, natal=1.0, neblina=0.0),
}

# a meio de uma cena (segundos de desenho): o sol nasce na abertura; em julho cai a noite; no fim de novembro a
# tempestade abranda
EVENTOS = [
    ("abertura", 7.5, 7.0, dict(ceu="qwantani_mid_morning_puresky", forca=1.0, expo=-0.3, noite=0.0, neblina=0.5)),
    ("m07", 10.0, 6.0, dict(ceu="qwantani_night_puresky", forca=0.12, expo=0.3, noite=0.9, neblina=0.3)),
    ("m11", 15.6, 5.0, dict(tempestade=0.55, neblina=0.6)),
]

PESSEGO = (1.3, 0.8, 0.52)
AZUL = (0.55, 0.78, 1.35)
POEIRA = (1.0, 0.55, 0.3)
TERRA_DIR = Vector((0.25, 1.0, 0.3)).normalized()
TERRA_DIST = 2600.0


def marcianizar(ctx):
    """Passa o céu a tons de Marte (luminância × cor), junta estrelas à noite e acerta a cor da neblina."""
    w = bpy.context.scene.world
    nt = w.node_tree
    nos = util.Nos(nt)
    bg = nt.nodes["fundo"]
    tingido = bg.inputs["Color"].links[0].from_node
    orig = tingido.inputs[0].links[0].from_socket
    ctl = util.controlo_no(nos)
    bw = nos.no("ShaderNodeRGBToBW")
    nos.liga(orig, bw.inputs[0])
    tom = nos.mix("RGBA", ctl.outputs["azul"], (*PESSEGO, 1), (*AZUL, 1))
    tom = nos.mix("RGBA", ctl.outputs["tempestade"], tom, (*POEIRA, 1))
    mul = nos.no("ShaderNodeVectorMath", operation="SCALE")
    nos.liga(tom, mul.inputs[0])
    nos.liga(bw.outputs[0], mul.inputs["Scale"])
    nos.liga(mul.outputs[0], tingido.inputs[0])
    # estrelas (voronoi na direção), só à noite e sem tempestade
    tc = nos.no("ShaderNodeTexCoord")
    vor = nos.no("ShaderNodeTexVoronoi", voronoi_dimensions="3D", feature="F1")
    vor.inputs["Scale"].default_value = 300.0
    vor.inputs["Randomness"].default_value = 1.0
    nos.liga(tc.outputs["Generated"], vor.inputs["Vector"])
    ponto = nos.math("POWER", nos.math("SUBTRACT", 1.0, nos.math("DIVIDE", vor.outputs["Distance"], 0.16), clamp_=True), 4.0)
    sep = nos.no("ShaderNodeSeparateColor")
    nos.liga(vor.outputs["Color"], sep.inputs[0])
    brilho = nos.math("MULTIPLY", nos.math("POWER", sep.outputs[0], 6.0), 6.0)
    estrelas = nos.math("MULTIPLY", ponto, brilho)
    noite = nos.math("MULTIPLY", nos.math("SUBTRACT", ctl.outputs["noite"], 0.55, clamp_=True), 2.2)
    sem_poeira = nos.math("SUBTRACT", 1.0, ctl.outputs["tempestade"], clamp_=True)
    k = nos.math("MULTIPLY", nos.math("MULTIPLY", estrelas, noite), sem_poeira)
    soma = nos.no("ShaderNodeVectorMath", operation="ADD")
    nos.liga(tingido.outputs[0], soma.inputs[0])
    est = nos.no("ShaderNodeCombineXYZ")
    for i in range(3):
        nos.liga(k, est.inputs[i])
    nos.liga(est.outputs[0], soma.inputs[1])
    nos.liga(soma.outputs[0], bg.inputs["Color"])
    # neblina: a cor do horizonte de cada céu passa a pêssego (ou poeira, na tempestade)
    comp = bpy.context.scene.compositing_node_group
    fcs = [util._canal(comp, 'nodes["cor_neblina"].outputs[0].default_value', i) for i in range(3)]
    if all(len(fc.keyframe_points) for fc in fcs):
        n = len(fcs[0].keyframe_points)
        for j in range(n):
            f = fcs[0].keyframe_points[j].co.x
            r, g, b = (fcs[i].keyframe_points[j].co.y for i in range(3))
            lum = 0.3 * r + 0.59 * g + 0.11 * b
            tp = ceu.global_em(ctx, "tempestade", f)
            alvo = [PESSEGO[i] * (1 - tp) + POEIRA[i] * tp for i in range(3)]
            for i in range(3):
                kp = fcs[i].keyframe_points[j]
                kp.co.y = lum * alvo[i] * 0.85
                kp.handle_left.y = kp.handle_right.y = kp.co.y
        for fc in fcs:
            fc.update()


def astros(ctx):
    """A Terra (ponto azul, maior em dezembro) e as duas luas."""
    F = ctx.F
    col = ctx.col("astros")
    g = Malha()
    g.esfera((0, 0, 0), 1.0, mat_luz("terra_ceu", (0.35, 0.6, 1.0), 6.0), seg=24)
    g.esfera((0.25, -0.1, 0.35), 0.45, mat_luz("terra_nuvens", (0.95, 0.97, 1.0), 7.0), seg=12, esc=(1.0, 1.0, 0.5))
    terra = g.objeto("terra", col, loc=tuple(TERRA_DIR * TERRA_DIST))
    s0, s1 = 7.0, 26.0
    util.animar_vetor(terra, "scale", [0, F("m11", 0.0), F("m12", 0.5)], [(s0,) * 3, (s0 * 1.4,) * 3, (s1,) * 3], interp="BEZIER")
    ctx.terra = terra
    # Fobos: batata cinzenta, atravessa o céu de oeste para leste várias vezes no ano
    fobos_m = bpy.data.materials.get("fobos") or util.material("fobos", (0.32, 0.28, 0.25, 1), rug=0.9)
    g = Malha()
    g.esfera((0, 0, 0), 1.0, fobos_m, seg=16, esc=(1.3, 1.0, 0.85))
    fobos = g.objeto("fobos", col)
    fobos.scale = (14.0,) * 3
    periodo = 60 * ctx.fps
    fs, ps = [], []
    for f in range(0, ctx.n + periodo, periodo // 12):
        u = (f % periodo) / periodo
        a = math.pi * (1.1 - 1.2 * u)
        ps.append((1800 * math.cos(a), 1400 + 300 * math.sin(a * 2), 500 + 700 * math.sin(a)))
        fs.append(f)
    util.animar_vetor(fobos, "location", fs, ps, interp="LINEAR")
    g = Malha()
    g.esfera((0, 0, 0), 1.0, fobos_m, seg=12)
    deimos = g.objeto("deimos", col, loc=(-900.0, 2200.0, 700.0))
    deimos.scale = (6.0,) * 3


def construir(ctx):
    # os eventos estão em segundos de desenho: esticam com a cena, como o resto
    eventos = [(c, s * ctx.escala(c), d, alt) for c, s, d, alt in EVENTOS]
    ceu.construir(ctx, LOOKS, GLOBAIS, eventos, mist=(60.0, 900.0), bloom=0.6, sol_alvo=math.radians(-140))
    marcianizar(ctx)
    astros(ctx)
