"""The castles of castle-view: tenshu position, official heights, and what each is said to overlook.

Position: centroid of the OSM tenshu polygon (osm-japan-src-2026-08), checked by hand against the GSI map.
Heights: official or municipal figures gathered in research/trivia.md (tenshu = the wooden tower from the top of the
stone base to the ridge, base = the stone tenshu-dai). Where only a total is published, the split is noted.
eye_below_top: how far below the ridge the eye of a visitor at the top floor windows sits (roof of the top storey
plus the eye height inside); 5 m is a round guess for every castle, varied by +-3 m in the sensitivity run.
plateau_city: the PLATEAU city whose building model covers the town (datacatalog, 2026-12-15), None if none.
targets: (name, lon, lat, height above ground of the point seen, in metres) for the views officials name; points
within 40 km only (the far DEM ends there). Peak and island positions from OSM points (osm-japan-src-2026-08).
"""

CASTLES = {
    "himeji": dict(name="姫路城", lon=134.69402, lat=34.83933, tenshu=31.5, base=14.85, plateau_city=["姫路市"],
                   targets=[("播磨灘 (飾磨港の沖)", 134.6520, 34.7600, 0.0), ("姫路駅", 134.6910, 34.8270, 0.0)]),
    "matsumoto": dict(name="松本城", lon=137.96889, lat=36.23863, tenshu=25.0, base=4.4, plateau_city=["松本市"],
                      targets=[("常念岳", 137.7272, 36.3254, 0.0), ("美ヶ原 王ヶ頭", 138.10744, 36.22583, 0.0),
                               ("松本駅", 137.9645, 36.2310, 0.0)]),
    "matsue": dict(name="松江城", lon=133.05076, lat=35.47512, tenshu=22.4, base=7.0, plateau_city=["松江市"],
                   targets=[("宍道湖 (湖の中ほど)", 132.9700, 35.4480, 0.0), ("嫁ヶ島 (水際)", 133.0467, 35.4562, 0.0),
                            ("松江駅", 133.0626, 35.4645, 0.0)]),
    "matsuyama": dict(name="松山城", lon=132.76573, lat=33.84559, tenshu=20.0, base=0.0, plateau_city=["松山市"],
                      targets=[("瀬戸内海 (興居島)", 132.6800, 33.8800, 0.0), ("石鎚山", 133.1150, 33.7675, 0.0),
                               ("松山市駅", 132.7613, 33.8360, 0.0)]),
    "uwajima": dict(name="宇和島城", lon=132.56525, lat=33.21947, tenshu=15.8, base=0.0, plateau_city=["宇和島市"],
                    targets=[("宇和島湾 (港の沖)", 132.5450, 33.2300, 0.0), ("宇和島駅", 132.5650, 33.2250, 0.0)]),
    "inuyama": dict(name="犬山城", lon=136.93928, lat=35.38833, tenshu=19.0, base=5.3, plateau_city=None,
                    targets=[("木曽川 (犬山橋の上流)", 136.9450, 35.3900, 0.0), ("JR セントラルタワーズ", 136.8816, 35.1706, 245.0),
                             ("岐阜城天守 (金華山)", 136.78205, 35.43392, 22.6)]),
    "hikone": dict(name="彦根城", lon=136.25190, lat=35.27650, tenshu=15.5, base=5.0, plateau_city=None,
                   targets=[("琵琶湖 (松原の沖)", 136.2300, 35.2900, 0.0), ("竹生島", 136.1435, 35.4206, 0.0),
                            ("伊吹山", 136.4155, 35.4178, 0.0)]),
    "kochi": dict(name="高知城", lon=133.53151, lat=33.56079, tenshu=18.5, base=0.0, plateau_city=None,
                  targets=[("浦戸湾 (湾の中ほど)", 133.5612, 33.5200, 0.0), ("はりまや橋", 133.5426, 33.5608, 0.0)]),
    "hirosaki": dict(name="弘前城", lon=140.46366, lat=40.60794, tenshu=14.4, base=0.0, plateau_city=None,
                     targets=[("岩木山", 140.3031, 40.6556, 0.0), ("弘前駅", 140.4847, 40.5986, 0.0)]),
    "maruoka": dict(name="丸岡城", lon=136.27213, lat=36.15236, tenshu=12.6, base=6.2, plateau_city=None,
                    targets=[("白山 (御前峰)", 136.7713, 36.1550, 0.0), ("丸岡の町なか (丸岡交差点付近)", 136.2700, 36.1490, 0.0)]),
    "marugame": dict(name="丸亀城", lon=133.80011, lat=34.28628, tenshu=15.0, base=0.0, plateau_city=None,
                     targets=[("瀬戸大橋 (北備讃瀬戸大橋の塔)", 133.8100, 34.4050, 180.0), ("讃岐富士 (飯野山)", 133.8436, 34.2511, 0.0)]),
    "bitchu_matsuyama": dict(name="備中松山城", lon=133.62236, lat=34.80911, tenshu=11.0, base=0.0, plateau_city=None,
                             targets=[("高梁の町なか (備中高梁駅)", 133.6170, 34.7900, 0.0)]),
    "nagoya": dict(name="名古屋城", lon=136.89909, lat=35.18558, tenshu=36.1, base=11.9, plateau_city=["名古屋市"],
                   targets=[("JR セントラルタワーズ", 136.8816, 35.1706, 245.0), ("名古屋テレビ塔 (中部電力 MIRAI TOWER)", 136.9086, 35.1724, 90.0)]),
    "osaka": dict(name="大阪城", lon=135.52586, lat=34.68737, tenshu=39.4, base=13.3, plateau_city=["大阪市"],
                  targets=[("あべのハルカス", 135.5135, 34.6458, 300.0), ("生駒山", 135.6787, 34.6780, 0.0)]),
}
