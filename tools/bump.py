# python3 tools/bump.py : 版の番号を1つ上げる(sw.js の CACHE と index.html の APP_V を同じ番号にする)。アプリを直したら、コミットの前に実行する。
import os, re
D = os.path.dirname(os.path.abspath(__file__)) + "/../"
sw = open(D + "sw.js", encoding="utf-8").read()
ix = open(D + "index.html", encoding="utf-8").read()
name, n = re.search(r'const CACHE = "([a-z-]+)-(\d+)"', sw).groups()
v = f"{name}-{int(n) + 1}"
sw, a = re.subn(r'const CACHE = "[a-z-]+-\d+"', f'const CACHE = "{v}"', sw, count=1)
ix, b = re.subn(r'window\.APP_V="[a-z-]+-\d+"', f'window.APP_V="{v}"', ix, count=1)
assert a == 1 and b == 1, "sw.js の CACHE か index.html の APP_V が見つからない"
open(D + "sw.js", "w", encoding="utf-8").write(sw)
open(D + "index.html", "w", encoding="utf-8").write(ix)
print(v)
