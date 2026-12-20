# -*- coding: utf-8 -*-
"""Apply the coupled-state visuals to the official CR400AF front mdl.

v0.2 (2026-12-20): real "open mouth" replacement.
  * The official closed-body nodes named front_body (lod0/lod1/lod2) get inverse
    animation keys: `inner_forward_parts_on` / `inner_backward_parts_on` are mapped to the
    zero-scale animations inner_*_parts_off.ani. When the car is at a train end these states
    are inactive -> no animation -> original closed body visible unchanged. When it is an
    interior car of a coupled consist (inner_* on) the original body is scaled to zero.
  * Alternate full-body nodes (fwd/bwd, every lod) show msh/fuxing_open_body_lod0.msh only
    while inner_forward / inner_backward is active (identity on, zero off). That mesh was
    built in Blender by tools/build_fuxing_open_body_blender.py:
      submesh0 = original body + flared coloured outer cowl (official mat/fuxing_hao.mtl, original UVs)
      submesh1 = dark recessed nose cavity (mat/fuxing_cowl_cavity.mtl)
  * Coupler-only nodes (lod0/lod1) show msh/e3_coupler_lod0.msh extracted in Blender from the
    E3 Shinkansen mod (mat/e3_palette_0.mtl) on the same inner states.

Animation state semantics: TF3 scripts/transformator_util.tl addAnimationStatesRailVehicles;
same scheme as E3 Shinkansen e3nk_11.mdl. No raw binary editing here: only the text mdl is
generated from the untouched official reference mdl; meshes come from Blender scripts.
"""
import sys, re, io, os

S = 1.15
TX = 1.94
TZ = -0.342

# v0.3: coupling distance. Official metadata.extent.bbMax.x = 15.3484 (closed nose tip).
# Open-body coloured lip actually reaches only x = 14.5344. The simulation uses metadata
# extent as the vehicle length so facing extents define the gap when two units couple.
# Setting bbMax.x to 14.5644 leaves ~0.06 m clearance between the two flared lips:
#   centre distance = 2 * 14.5644 = 29.1288 ; lips span 2 * 14.5344 = 29.0688 -> gap 0.06 m.
# (Single closed cars visually overhang this declared extent by ~0.78 m at the nose; their
#  rear extent is untouched so spacing of cars inside one unit is unchanged.)
COUPLING_EXTENT_X = 14.5644

def tighten_coupling_extent(text):
    pat = re.compile(r'(extent\s*=\s*\{\s*\n\s*bbMax\s*=\s*\{\s*)15\.3484(\s*,)')
    out, n = pat.subn(lambda m: m.group(1) + str(COUPLING_EXTENT_X) + m.group(2), text, count=1)
    if n != 1:
        raise SystemExit("metadata extent.bbMax.x official value not found exactly once")
    return out

def anim_line(prefix, i3, i4, state_key, file_state):
    return (
        f"{i3}{prefix}_{state_key} = {{\n"
        f"{i4}params = {{\n"
        f"{i4}\tid = \"/vehicle/shared/ani/{prefix}_{file_state}.ani\",\n"
        f"{i4}}},\n"
        f"{i4}type = \"FILE_REF\",\n"
        f"{i3}}},\n"
    )

def node_block(name, anim_prefix, indent="\t\t\t\t\t\t"):
    i2 = indent + "\t"; i3 = i2 + "\t"; i4 = i3 + "\t"
    lines = [indent + "{ ", i2 + "animations = { ",
             anim_line(anim_prefix, i3, i4, "off", "off").rstrip("\n"),
             anim_line(anim_prefix, i3, i4, "on", "on").rstrip("\n"),
             i2 + "},",
             i2 + 'materials = { "mat/e3_palette_0.mtl", },',
             i2 + 'mesh = "msh/e3_coupler_lod0.msh",',
             i2 + f'name = "{name}",',
             i2 + f"transf = {{ {S}, 0, 0, 0, 0, {S}, 0, 0, 0, 0, {S}, 0, {TX}, 0, {TZ}, 1, }},",
             indent + "},"]
    return "\n".join(lines) + "\n"

def open_body_block(name, anim_prefix, indent="\t\t\t\t\t\t"):
    i2 = indent + "\t"; i3 = i2 + "\t"; i4 = i3 + "\t"
    lines = [indent + "{ ", i2 + "animations = { ",
             anim_line(anim_prefix, i3, i4, "off", "off").rstrip("\n"),
             anim_line(anim_prefix, i3, i4, "on", "on").rstrip("\n"),
             i2 + "},",
             i2 + 'materials = { "mat/fuxing_hao.mtl", "mat/fuxing_cowl_cavity.mtl", },',
             i2 + 'mesh = "msh/fuxing_open_body_lod0.msh",',
             i2 + f'name = "{name}",',
             i2 + "transf = { 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, },",
             indent + "},"]
    return "\n".join(lines) + "\n"

def hide_when_inner(text):
    """Add inverse inner-state animations to each original front_body node (3 lods)."""
    pat = re.compile(
        r'(?P<ind>\t+)\{\s*\n(?P<i2>\t+)materials = \{ (?P<mats>[^\n]+?) \},\s*\n'
        r'(?P=i2)mesh = "(?P<mesh>msh/front_body_lod\d\.msh)",\s*\n'
        r'(?P=i2)name = "front_body",\s*\n'
        r'(?P=i2)transf = (?P<transf>\{[^\n]+?\}),\s*\n'
        r'(?P=ind)\},')
    count = [0]
    def repl(m):
        count[0] += 1
        ind, i2 = m.group("ind"), m.group("i2")
        i3 = i2 + "\t"; i4 = i3 + "\t"
        a = anim_line("inner_forward_parts", i3, i4, "on", "off").rstrip("\n")
        b = anim_line("inner_backward_parts", i3, i4, "on", "off").rstrip("\n")
        return (f"{ind}{{ \n{i2}animations = {{ \n{a}\n{b}\n{i2}}},\n"
                f"{i2}materials = {{ {m.group('mats')} }},\n{i2}mesh = \"{m.group('mesh')}\",\n"
                f"{i2}name = \"front_body\",\n{i2}transf = {m.group('transf')},\n{ind}}},")
    out = pat.sub(repl, text)
    if count[0] != 3:
        raise SystemExit(f"expected 3 front_body nodes, matched {count[0]}")
    return out

def main():
    if len(sys.argv) < 3:
        print("usage: apply_e3_cowl.py <source_front.mdl> <output_front.mdl>"); sys.exit(2)
    src, dst = sys.argv[1], sys.argv[2]
    text = io.open(src, encoding="utf-8", newline="").read()
    if "e3_coupler_inner_fwd" in text or "front_body_open" in text or "fuxing_open_body_inner_fwd" in text:
        print("source already contains generated nodes; abort"); sys.exit(1)
    crlf = "\r\n" in text
    t = text.replace("\r\n", "\n")
    t = hide_when_inner(t)
    t = tighten_coupling_extent(t)
    anchor = '\n\t\t\t\t\t},\n\t\t\t\t\tname = "RootNode",'
    parts = t.split(anchor)
    if len(parts) != 4:
        print("unexpected lod count, anchors found:", len(parts) - 1); sys.exit(1)
    near = (node_block("e3_coupler_inner_fwd", "inner_forward_parts")
            + node_block("e3_coupler_inner_bwd", "inner_backward_parts")
            + open_body_block("fuxing_open_body_inner_fwd", "inner_forward_parts")
            + open_body_block("fuxing_open_body_inner_bwd", "inner_backward_parts"))
    far = (open_body_block("fuxing_open_body_inner_fwd", "inner_forward_parts")
           + open_body_block("fuxing_open_body_inner_bwd", "inner_backward_parts"))
    out = (parts[0] + "\n" + near.rstrip("\n") + anchor
           + parts[1] + "\n" + near.rstrip("\n") + anchor
           + parts[2] + "\n" + far.rstrip("\n") + anchor + parts[3])
    if crlf:
        out = out.replace("\n", "\r\n")
    io.open(dst, "w", encoding="utf-8", newline="").write(out)
    print("v0.3: metadata extent.bbMax.x -> 14.5644 (tight coupling); inverted original front_body animations (3 lods); inserted coupler (lod0/1) + open-body replacement nodes (lod0/1/2) into", os.path.basename(dst))

main()
