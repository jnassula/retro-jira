# Monta a cidade no Blender a partir de out/blender/cena.json (exportado por `npm run cena`)
# e guarda out/blender/retro.blend, pronto a renderizar.
#
#   blender -b --factory-startup -P blender/construir.py -- [--qualidade rascunho|final]
#
# Normalmente corre-se com `npm run blender:construir` (exporta a cena e monta).

import argparse
import os
import sys
import time

RAIZ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, RAIZ)

import json

import bpy

from rc import camara, chao, clima, marcos, mundo, predios, util

PROJETO = os.path.dirname(RAIZ)


class Contexto:
    def __init__(self, cena):
        self.cena = cena
        self.pracas = {}
        self.luzes_noite = []
        self._cols = {}

    def col(self, nome):
        if nome not in self._cols:
            c = bpy.data.collections.new(nome)
            bpy.context.scene.collection.children.link(c)
            self._cols[nome] = c
        return self._cols[nome]


def argumentos():
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--cena", default=os.path.join(PROJETO, "out/blender/cena.json"))
    p.add_argument("--blend", default=os.path.join(PROJETO, "out/blender/retro.blend"))
    p.add_argument("--frames", default=os.path.join(PROJETO, "out/blender/frames/"))
    p.add_argument("--qualidade", default="final", choices=["rascunho", "final"])
    return p.parse_args(argv)


def definicoes_render(ctx, a):
    sc = bpy.context.scene
    cena = ctx.cena
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x = cena["largura"]
    sc.render.resolution_y = cena["altura"]
    sc.render.resolution_percentage = 100
    sc.render.fps = cena["fps"]
    sc.frame_start = 0
    sc.frame_end = cena["totalFrames"] - 1
    ee = sc.eevee
    final = a.qualidade == "final"
    ee.taa_render_samples = 24 if final else 16
    ee.use_raytracing = True
    ee.ray_tracing_method = "SCREEN"
    ee.use_fast_gi = True
    ee.fast_gi_method = "GLOBAL_ILLUMINATION"
    ee.use_shadows = True
    ee.shadow_ray_count = 2 if final else 1
    ee.shadow_step_count = 8 if final else 4
    ee.volumetric_start = 0.5
    ee.volumetric_end = 320
    ee.volumetric_tile_size = "8"
    ee.use_volumetric_shadows = True
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.5
    ee.motion_blur_steps = 1
    vs = sc.view_settings
    vs.view_transform = "AgX"
    try:
        vs.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
    img = sc.render.image_settings
    img.file_format = "PNG"
    img.color_mode = "RGB"
    img.color_depth = "8"
    img.compression = 15
    sc.render.filepath = os.path.join(a.frames, "#####")
    # retomável: não reescreve frames feitos e marca os que estão a ser feitos
    sc.render.use_overwrite = False
    sc.render.use_placeholder = True
    sc.render.use_persistent_data = True


def luzes_noite(ctx):
    """Candeeiros e outras luzes acendem-se com a noite."""
    amostras = ctx.amostras_look
    frames = [a[0] for a in amostras]
    noite = [mundo.valor(a, b, t, "noite") for _, a, b, t in amostras]
    for ld, energia in ctx.luzes_noite:
        util.animar(ld, "energy", frames, [n * energia for n in noite])


def main():
    a = argumentos()
    t0 = time.time()
    cena = json.load(open(a.cena))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ctx = Contexto(cena)
    for nome, mod in (("céu e estações", mundo), ("chão e ruas", chao), ("andares", predios), ("marcos", marcos), ("clima", clima), ("câmara", camara)):
        t = time.time()
        mod.construir(ctx)
        print(f"  {nome}: {time.time() - t:.1f} s", flush=True)
    luzes_noite(ctx)
    definicoes_render(ctx, a)
    os.makedirs(os.path.dirname(a.blend), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=a.blend, compress=False)
    n_obj = len(bpy.data.objects)
    print(f"guardado {a.blend}: {n_obj} objetos, {time.time() - t0:.0f} s")


main()
