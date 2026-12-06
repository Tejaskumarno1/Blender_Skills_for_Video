import bpy
def setup():
    win = bpy.context.window_manager.windows[0]
    sc = bpy.data.scenes.get("SCN_Town_Animation")
    if sc: win.scene = sc
    sc.frame_set(sc.frame_start)
    for area in win.screen.areas:
        if area.type == 'VIEW_3D':
            sp = area.spaces.active
            sp.shading.type = 'RENDERED'
            sp.region_3d.view_perspective = 'CAMERA'
            sp.overlay.show_overlays = False
    pass
    print("LIVE view ready")
    return None
bpy.app.timers.register(setup, first_interval=2.0)
