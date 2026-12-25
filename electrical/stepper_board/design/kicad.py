"""Writers for the KiCad 8 board, project, footprint library and symbol library.

Sheet origin of the board is (OX, OY); KiCad's y axis points down, the board frame's points up.
A footprint stores the local positions of its pads and texts, but absolute text and pad angles.
"""
import json
import os

import board as B
import geom
import schematic
import shapes
from sexpr import Q, dump, uid

OX, OY = 100.0, 60.0
L, H = B.BOARD


def k(x, y):
    """board frame -> KiCad sheet"""
    return round(OX + x, 4), round(OY + H - y, 4)


def _local(ref_xy, rot, x, y):
    """board frame -> footprint frame (y down)"""
    u, v = shapes.rot(-rot % 4, x - ref_xy[0], y - ref_xy[1])
    return round(u, 4), round(-v, 4)


def _font(size=1.0, thick=0.15, justify=None, wide=1.0):
    e = ["effects", ["font", ["size", size, round(size * wide, 3)], ["thickness", thick]]]  # height, width
    if justify:
        e.append(["justify"] + justify.split())
    return e


def _stroke(w=geom.SILK_W):
    return ["stroke", ["width", w], ["type", "solid"]]


def _shape_nodes(prims, layer, tf, key, kind="fp"):
    out = []
    for i, p in enumerate(prims):
        u = ["uuid", uid(key, layer, i)]
        if p[0] == "poly":
            for j, (a, b) in enumerate(zip(p[1], p[1][1:])):
                out.append([kind + "_line", ["start", *tf(*a)], ["end", *tf(*b)], _stroke(), ["layer", Q(layer)], ["uuid", uid(key, layer, i, j)]])
        elif p[0] == "circle":
            c = tf(*p[1])
            e = tf(p[1][0] + p[2], p[1][1])
            out.append([kind + "_circle", ["center", *c], ["end", *e], _stroke(), ["fill", "none"], ["layer", Q(layer)], u])
        elif p[0] == "fill":
            out.append([kind + "_poly", ["pts"] + [["xy", *tf(*q)] for q in p[1]], _stroke(0), ["fill", "solid"], ["layer", Q(layer)], u])
    return out


def _outline_nodes(ref, tf, key):
    """Courtyard and fabrication outlines, merged so that each layer holds closed shapes."""
    from shapely.geometry import box
    from shapely.ops import unary_union
    out = []
    rects = geom.bodies(ref)
    if rects:
        g = unary_union([box(*r) for r in rects])
        for i, q in enumerate(getattr(g, "geoms", [g])):
            pts = [["xy", *tf(*c)] for c in q.exterior.coords[:-1]]
            out.append(["fp_poly", ["pts"] + pts, _stroke(0.05), ["fill", "none"], ["layer", Q("F.CrtYd")], ["uuid", uid(key, "crtyd", i)]])
            out.append(["fp_poly", ["pts"] + pts, _stroke(0.1), ["fill", "none"], ["layer", Q("F.Fab")], ["uuid", uid(key, "fab", i)]])
    for i, r in enumerate(geom.rects(ref, "module")):
        pts = [["xy", *tf(*c)] for c in ((r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3]))]
        out.append(["fp_poly", ["pts"] + pts, _stroke(0.1), ["fill", "none"], ["layer", Q("F.Fab")], ["uuid", uid(key, "module", i)]])
    return out


def _hidden(k_, v, a, key):
    return ["property", Q(k_), Q(v), ["at", 0, 0, a], ["unlocked", "yes"], ["layer", Q("F.Fab")], ["hide", "yes"], ["uuid", uid(key, k_)], _font(1.0)]


def pcb(path, project):
    names = list(B.NETS)
    num = {n: i + 1 for i, n in enumerate(names)}
    nn = schematic.netname
    layers = [(0, "F.Cu", "signal"), (31, "B.Cu", "signal"), (32, "B.Adhes", "user", "B.Adhesive"), (33, "F.Adhes", "user", "F.Adhesive"), (34, "B.Paste", "user"), (35, "F.Paste", "user"),
              (36, "B.SilkS", "user", "B.Silkscreen"), (37, "F.SilkS", "user", "F.Silkscreen"), (38, "B.Mask", "user"), (39, "F.Mask", "user"), (40, "Dwgs.User", "user", "User.Drawings"),
              (41, "Cmts.User", "user", "User.Comments"), (42, "Eco1.User", "user", "User.Eco1"), (43, "Eco2.User", "user", "User.Eco2"), (44, "Edge.Cuts", "user"), (45, "Margin", "user"),
              (46, "B.CrtYd", "user", "B.Courtyard"), (47, "F.CrtYd", "user", "F.Courtyard"), (48, "B.Fab", "user"), (49, "F.Fab", "user")]
    out = ["kicad_pcb", ["version", 20240108], ["generator", Q("pcbnew")], ["generator_version", Q("8.0")], ["general", ["thickness", B.THICK], ["legacy_teardrops", "no"]], ["paper", Q("A4")],
           ["title_block", ["title", Q(B.TITLE)], ["date", Q(B.DATE)], ["rev", Q(B.REV)], ["comment", 1, Q("Designed, not built. Written by electrical/stepper_board/design/make.py from board.py")]],
           ["layers"] + [[l[0], Q(l[1]), l[2]] + ([Q(l[3])] if len(l) > 3 else []) for l in layers],
           ["setup", ["pad_to_mask_clearance", B.MASK], ["allow_soldermask_bridges_in_footprints", "no"],
            ["pcbplotparams", ["layerselection", "0x00010fc_ffffffff"], ["plot_on_all_layers_selection", "0x0000000_00000000"], ["disableapertmacros", "no"], ["usegerberextensions", "yes"],
             ["usegerberattributes", "yes"], ["usegerberadvancedattributes", "yes"], ["creategerberjobfile", "no"], ["dashed_line_dash_ratio", "12.000000"], ["dashed_line_gap_ratio", "3.000000"],
             ["svgprecision", 4], ["plotframeref", "no"], ["viasonmask", "no"], ["mode", 1], ["useauxorigin", "no"], ["hpglpennumber", 1], ["hpglpenspeed", 20], ["hpglpendiameter", "15.000000"],
             ["pdf_front_fp_property_popups", "yes"], ["pdf_back_fp_property_popups", "yes"], ["dxfpolygonmode", "yes"], ["dxfimperialunits", "yes"], ["dxfusepcbnewfont", "yes"],
             ["psnegative", "no"], ["psa4output", "no"], ["plotreference", "yes"], ["plotvalue", "yes"], ["plotfptext", "yes"], ["plotinvisibletext", "no"], ["sketchpadsonfab", "no"],
             ["subtractmaskfromsilk", "yes"], ["outputformat", 1], ["mirror", "no"], ["drillshape", 0], ["scaleselection", 1], ["outputdirectory", Q("")]]],
           ["net", 0, Q("")]] + [["net", num[n], Q(nn(n))] for n in names]
    labels = geom.labels()
    refs = list(B.PARTS) + [w[0] for w in geom.wires()]
    for ref in refs:
        if ref in B.PARTS:
            p = B.PARTS[ref]
            rot = p.get("rot", 0)
            o = geom.hole_xy(p["at"])
            name, title, value = p["package"], geom.pkg(ref)["title"], p["value"]
            pads = [(n, h, net, geom.pkg(ref)["square1"] and n == 1) for n, (h, net) in geom.pins(ref).items()]
            meta = (p.get("dk", ""), p.get("what", ""))
        else:
            _, net, a, b = [w for w in geom.wires() if w[0] == ref][0]
            (ca, ra), (cb, rb) = geom.hole_rc(a), geom.hole_rc(b)
            n = abs(ca - cb) + abs(ra - rb)
            rot = 0 if cb > ca else 2 if cb < ca else 1 if rb > ra else 3
            o = geom.hole_xy(a)
            name, title, value = shapes.wire(n)["name"], shapes.wire(n)["title"], "wire"
            pads = [(1, a, net, False), (2, b, net, False)]
            meta = ("", "insulated 22 AWG solid wire")
        A = 90 * rot
        tf = lambda x, y, o=o, rot=rot: _local(o, rot, x, y)
        x, y = k(*o)
        node = ["footprint", Q("gripper:" + name), ["layer", Q("F.Cu")], ["uuid", uid("fp", ref)], ["at", x, y, A], ["descr", Q(title)]]
        texts = {t["kind"]: t for t in labels if t["ref"] == ref and t["kind"] in ("ref", "value")}
        for kind, prop, txt in (("ref", "Reference", ref), ("value", "Value", value)):
            t = texts.get(kind)
            if t:
                node.append(["property", Q(prop), Q(txt), ["at", *tf(t["x"], t["y"]), t["rot"]], ["layer", Q("F.SilkS")], ["uuid", uid("fp", ref, prop)], _font(t["size"], wide=t.get("wide", 1.0))])
            else:
                node.append(["property", Q(prop), Q(txt), ["at", *tf(*geom.centre(ref)), 0], ["layer", Q("F.Fab")], ["uuid", uid("fp", ref, prop)], _font(1.0)])
        node += [_hidden("Footprint", "gripper:" + name, A, ("fp", ref)), _hidden("Datasheet", meta[0], A, ("fp", ref)), _hidden("Description", meta[1], A, ("fp", ref))]
        node += [["path", Q("/" + uid("symbol", ref))], ["sheetname", Q("Root")], ["sheetfile", Q(project + ".kicad_sch")], ["attr", "through_hole"]]
        node += _shape_nodes(geom.silk_trimmed(ref), "F.SilkS", tf, ("fp", ref))
        if ref in B.PARTS:
            node += _outline_nodes(ref, tf, ("fp", ref))
        for t in labels:
            if t["ref"] == ref and t["kind"] not in ("ref", "value") and t["side"] == "F":
                node.append(["fp_text", "user", Q(t["text"]), ["at", *tf(t["x"], t["y"]), t["rot"]], ["layer", Q("F.SilkS")], ["uuid", uid("fp", ref, t["kind"], t["text"])], _font(t["size"], wide=t.get("wide", 1.0))])
        for n, h, net, sq in pads:
            q = ["pad", Q(str(n)), "thru_hole", "rect" if sq else "circle", ["at", *tf(*geom.hole_xy(h)), A], ["size", B.PAD, B.PAD], ["drill", B.DRILL], ["layers", Q("*.Cu"), Q("*.Mask")],
                 ["remove_unused_layers", "no"]]
            if net:
                q.append(["net", num[net], Q(nn(net))])
            q += [["pintype", Q("passive")], ["uuid", uid("pad", ref, n)]]
            node.append(q)
        out.append(node)
    for i, (hx, hy) in enumerate(B.HOLES):
        x, y = k(hx, hy)
        key = ("hole", i)
        out.append(["footprint", Q("gripper:MountingHole_2.2mm_M2"), ["layer", Q("F.Cu")], ["uuid", uid(*key)], ["at", x, y], ["descr", Q("M2 screw, 2.2 mm hole, 4.5 mm head")],
                    ["property", Q("Reference"), Q("H%d" % (i + 1)), ["at", 0, -3, 0], ["layer", Q("F.Fab")], ["uuid", uid(*key, "r")], _font()],
                    ["property", Q("Value"), Q("M2"), ["at", 0, 3, 0], ["layer", Q("F.Fab")], ["uuid", uid(*key, "v")], _font()],
                    ["attr", "exclude_from_pos_files", "exclude_from_bom"],
                    ["fp_circle", ["center", 0, 0], ["end", B.HEAD / 2, 0], _stroke(0.05), ["fill", "none"], ["layer", Q("F.CrtYd")], ["uuid", uid(*key, "c")]],
                    ["pad", Q(""), "np_thru_hole", "circle", ["at", 0, 0], ["size", B.HOLE_D, B.HOLE_D], ["drill", B.HOLE_D], ["layers", Q("*.Cu"), Q("*.Mask")], ["uuid", uid(*key, "p")]]])
    out.append(["gr_rect", ["start", *k(0, H)], ["end", *k(L, 0)], ["stroke", ["width", 0.1], ["type", "default"]], ["fill", "none"], ["layer", Q("Edge.Cuts")], ["uuid", uid("edge")]])
    for i, t in enumerate(labels):
        if t["ref"] is None or t["side"] == "B":
            back = t["side"] == "B"
            out.append(["gr_text", Q(t["text"]), ["at", *k(t["x"], t["y"]), t["rot"]], ["layer", Q("B.SilkS" if back else "F.SilkS")], ["uuid", uid("text", i, t["text"])],
                        _font(t["size"], justify="mirror" if back else None, wide=t.get("wide", 1.0))])
    for i, (net, a, b) in enumerate(geom.segments()):
        out.append(["segment", ["start", *k(*geom.hole_xy(a))], ["end", *k(*geom.hole_xy(b))], ["width", geom.width(net)], ["layer", Q("B.Cu")], ["net", num[net]], ["uuid", uid("seg", i)]])
    if B.PRINT_JUMPERS:
        for ref, net, a, b in geom.wires():
            out.append(["segment", ["start", *k(*geom.hole_xy(a))], ["end", *k(*geom.hole_xy(b))], ["width", geom.width(net)], ["layer", Q("F.Cu")], ["net", num[net]], ["uuid", uid("top", ref)]])
    with open(path, "w", encoding="utf8", newline="\n") as f:
        f.write(dump(out) + "\n")


def footprint_library(folder):
    """One .kicad_mod per package, drawn at rotation 0."""
    os.makedirs(folder, exist_ok=True)
    packs = {p["package"]: shapes.package(p["package"]) for p in B.PARTS.values()}
    for _, _, a, b in geom.wires():
        (ca, ra), (cb, rb) = geom.hole_rc(a), geom.hole_rc(b)
        w = shapes.wire(abs(ca - cb) + abs(ra - rb))
        packs[w["name"]] = w
    tf = lambda x, y: (round(x, 4), round(-y, 4))
    for name, d in packs.items():
        prims = []
        for p in d["silk"]:
            prims.append(p if p[0] != "arc" else ("poly", geom.arc_points(*p[1:])))
        xs = [c for b in d["body"] for c in (b[1], b[3])] or [-1, 1]
        key = ("lib", name)
        node = ["footprint", Q(name), ["version", 20240108], ["generator", Q("pcbnew")], ["generator_version", Q("8.0")], ["layer", Q("F.Cu")], ["descr", Q(d["title"])],
                ["property", Q("Reference"), Q("REF**"), ["at", 0, round(-max(xs) - 1.5, 2), 0], ["layer", Q("F.SilkS")], ["uuid", uid(*key, "r")], _font()],
                ["property", Q("Value"), Q(name), ["at", 0, round(-min(xs) + 1.5, 2), 0], ["layer", Q("F.Fab")], ["uuid", uid(*key, "v")], _font()],
                _hidden("Footprint", "", 0, key), _hidden("Datasheet", "", 0, key), _hidden("Description", d["title"], 0, key), ["attr", "through_hole"]]
        node += _shape_nodes(prims, "F.SilkS", tf, key)
        for i, b in enumerate(d["body"]):
            node.append(["fp_rect", ["start", *tf(b[0], b[1])], ["end", *tf(b[2], b[3])], _stroke(0.05), ["fill", "none"], ["layer", Q("F.Fab")], ["uuid", uid(*key, "b", i)]])
        for n, dx, dy in d["pins"]:
            node.append(["pad", Q(str(n)), "thru_hole", "rect" if d["square1"] and n == 1 else "circle", ["at", *tf(dx * shapes.P, dy * shapes.P)], ["size", B.PAD, B.PAD], ["drill", B.DRILL],
                         ["layers", Q("*.Cu"), Q("*.Mask")], ["remove_unused_layers", "no"], ["uuid", uid(*key, "pad", n)]])
        with open(os.path.join(folder, name + ".kicad_mod"), "w", encoding="utf8", newline="\n") as f:
            f.write(dump(node) + "\n")


def project_file(path, project):
    nn = schematic.netname
    base = {"bus_width": 12, "clearance": B.CLEAR, "diff_pair_gap": 0.25, "diff_pair_via_gap": 0.25, "diff_pair_width": 0.2, "line_style": 0, "microvia_diameter": 0.3, "microvia_drill": 0.1,
            "pcb_color": "rgba(0, 0, 0, 0.000)", "schematic_color": "rgba(0, 0, 0, 0.000)", "via_diameter": 2.0, "via_drill": 1.0, "wire_width": 6}
    classes = [dict(base, name="Default", track_width=B.WIDTH["signal"])] + [dict(base, name=c, track_width=B.WIDTH[c]) for c in ("power", "motor")]
    pats = [{"netclass": B.NETS[n]["cls"], "pattern": nn(n)} for n in B.NETS if B.NETS[n]["cls"] != "signal"]
    d = {"board": {"3dviewports": [], "design_settings": {"defaults": {"board_outline_line_width": 0.1, "copper_line_width": 0.8, "silk_line_width": 0.15, "silk_text_size_h": 1.0, "silk_text_size_v": 1.0,
                                                                       "silk_text_thickness": 0.15, "pads": {"drill": B.DRILL, "height": B.PAD, "width": B.PAD}},
                                                          "diff_pair_dimensions": [], "drc_exclusions": [],
                                                          "rule_severities": {"lib_footprint_issues": "ignore", "lib_footprint_mismatch": "ignore"},
                                                          "rules": {"min_clearance": B.CLEAR, "min_copper_edge_clearance": 0.5, "min_hole_clearance": 0.35, "min_hole_to_hole": 0.5,
                                                                    "min_silk_clearance": 0.0, "min_text_height": 1.0, "min_text_thickness": 0.15, "min_through_hole_diameter": 1.0,
                                                                    "min_track_width": 0.8, "min_via_annular_width": 0.25, "min_via_diameter": 1.5, "solder_mask_to_copper_clearance": 0.0},
                                                          "track_widths": [0.0, 0.8, 1.5], "via_dimensions": []},
                   "ipc2581": {}, "layer_presets": [], "viewports": []},
         "boards": [], "cvpcb": {"equivalence_files": []}, "libraries": {"pinned_footprint_libs": [], "pinned_symbol_libs": []},
         "meta": {"filename": project + ".kicad_pro", "version": 1},
         "net_settings": {"classes": classes, "meta": {"version": 3}, "net_colors": None, "netclass_assignments": None, "netclass_patterns": pats},
         "pcbnew": {"last_paths": {}, "page_layout_descr_file": ""},
         "schematic": {"legacy_lib_dir": "", "legacy_lib_list": []},
         "sheets": [[str(schematic.ROOT), "Root"]], "text_variables": {}}
    with open(path, "w", encoding="utf8", newline="\n") as f:
        json.dump(d, f, indent=2)
        f.write("\n")


def write_all(folder, project):
    os.makedirs(folder, exist_ok=True)
    pcb(os.path.join(folder, project + ".kicad_pcb"), project)
    schematic.write(os.path.join(folder, project + ".kicad_sch"), project)
    project_file(os.path.join(folder, project + ".kicad_pro"), project)
    footprint_library(os.path.join(folder, "gripper.pretty"))
    with open(os.path.join(folder, "gripper.kicad_sym"), "w", encoding="utf8", newline="\n") as f:
        f.write(dump(schematic.library()) + "\n")
    with open(os.path.join(folder, "fp-lib-table"), "w", encoding="utf8", newline="\n") as f:
        f.write('(fp_lib_table\n  (version 7)\n  (lib (name "gripper")(type "KiCad")(uri "${KIPRJMOD}/gripper.pretty")(options "")(descr "Gripper controller footprints"))\n)\n')
    with open(os.path.join(folder, "sym-lib-table"), "w", encoding="utf8", newline="\n") as f:
        f.write('(sym_lib_table\n  (version 7)\n  (lib (name "gripper")(type "KiCad")(uri "${KIPRJMOD}/gripper.kicad_sym")(options "")(descr "Gripper controller symbols"))\n)\n')
