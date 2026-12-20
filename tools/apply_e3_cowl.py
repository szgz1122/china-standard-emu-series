# -*- coding: utf-8 -*-
"""Apply E3 Shinkansen's ready-made open cowl + coupler to the official CR400AF front mdl.

What it does (no mesh/binary editing at all):
  * Takes the untouched official fuxing_hao_front.mdl and inserts two nodes into lod0 + lod1:
      - IF_1_klappe_offen  (inner_forward_parts_on/off)   -> active when the car's front is coupled inside a consist
      - IB_1_klappe_offen  (inner_backward_parts_on/off)  -> active when the car's front is coupled as a reversed car
  * Both nodes reference the verbatim-copied E3 meshes/materials:
      msh/ew11_klappe_offen_lod0.msh(.blob)   (open cowl + coupler in one mesh)
      mat/e3k_lack_11.mtl, mat/e3_palette_0.mtl
  * No closed E3 cover is added: when the car is at a train end the official CR400AF nose stays as-is.

Switch semantics come from E3's e3nk_11.mdl and TF3 scripts/transformator_util.tl:
  addAnimationStatesRailVehicles() turns inner_*_parts_on only when a car has no exposed end
  (i.e. it is coupled on both sides inside the whole consist).
"""
import sys, re, io, os

S = 1.15
TX = 1.94
TZ = -0.342

def node_block(name, anim_prefix, indent="\t\t\t\t\t\t"):
    i2 = indent + "\t"
    i3 = i2 + "\t"
    i4 = i3 + "\t"
    def anim(suffix, onoff):
        return (
            f"{i3}{anim_prefix}_{onoff} = {{\n"
            f"{i4}params = {{\n"
            f"{i4}\tid = \"/vehicle/shared/ani/{anim_prefix}_{onoff}.ani\",\n"
            f"{i4}}},\n"
            f"{i4}type = \"FILE_REF\",\n"
            f"{i3}}},\n"
        )
    lines = []
    lines.append(indent + "{ ")
    lines.append(i2 + "animations = { ")
    lines.append(anim("off", "off").rstrip("\n"))
    lines.append(anim("on", "on").rstrip("\n"))
    lines.append(i2 + "},")
    lines.append(i2 + 'materials = { "mat/e3k_lack_11.mtl", "mat/e3_palette_0.mtl", },')
    lines.append(i2 + 'mesh = "msh/ew11_klappe_offen_lod0.msh",')
    lines.append(i2 + f'name = "{name}",')
    lines.append(i2 + f"transf = {{ {S}, 0, 0, 0, 0, {S}, 0, 0, 0, 0, {S}, 0, {TX}, 0, {TZ}, 1, }},")
    lines.append(indent + "},")
    return "\n".join(lines) + "\n"

def main():
    if len(sys.argv) < 3:
        print("usage: apply_e3_cowl.py <source_front.mdl> <output_front.mdl>"); sys.exit(2)
    src, dst = sys.argv[1], sys.argv[2]
    text = io.open(src, encoding="utf-8", newline="").read()
    if "IF_1_klappe_offen" in text:
        print("already contains E3 cowl nodes; abort"); sys.exit(1)
    crlf = "\r\n" in text
    # normalise to LF for manipulation
    t = text.replace("\r\n", "\n")
    anchor = '\n\t\t\t\t\t},\n\t\t\t\t\tname = "RootNode",'
    parts = t.split(anchor)
    if len(parts) != 4:
        print("unexpected lod count, anchors found:", len(parts) - 1); sys.exit(1)
    blocks = (
        node_block("IF_1_klappe_offen", "inner_forward_parts")
        + node_block("IB_1_klappe_offen", "inner_backward_parts")
    )
    # insert before closing brace of children in lod0 and lod1 only (E3 also uses these nodes only on near lods)
    blk = blocks.rstrip("\n")
    out = parts[0] + "\n" + blk + anchor + parts[1] + "\n" + blk + anchor + parts[2] + anchor + parts[3]
    if crlf:
        out = out.replace("\n", "\r\n")
    io.open(dst, "w", encoding="utf-8", newline="").write(out)
    print("inserted IF_1_klappe_offen + IB_1_klappe_offen into lod0 and lod1 of", os.path.basename(dst))

main()
