NAMES = ("VL", "L", "M", "H")
BUDGET = {"VL": (80, 350), "L": (350, 1100), "M": (1100, 3800), "H": (3800, 14000)}


class LOD:
    def __init__(self, name):
        self.name = name
        self.i = NAMES.index(name)
        self.seg = (8, 12, 20, 32)[self.i]     # main circles
        self.k = (1, 2, 3, 5)[self.i]          # rounded-rect corner segments
        self.bs = (0, 1, 1, 2)[self.i]         # bevel segments
        self.sides = (4, 5, 6, 10)[self.i]     # tube sides

    def __call__(self, vl, l, m, h):
        return (vl, l, m, h)[self.i]
