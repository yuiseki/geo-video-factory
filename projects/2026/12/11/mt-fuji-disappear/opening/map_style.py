"""Map typography and colours for the video. Coordinates come from make_maps."""
CSS = """<!doctype html><html lang="ja"><head><meta charset="utf-8"><style>
* { box-sizing: border-box; margin: 0; padding: 0; }
body { width: 1280px; height: 720px; overflow: hidden; position: relative; background: #fff;
  font-family: "Noto Sans CJK JP", sans-serif; color: #16161d; }
.abs { position: absolute; }
.h { position: absolute; font-weight: 900; line-height: 1.08; letter-spacing: -0.02em; }
.ward { position: absolute; transform: translate(-50%, -50%); font-weight: 900; color: #414148; white-space: nowrap;
  text-shadow: 0 0 4px #fff, 0 0 4px #fff, 0 0 8px #fff, 0 0 8px #fff; }
.st { position: absolute; transform: translate(-6px, -50%); font-weight: 700; color: #16161d; white-space: nowrap;
  text-shadow: 0 0 3px #fff, 0 0 3px #fff, 0 0 6px #fff; }
.st::before { content: ""; display: inline-block; width: 10px; height: 10px; border-radius: 50%; background: #16161d;
  border: 2px solid #fff; margin-right: 6px; vertical-align: middle; }
.eye { position: absolute; width: 26px; height: 26px; border-radius: 50%; background: #ffee54; border: 5px solid #16161d;
  transform: translate(-50%, -50%); }
.slope { position: absolute; width: 14px; height: 14px; border-radius: 50%; background: #fff6c8;
  border: 3px solid rgba(22, 22, 29, 0.7); transform: translate(-50%, -50%); }
.kick { position: absolute; font-weight: 900; padding: 4px 16px; border-radius: 6px; }
.credit { position: absolute; font-size: 13px; color: #fff; background: rgba(22,22,29,0.72); padding: 2px 8px;
  border-radius: 4px; }
.leg { position: absolute; font-weight: 900; font-size: 30px; padding: 4px 12px; background: rgba(255,255,255,0.9);
  border-radius: 6px; }
.sw { display: inline-block; width: 30px; height: 26px; border-radius: 4px; vertical-align: -3px; margin-right: 10px; }
.tag { position: absolute; font-size: 16px; font-weight: 700; color: #fff; background: rgba(22,22,29,0.7);
  padding: 1px 8px; border-radius: 4px; }
.abs path { fill: #16161d; }
</style></head><body>
"""
