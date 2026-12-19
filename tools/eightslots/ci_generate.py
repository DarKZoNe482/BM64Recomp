"""Recompiles the game with the eight player slot patches. Usage: ci_generate.py <N64Recomp binary>

Run from the repository root, with bm64.decomp.us.z64 in place. The patch generator reads the recompiler's output
for the unpatched config (tools/eightslots/.analysis), then the patched config is recompiled into RecompiledFuncs.
"""
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
os.chdir(ROOT)
recomp = os.path.abspath(sys.argv[1])

with open("bm64.us.toml", newline="") as f:
    text = f.read()
analysis = text.replace('output_func_path = "RecompiledFuncs"', 'output_func_path = "tools/eightslots/.analysis"')
if analysis == text:
    sys.exit("bm64.us.toml: output_func_path not found")
os.makedirs("tools/eightslots/.analysis", exist_ok=True)
with open("bm64.analysis.toml", "w", newline="") as f:
    f.write(analysis)

for command in ([recomp, "bm64.analysis.toml"],
                [sys.executable, "-I", "tools/eightslots/gen_patches.py"],
                [recomp, "bm64.eightslots.toml"]):
    print("+", " ".join(command), flush=True)
    subprocess.run(command, check=True)
os.remove("bm64.analysis.toml")
