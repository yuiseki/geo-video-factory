"""一覧 (2021 年) にあって OSM に屋根の線が 1 本も無い市を、東西 8 つずつ無作為に選び (種 20261224)、
場所を特定できたものの空中写真 (地理院、600 m 四方) を並べる。いまも屋根があるかを目で見る。"""
import importlib, sys
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).parent)); m = importlib.import_module("04_sample_photos")
P = {"Atami":(139.0776,35.1032),"Tsu":(136.5134,34.7203),"Morioka":(141.1553,39.6976),"Shimizu":(138.4880,35.0240),"Seto":(137.0995,35.2255),"Nabari":(136.0935,34.6215),"Omiya":(139.6262,35.9068),"Urawa":(139.6550,35.8595),
     "Kasaoka":(133.5060,34.5035),"Saijo":(133.1830,33.9150),"Tosu":(130.5085,33.3785),"Omuta":(130.4465,33.0355),"Hikone":(136.2535,35.2690),"Niihama":(133.2990,33.9345),"Sakurai":(135.8465,34.5150),"Fuchu":(133.2370,34.5690)}
o = Image.new("RGB", (4*760, 2*760), "white"); q = o.copy()
for i, (k, (x, y)) in enumerate(P.items()):
    im = m.photo(x, y, 600, 18, 750); ImageDraw.Draw(im).text((5, 5), k, fill="red")
    (o if i < 8 else q).paste(im, ((i % 4)*760, (i % 8 // 4)*760))
o.save(m.C / "missE.png"); q.save(m.C / "missW.png")
