# Ajusta o render antes de `-a` (corre com -P, antes de -s/-e/-a na linha de comandos).
#
#   blender -b out/blender/retro.blend -P blender/ajustar.py -s 2446 -e 2820 -a -- --escala 50 --amostras 16 --pasta out/blender/rascunho/ --sobrescrever

import argparse
import os
import sys

import bpy

argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
p = argparse.ArgumentParser()
p.add_argument("--escala", type=int)
p.add_argument("--amostras", type=int)
p.add_argument("--pasta")
p.add_argument("--sobrescrever", action="store_true")
a = p.parse_args(argv)

sc = bpy.context.scene
if a.escala:
    sc.render.resolution_percentage = a.escala
if a.amostras:
    sc.eevee.taa_render_samples = a.amostras
if a.pasta:
    os.makedirs(a.pasta, exist_ok=True)
    sc.render.filepath = os.path.join(a.pasta, "#####")
if a.sobrescrever:
    sc.render.use_overwrite = True
    sc.render.use_placeholder = False
print(f"render: {sc.render.resolution_x * sc.render.resolution_percentage // 100}x{sc.render.resolution_y * sc.render.resolution_percentage // 100}, "
      f"{sc.eevee.taa_render_samples} amostras, {sc.render.filepath}", flush=True)
