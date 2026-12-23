"""保存した HTML を、文字だけにして標準出力へ出す。使い方: python3 -I html_text.py <ファイル>..."""
import re, html, sys
for p in sys.argv[1:]:
    b = open(p, "rb").read()
    head = b[:3000].lower()
    encs = ["cp932", "utf-8"] if (b"shift_jis" in head or b"x-sjis" in head) else ["utf-8", "cp932", "euc-jp"]
    for e in encs:
        try:
            t = b.decode(e); break
        except UnicodeDecodeError:
            t = b.decode(e, "replace")
    t = re.sub(r"(?is)<(script|style).*?</\1>", "", t)
    t = re.sub(r"(?i)<(br|/p|/tr|/div|/li|/h\d)[^>]*>", "\n", t)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    print("=====", p.split("/")[-1]); print(re.sub(r"\s*\n\s*", "\n", re.sub(r"[ \t　]+", " ", t)))
