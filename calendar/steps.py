"""Which lines of the Royal Green programme PDFs each calendar step points to.
(crop, page, [(first_line, last_line), ...]) using pdftotext -bbox-layout line numbers."""
P1, P2 = 1, 2
STEPS = {
  # wheat
  "wheatfert-irr2": ("wheat", P1, [(19, 22)]), "wheatfert-water-remind": ("wheat", P1, [(19, 22)]),
  "win-wheat-water1": ("wheat", P1, [(19, 22)]), "wheatfert-irr3": ("wheat", P1, [(23, 25)]),
  "wheatfert-novaq-start": ("wheat", P2, [(1, 2)]), "wheatfert-cab": ("wheat", P2, [(3, 3)]),
  "wheatfert-micro": ("wheat", P2, [(4, 4)]), "wheatfert-heading": ("wheat", P2, [(5, 6)]),
  "wheatfert-novaq70": ("wheat", P2, [(7, 9)]), "wheatfert-novaq80": ("wheat", P2, [(7, 8), (10, 10)]),
  "wheatfert-novaq90": ("wheat", P2, [(7, 8), (11, 11)]),
  # potato
  "potfert-d2": ("potato", P1, [(9, 11)]), "potirr-remind": ("potato", P1, [(9, 11)]),
  "win-pot-water1-towers": ("potato", P1, [(9, 11)]), "win-pot-water1-building": ("potato", P1, [(9, 11)]),
  "potfert-d3": ("potato", P1, [(12, 16)]), "potfert-d4": ("potato", P1, [(17, 19)]),
  "potfert-d5": ("potato", P1, [(20, 23)]), "potfert-w5": ("potato", P1, [(24, 25)]),
  "potfert-rg-buy": ("potato", P1, [(2, 25)]),
  "potfert-f90": ("potato", P2, [(2, 3)]), "potfert-f45": ("potato", P2, [(4, 5)]),
  "potfert-f55": ("potato", P2, [(6, 7)]), "potfert-f65": ("potato", P2, [(8, 9)]),
  "potfert-f70": ("potato", P2, [(10, 11)]), "potfert-f90d": ("potato", P2, [(12, 13)]),
  "potfert-f100": ("potato", P2, [(12, 13)]), "potfert-fboron": ("potato", P2, [(14, 15)]),
}
def lookup(uid):
    if uid in STEPS: return STEPS[uid]
    if uid.startswith(("clovfert-q", "clovfert2-q")): return ("clover", P2, [(1, 10)])
    if uid.startswith(("clovfert-c", "clovfert2-c")): return ("clover", P1, [(18, 20)])
    return None
