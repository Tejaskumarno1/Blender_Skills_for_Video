import bpy, glob, os, sys
lo, hi = [int(x) for x in sys.argv[sys.argv.index("--")+1:]]
bad = []
for i in range(lo, hi + 1):
    p = r"D:\new_2_video\Renders\ep01_final\frame_%04d.png" % i
    try:
        im = bpy.data.images.load(p); w, h = im.size
        if (w, h) != (1080, 1920) or len(im.pixels) == 0: bad.append((i, "size %dx%d" % (w, h)))
        bpy.data.images.remove(im)
    except Exception as e: bad.append((i, "load error"))
print("FRAMECHECK %d-%d bad:" % (lo, hi), bad if bad else "none")
