# Câmara: segue frame a frame a posição e o alvo calculados em src/city/camera.ts (de `cam` no roteiro, ou do plano automático).
# Profundidade de campo realista: nos planos próximos o fundo desfoca; nos planos gerais fica tudo nítido.

import math

import bpy

from . import util
from .util import V


def construir(ctx):
    cam_info = ctx.cena["camera"]
    col = ctx.col("camara")
    dados = bpy.data.cameras.new("camara")
    dados.sensor_fit = "VERTICAL"
    dados.sensor_height = 24
    dados.lens = 12 / math.tan(math.radians(cam_info["fov"] / 2))
    dados.clip_start = 0.03
    dados.clip_end = 900
    cam = util.objeto("camara", dados, col)
    alvo = util.objeto("alvo", None, col)
    con = cam.constraints.new("TRACK_TO")
    con.target = alvo
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    bpy.context.scene.camera = cam

    fr = cam_info["frames"]
    frames = list(range(len(fr)))
    pos = [V(*f[0:3]) for f in fr]
    tgt = [V(*f[3:6]) for f in fr]
    util.animar_vetor(cam, "location", frames, pos)
    util.animar_vetor(alvo, "location", frames, tgt)

    dados.dof.use_dof = True
    dados.dof.focus_object = alvo
    dados.dof.aperture_blades = 7
    # f/2.8 nos planos próximos (fundo desfocado), f/8 nos gerais (tudo nítido)
    fstop = []
    for p, t in zip(pos, tgt):
        d = (p - t).length
        fstop.append(2.8 + (8 - 2.8) * util.clamp((d - 7) / 13))
    util.animar(dados, "dof.aperture_fstop", frames[::3], fstop[::3])
    ctx.camara = cam
