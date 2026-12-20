# -*- coding: utf-8 -*-
"""Apply the coupled-state visuals to the official CR400AF front mdl:
   * extracted E3 coupler-only assembly
   * self-built CR400AF open-cowl prototype (see tools/build_fuxing_open_cowl_blender.py)

What it does (no mesh/binary editing at all):
  * Takes the untouched official fuxing_hao_front.mdl and inserts two nodes into lod0 + lod1:
      - e3_coupler_inner_fwd  (inner_forward_parts_on/off)   -> active when the car's front is coupled inside a consist
      - e3_coupler_inner_bwd  (inner_backward_parts_on/off)  -> active when the car's front is coupled as a reversed car
  * Both coupler nodes reference the coupler-only mesh built in Blender by
    tools/e3_extract_coupler_blender.py from the E3 open cowl+coupler mesh (122 central
    coupler islands kept, cowl islands removed), material mat/e3_palette_0.mtl.
  * Two more nodes reference the AI-rebuilt Fuxing open cowl prototype
    msh/fuxing_open_cowl_lod0.msh (submesh0 official fuxing_hao.mtl, submesh1 dark cavity
    liner fuxing_cowl_cavity.mtl) at identity transform.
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
    lines.append(i2 + 'materials = { "mat/e3_palette_0.mtl", },')
    lines.append(i2 + 'mesh = "msh/e3_coupler_lod0.msh",')
    lines.append(i2 + f'name = "{name}",')
    lines.append(i2 + f"transf = {{ {S}, 0, 0, 0, 0, {S}, 0, 0, 0, 0, {S}, 0, {TX}, 0, {TZ}, 1, }},")
    lines.append(indent + "},")
    return "\n".join(lines) + "\n"

def cowl_block(name, anim_prefix, indent="\t\t\t\t\t\t"):
    i2 = indent + "\t"
    i3 = i2 + "\t"
    i4 = i3 + "\t"
    def anim(onoff):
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
    lines.append(anim("off").rstrip("\n"))
    lines.append(anim("on").rstrip("\n"))
    lines.append(i2 + "},")
    lines.append(i2 + 'materials = { "mat/fuxing_hao.mtl", "mat/fuxing_cowl_cavity.mtl", },')
    lines.append(i2 + 'mesh = "msh/fuxing_open_cowl_lod0.msh",')
    lines.append(i2 + f'name = "{name}",')
    lines.append(i2 + "transf = { 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, },")
    lines.append(indent + "},")
    return "\n".join(lines) + "\n"

def main():
    if len(sys.argv) < 3:
        print("usage: apply_e3_cowl.py <source_front.mdl> <output_front.mdl>"); sys.exit(2)
    src, dst = sys.argv[1], sys.argv[2]
    text = io.open(src, encoding="utf-8", newline="").read()
    if "e3_coupler_inner_fwd" in text:
        print("already contains E3 coupler nodes; abort"); sys.exit(1)
    crlf = "\r\n" in text
    # normalise to LF for manipulation
    t = text.replace("\r\n", "\n")
    anchor = '\n\t\t\t\t\t},\n\t\t\t\t\tname = "RootNode",'
    parts = t.split(anchor)
    if len(parts) != 4:
        print("unexpected lod count, anchors found:", len(parts) - 1); sys.exit(1)
    blocks = (
        node_block("e3_coupler_inner_fwd", "inner_forward_parts")
        + node_block("e3_coupler_inner_bwd", "inner_backward_parts")
        + cowl_block("fuxing_open_cowl_inner_fwd", "inner_forward_parts")
        + cowl_block("fuxing_open_cowl_inner_bwd", "inner_backward_parts")
    )
    # insert before closing brace of children in lod0 and lod1 only (E3 also uses these nodes only on near lods)
    blk = blocks.rstrip("\n")
    out = parts[0] + "\n" + blk + anchor + parts[1] + "\n" + blk + anchor + parts[2] + anchor + parts[3]
    if crlf:
        out = out.replace("\n", "\r\n")
    io.open(dst, "w", encoding="utf-8", newline="").write(out)
    print("inserted coupler + Fuxing open-cowl prototype nodes into lod0 and lod1 of", os.path.basename(dst))

main()
