"""全行の読みと長さ (秒) を出す。5 秒の枠に入らない行には印が付く。"""

from narrator import readings
from voices import every

if __name__ == "__main__":
    readings([(s.split("/")[1], i, r[0]) for s, (_, rows) in every.items() for i, r in enumerate(rows)])
