import sys
PATH = "build_venue_types.py"
src = open(PATH, encoding="utf-8", newline="").read()
crlf = "\r\n" in src
src = src.replace("\r\n", "\n")
old = """            if not (a_ok or n_ok or close):
                continue
"""
new = """            if not (a_ok or n_ok or close):
                continue
            if f['cat'] == 'e' and not n_ok:
                continue      # entertainment needs a NAME match: a shared address is usually a co-tenant (restaurant in the same building)
"""
if src.count(old) != 1: sys.exit("ABORT: anchor not found once")
src = src.replace(old, new)
if crlf: src = src.replace("\n", "\r\n")
open(PATH, "w", encoding="utf-8", newline="").write(src)
print("Patched " + PATH)
