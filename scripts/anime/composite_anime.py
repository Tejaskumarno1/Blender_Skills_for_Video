"""/anime compositing ('satsuei'): the look that turns flat layers into an anime frame. Run inside Blender 5.x.
setup(scene, ...) builds the compositor chain  Render Layers -> Glare (bloom) -> Lens distortion (slight colour fringe) -> Colour balance (grade) -> output
and sets the Standard view transform so flat palette colours stay exactly as drawn (Filmic/AgX would wash them out).
Film grain and vignette are a separate numpy pass on the rendered frames (post_grain.py), because the compositor in 5.3 has no grain node.
Blender 5.3 specifics found by probing: scene.compositing_node_group (not scene.node_tree), a Group Output node plus an 'Image' interface socket instead of a
Composite node, Glare/Lens distortion/Colour balance settings are node input sockets (menu sockets take strings such as 'Bloom')."""
import bpy


def _set(node, name, value):
    s = node.inputs.get(name)
    if s is None:
        return False
    try:
        s.default_value = value
        return True
    except Exception:
        return False


def setup(scene, bloom=True, bloom_strength=0.35, bloom_threshold=0.9, bloom_size=6, fringe=0.004, grade=None):
    """grade: dict(lift=(r,g,b), gamma=(r,g,b), gain=(r,g,b)) or None. Returns a list of what was applied (so a failed socket is visible, not silent)."""
    applied = []
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    ng = bpy.data.node_groups.new("anime_comp", "CompositorNodeTree")
    scene.compositing_node_group = ng
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    nodes, links = ng.nodes, ng.links
    rl = nodes.new("CompositorNodeRLayers")
    out = nodes.new("NodeGroupOutput")
    last = rl.outputs["Image"]
    if bloom:
        g = nodes.new("CompositorNodeGlare")
        for k, v in (("Type", "Bloom"), ("Quality", "High"), ("Threshold", bloom_threshold), ("Strength", bloom_strength), ("Size", bloom_size)):
            if _set(g, k, v):
                applied.append(f"glare.{k}={v}")
        links.new(last, g.inputs["Image"])
        last = g.outputs["Image"]
    if fringe:
        ld = nodes.new("CompositorNodeLensdist")
        for k, v in (("Dispersion", fringe), ("Distortion", 0.0)):
            if _set(ld, k, v):
                applied.append(f"lensdist.{k}={v}")
        links.new(last, ld.inputs["Image"])
        last = ld.outputs["Image"]
    if grade:
        cb = nodes.new("CompositorNodeColorBalance")
        _set(cb, "Type", "Lift/Gamma/Gain")
        for k, key in (("Lift", "lift"), ("Gamma", "gamma"), ("Gain", "gain")):
            if key in grade:
                for s in cb.inputs:
                    if s.name == k and s.type == "RGBA":
                        s.default_value = tuple(grade[key]) + (1.0,)
                        applied.append(f"colorbalance.{k}")
                        break
        links.new(last, cb.inputs["Image"])
        last = cb.outputs["Image"]
    links.new(last, out.inputs[0])
    scene.render.use_compositing = True
    return applied
