# Monta a viagem aos confins do universo no Blender a partir de out/blender/cena.json (exportado por
# `npm run cena`) e guarda out/blender/retro.blend, pronto a renderizar.
#
#   blender -b --factory-startup -P blender/construir.py -- [--qualidade rascunho|final]

import argparse
import json
import os
import sys
import time

RAIZ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, RAIZ)

import bpy

from espaco import camara, estrelas, galaxia, lugares, meses, mundo, nave, portal
from espaco.rota import Rota
from rc import util

PROJETO = os.path.dirname(RAIZ)

# Segundos para que a coreografia de cada cena foi desenhada (planos de câmara e acontecimentos).
# Se o roteiro der outra duração a uma cena, os tempos dentro dela esticam ou encolhem na mesma proporção.
DESENHO = {
    "abertura": 18.0,
    "m01": 15.5,
    "m02": 15.5,
    "m03": 15.0,
    "m04": 18.0,
    "m05": 18.0,
    "m06": 21.0,
    "m07": 18.0,
    "m08": 15.0,
    "m09": 16.0,
    "m10": 16.0,
    "m11": 21.0,
    "m12": 13.0,
    "fecho": 22.0,
}


class Contexto:
    def __init__(self, cena):
        self.cena = cena
        self.desenho = DESENHO
        self.ano = cena["ano"]
        self.bairros = {b["id"]: b for b in cena["bairros"]}
        self.cores = {b["id"]: b["cor"] for b in cena["bairros"]}
        self._cols = {}

    def col(self, nome):
        if nome not in self._cols:
            c = bpy.data.collections.new(nome)
            bpy.context.scene.collection.children.link(c)
            self._cols[nome] = c
        return self._cols[nome]

    def tem_grupo(self, lugar):
        return bool(self.bairros.get(lugar, {}).get("temGrupo"))

    def curto(self, lugar):
        """Nome curto do grupo do lugar ('' se não tiver grupo)."""
        return self.bairros.get(lugar, {}).get("curto") or ""

    def cor(self, lugar, padrao):
        """Cor do grupo do lugar (RGBA linear), ou `padrao` se o lugar não tiver grupo."""
        return util.hex_rgb(self.cores[lugar]) if self.tem_grupo(lugar) else padrao

    def entregas(self, lugar):
        return [e for e in self.cena["entregas"] if e["bairro"] == lugar]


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
    ee.shadow_pool_size = "1024"
    ee.shadow_ray_count = 2 if final else 1
    ee.shadow_step_count = 8 if final else 4
    ee.volumetric_end = 10
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.5
    sc.render.motion_blur_position = "START"  # ver os cortes em espaco/camara.py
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


def main():
    a = argumentos()
    t0 = time.time()
    cena = json.load(open(a.cena))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ctx = Contexto(cena)
    t = time.time()
    ctx.rota = Rota(cena, DESENHO)
    print(f"  rota: {ctx.rota.comprimento / 1000:.1f} km, {time.time() - t:.1f} s", flush=True)
    modulos = (
        ("céu e sol", mundo),
        ("nave", nave),
        ("estrelas", estrelas),
        ("lugares", lugares),
        ("portal", portal),
        ("meses", meses),
        ("galáxia", galaxia),
        ("câmara", camara),
    )
    for nome, mod in modulos:
        t = time.time()
        mod.construir(ctx)
        print(f"  {nome}: {time.time() - t:.1f} s", flush=True)
    definicoes_render(ctx, a)
    os.makedirs(os.path.dirname(a.blend), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=a.blend, compress=False)
    print(f"guardado {a.blend}: {len(bpy.data.objects)} objetos, {time.time() - t0:.0f} s")


main()
