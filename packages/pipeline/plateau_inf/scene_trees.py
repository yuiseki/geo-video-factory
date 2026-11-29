"""Street trees in a Blender scene (pp_scene.py --trees): OSM's trees (osm_street_trees) drawn from code (tree_shape).

    placements(trees, origin, centre, radius, local_meters) -> [{"tree", "x", "y", "variant", "turn", "scale"}]
    plant(scene, trees, origin, centre, radius, ground_z, season, local_meters)   (in Blender) -> trees placed

Each tree has one of VARIANTS shapes of its genus and size (the seed), a turn and a size within 10 %, all from its
OSM id and its place in the row, so a row of ginkgo is not one tree repeated and the same tree looks the same on
every run. A tree whose foot is under a roof (a ray up hits something) is left out, as street lamps are. --season
picks the leaves' colour; deciduous trees are bare in winter (tree_shape.leaf_colour).
"""
from __future__ import annotations

import math

VARIANTS = 4


def placements(trees, origin, centre, radius, local_meters):
    out = []
    for i, tree in enumerate(trees):
        x, y = local_meters(tree["lnglat"], origin)
        if math.hypot(x - centre[0], y - centre[1]) > radius:
            continue
        n = (int(tree["osm"]) * 2654435761 + i * 40503) & 0xFFFFFFFF
        out.append({"tree": tree, "x": x, "y": y, "variant": (n >> 3) % VARIANTS, "turn": (n >> 8) % 360,
                    "scale": 0.9 + 0.2 * ((n >> 17) % 101) / 100})
    return out


def plant(scene, trees, origin, centre, radius, ground_z, season, local_meters):  # pragma: no cover - Blender
    import bpy
    from mathutils import Vector

    from plateau_inf import tree_shape
    depsgraph = bpy.context.evaluated_depsgraph_get()
    bark = bpy.data.materials.new("tree-bark")
    bark.use_nodes = True
    bark.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.09, 0.07, 0.05, 1)
    bark.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
    leaf_mats, meshes = {}, {}

    def leaf_material(colour):
        if colour not in leaf_mats:
            m = bpy.data.materials.new("tree-leaves")
            m.use_nodes = True
            b = m.node_tree.nodes["Principled BSDF"]
            b.inputs["Base Color"].default_value = (*colour, 1)
            b.inputs["Roughness"].default_value = 0.8
            leaf_mats[colour] = m
        return leaf_mats[colour]

    def mesh(tree, variant):
        colour = tree_shape.leaf_colour(tree["genus"], tree["leaf_cycle"], season)
        key = (tree["form"], tree["height"], tree["crown"], colour, variant)
        if key not in meshes:
            shape = tree_shape.tree_mesh(tree["form"], tree["height"], tree["crown"], seed=variant + 1,
                                         leaves=colour is not None)
            me = bpy.data.meshes.new("tree")
            me.from_pydata(shape["verts"].tolist(), [], shape["faces"].tolist())
            me.materials.append(bark)
            if colour is not None:
                me.materials.append(leaf_material(colour))
            for poly, part in zip(me.polygons, shape["part"]):
                poly.material_index = int(part == tree_shape.LEAVES)
                poly.use_smooth = bool(part == tree_shape.LEAVES)
            meshes[key] = me
        return meshes[key]

    placed = 0
    for p in placements(trees, origin, centre, radius, local_meters):
        if scene.ray_cast(depsgraph, Vector((p["x"], p["y"], ground_z + 1.0)), Vector((0, 0, 1)), distance=300)[0]:
            continue                                   # inside a building or under a deck
        obj = bpy.data.objects.new("tree", mesh(p["tree"], p["variant"]))
        obj.location = (p["x"], p["y"], ground_z - 0.25)
        obj.rotation_euler = (0, 0, math.radians(p["turn"]))
        obj.scale = (p["scale"],) * 3
        scene.collection.objects.link(obj)
        placed += 1
    return placed
