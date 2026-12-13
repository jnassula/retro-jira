# Movimento: circuitos que se repetem (veículos, pessoas, gaivotas) com Follow Path e uma curva,
# e trajetos únicos (um navio que chega, um balão) com chaves de posição e rumo.

import math

import bpy
from mathutils import Vector

from rc import util


def curva(nome, pontos, col, fechada=True, suave=False):
    """Curva (poly ou NURBS suave) que passa pelos pontos (x, y, z)."""
    cd = bpy.data.curves.new(nome, "CURVE")
    cd.dimensions = "3D"
    cd.twist_mode = "Z_UP"
    sp = cd.splines.new("NURBS" if suave else "POLY")
    sp.points.add(len(pontos) - 1)
    for p, v in zip(sp.points, pontos):
        p.co = (v[0], v[1], v[2] if len(v) > 2 else 0.0, 1.0)
    sp.use_cyclic_u = fechada
    if suave:
        sp.use_endpoint_u = not fechada
        sp.order_u = 3
    cd.path_duration = 100
    o = util.objeto(nome, cd, col)
    o.hide_render = True
    return o


def circuito(obj, cur, periodo, fase=0.0, sentido=1, eixo="FORWARD_Y"):
    """Põe `obj` a percorrer `cur` em `periodo` frames, a começar em `fase` (0..1), para sempre."""
    con = obj.constraints.new("FOLLOW_PATH")
    con.target = cur
    con.use_fixed_location = True
    con.use_curve_follow = True
    con.forward_axis = eixo if sentido > 0 else {"FORWARD_Y": "TRACK_NEGATIVE_Y", "FORWARD_X": "TRACK_NEGATIVE_X"}[eixo]
    con.up_axis = "UP_Z"
    a = -fase * periodo
    v0, v1 = (0.0, 1.0) if sentido > 0 else (1.0, 0.0)
    # a restrição não é um ID: o canal fica no objeto, com o caminho da restrição
    fc = util.animar(obj, f'constraints["{con.name}"].offset_factor', [a, a + periodo], [v0, v1])
    fc.modifiers.new("CYCLES")
    return con


class Trajeto:
    """Polilinha com comprimento acumulado: posição e direção a uma distância s."""

    def __init__(self, pontos):
        self.p = [Vector(v) for v in pontos]
        self.s = [0.0]
        for a, b in zip(self.p, self.p[1:]):
            self.s.append(self.s[-1] + (b - a).length)
        self.comprimento = self.s[-1]

    def em(self, s):
        s = min(max(s, 0.0), self.comprimento)
        for i in range(len(self.p) - 1):
            if s <= self.s[i + 1] or i == len(self.p) - 2:
                seg = self.s[i + 1] - self.s[i]
                u = (s - self.s[i]) / seg if seg > 0 else 0.0
                a, b = self.p[i], self.p[i + 1]
                return a.lerp(b, u), (b - a).normalized() if seg > 0 else Vector((0, 1, 0))
        return self.p[-1], Vector((0, 1, 0))


def ao_longo(obj, pontos, f0, f1, passo=2, ease=True, rumo=True, z_extra=None):
    """Leva `obj` ao longo dos pontos entre os frames f0 e f1 (rumo = virado para onde anda, frente +y)."""
    tr = Trajeto(pontos)
    frames, locs, yaws = [], [], []
    yaw_ant = None
    for f in list(range(f0, f1, passo)) + [f1]:
        u = (f - f0) / max(1, f1 - f0)
        if ease:
            u = util.ease_in_out_sine(u)
        p, d = tr.em(u * tr.comprimento)
        if z_extra:
            p = p + Vector((0, 0, z_extra(f)))
        yaw = math.atan2(-d.x, d.y)
        if yaw_ant is not None:
            while yaw - yaw_ant > math.pi:
                yaw -= 2 * math.pi
            while yaw - yaw_ant < -math.pi:
                yaw += 2 * math.pi
        yaw_ant = yaw
        frames.append(f)
        locs.append(tuple(p))
        yaws.append(yaw)
    util.animar_vetor(obj, "location", frames, locs)
    if rumo:
        util.animar(obj, "rotation_euler", frames, yaws, index=2)
    return frames[-1]


def visivel(obj, de, ate=None, recursivo=True):
    """Mostra o objeto (e os filhos) só entre os frames `de` e `ate`."""
    fr, vs = [0], [1]
    if de > 0:
        fr, vs = [0, de], [1, 0]
    else:
        vs = [0]
    if ate is not None:
        fr.append(ate)
        vs.append(1)
    obs = [obj] + (list(obj.children_recursive) if recursivo else [])
    for o in obs:
        util.animar(o, "hide_render", fr, vs, interp="CONSTANT")
        util.animar(o, "hide_viewport", fr, vs, interp="CONSTANT")
