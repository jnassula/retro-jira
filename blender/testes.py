# Renderiza frames soltos de out/blender/retro.blend para ver o aspeto, sem tocar na sequência final.
#
#   blender -b out/blender/retro.blend -P blender/testes.py -- 2520 2760 [--escala 50] [--amostras 16] [--pasta out/blender/testes]

import argparse
import os
import sys
import time

import bpy

argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
p = argparse.ArgumentParser()
p.add_argument("frames", nargs="+", type=int)
p.add_argument("--escala", type=int, default=50)
p.add_argument("--amostras", type=int, default=16)
p.add_argument("--pasta", default=os.path.join(os.path.dirname(bpy.data.filepath), "testes"))
a = p.parse_args(argv)

sc = bpy.context.scene
sc.render.resolution_percentage = a.escala
sc.eevee.taa_render_samples = a.amostras
sc.render.use_overwrite = True
sc.render.use_placeholder = False
os.makedirs(a.pasta, exist_ok=True)
for f in a.frames:
    t = time.time()
    sc.frame_set(f)
    sc.render.filepath = os.path.join(a.pasta, f"f{f:05d}.png")
    bpy.ops.render.render(write_still=True)
    print(f"frame {f}: {time.time() - t:.1f} s", flush=True)
