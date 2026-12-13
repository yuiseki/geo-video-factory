import math

from ortho_ground import to_lonlat


def test_inverse_of_local_meters():
    lon0, lat0 = 139.7016, 35.6580
    lon, lat = to_lonlat(300.0, -200.0, lon0, lat0)
    kx = 111_320 * math.cos(math.radians(lat0))       # buildings.blender_geo.local_meters
    assert abs((lon - lon0) * kx - 300.0) < 1e-6
    assert abs((lat - lat0) * 110_950 + 200.0) < 1e-6
