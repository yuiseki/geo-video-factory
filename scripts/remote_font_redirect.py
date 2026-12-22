"""Linux の Noto CJK のパスを、venv に置いた同じフォントファイルへ読み替える。

プロジェクトの描画スクリプトは /usr/share/fonts/opentype/noto/*.ttc を直接指す。
macOS ではそこに書けず、代替のヒラギノに黙って落ちて字形が変わるので、
描画用の venv の中だけでパスを読み替える。

また、母艦 (LANG=ja_JP.UTF-8) では HarfBuzz の既定の言語が日本語になるが、
macOS の Pillow はロケールを見ないので、欧文の詰め (space と数字の間など) が
ずれて文字の位置が変わる。言語の指定が無い呼び出しには日本語を渡す。

remote_render_setup.sh が
venv の site-packages に入れ、.pth から読み込ませる。
"""

import builtins
import io
import os
import sys

_SRC = "/usr/share/fonts/opentype/noto/"
_DST = os.path.join(sys.prefix, "share", "linux-fonts", "noto", "")


def _map(path):
    if isinstance(path, (str, os.PathLike)):
        text = os.fspath(path)
        if isinstance(text, str) and text.startswith(_SRC):
            return _DST + text[len(_SRC):]
    return path


def _install():
    if not os.path.isdir(_DST):
        return

    real_stat, real_open = os.stat, io.open

    def stat(path, *args, **kwargs):
        return real_stat(_map(path), *args, **kwargs)

    def open_(file, *args, **kwargs):
        return real_open(_map(file), *args, **kwargs)

    for supported in (os.supports_dir_fd, os.supports_fd, os.supports_follow_symlinks):
        if real_stat in supported:
            supported.add(stat)
    os.stat = stat
    io.open = builtins.open = open_

    try:
        from PIL import ImageFont
    except ImportError:
        return
    real_truetype = ImageFont.truetype

    def truetype(font=None, *args, **kwargs):
        return real_truetype(_map(font), *args, **kwargs)

    ImageFont.truetype = truetype

    for name in ("getlength", "getbbox", "getmask", "getmask2"):
        setattr(ImageFont.FreeTypeFont, name, _japanese(getattr(ImageFont.FreeTypeFont, name), ImageFont.Layout.RAQM))


def _japanese(method, raqm):
    # 4 つのメソッドはどれも (text, mode, direction, features, language, ...) の順
    def wrapper(self, text, *args, **kwargs):
        if self.layout_engine == raqm:
            if len(args) > 3:
                args = args[:3] + (args[3] or "ja",) + args[4:]
            else:
                kwargs["language"] = kwargs.get("language") or "ja"
        return method(self, text, *args, **kwargs)

    return wrapper


_install()
