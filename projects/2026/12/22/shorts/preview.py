from render import stories, frame, name, g
from PIL import Image
import sys

terrain = sys.argv[1] == "land"
sheet = Image.new("RGB", (900, 1335))
for i, s in enumerate(s for s in stories if (name(s) in g.settings) == terrain):
    for j in range(6):
        sheet.paste(frame(s, j * 75 + 55).resize((150, 267)), (150 * j, 267 * i))
sheet.save("out/" + sys.argv[1] + ".jpg", quality=92)
