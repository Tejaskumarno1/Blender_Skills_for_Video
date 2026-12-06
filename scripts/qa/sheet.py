import bpy, numpy as np, glob, os, sys
src, out, cols, w, h = sys.argv[sys.argv.index("--")+1:]
cols, w, h = int(cols), int(w), int(h)
files = sorted(glob.glob(os.path.join(src, "*.png")))
rows = (len(files)+cols-1)//cols
sheet = np.ones((rows*(h+6), cols*(w+6), 4), np.float32)
for i,f in enumerate(files):
    im = bpy.data.images.load(f); W,H = im.size
    a = np.array(im.pixels[:], np.float32).reshape(H, W, 4)
    ys = (np.arange(h)*H/h).astype(int); xs = (np.arange(w)*W/w).astype(int)
    a = a[ys][:, xs]
    r, c = divmod(i, cols); R = rows-1-r
    sheet[R*(h+6):R*(h+6)+h, c*(w+6):c*(w+6)+w] = a
    print("CELL", i, os.path.basename(f))
img = bpy.data.images.new("sheet", sheet.shape[1], sheet.shape[0], alpha=True)
img.pixels = sheet.ravel(); img.filepath_raw = out; img.file_format = 'PNG'; img.save()
