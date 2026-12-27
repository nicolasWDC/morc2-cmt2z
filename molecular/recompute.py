"""Recalcul des occupations du site 252 depuis les coordonnées, avec NumPy."""
import csv
import sys
import numpy as np
from explore import ROOT, read_csv


def occupancy(name, chain, ps_min, ps_max, load=np.load):
    group = "production" if name in ("WT", "RW") else "replicas"
    prefix = "molecular/" + group + "/"
    mapping = read_csv(prefix + name.rstrip("123") + "-atoms.csv")
    with load(ROOT / (prefix + name + "-site.npz"), allow_pickle=False) as data:
        if not np.array_equal(data["indices"], [int(r["index0"]) for r in mapping]):
            raise ValueError(name)
        t = data["ps"]
        if t[0] != 0 or not np.all(np.diff(t) == 7) or t[-1]+7 < ps_max:
            raise ValueError("Série incomplète ou irrégulière")
        mask = (t >= ps_min) & (t < ps_max)
        x = data["pm"][mask].astype(float) / 100
        box = data["box_nm"][mask] * 10
    at = {(int(r["residue"]), r["atom"]): x[:, i] for i, r in enumerate(mapping)
          if r["chain"] == chain}

    def delta(a, b):
        diff = a - b
        return diff - box * np.rint(diff / box)

    def norm(a):
        return np.linalg.norm(a, axis=1)

    def side(n):
        return [v for (i, k), v in at.items() if i == n and not k.startswith("H")
                and k not in ("N", "CA", "C", "O")]

    def closest(atoms):
        return np.minimum.reduce([norm(delta(a, b)) for a in side(252) for b in atoms])

    e = closest([at[540, "OE1"], at[540, "OE2"]])
    l = closest(side(503))
    donor, acceptor = at[498, "NE2"], at[252, "O"]
    angles = []
    for h in (at[498, "HE21"], at[498, "HE22"]):
        u, v = delta(donor, h), delta(acceptor, h)
        cos = (u*v).sum(axis=1) / (norm(u)*norm(v))
        angles.append(np.degrees(np.arccos(np.clip(cos, -1, 1))))
    q = (norm(delta(donor, acceptor)) <= 3.5) & (np.maximum(*angles) >= 150)
    return [int(mask.sum()), *[100*float(b.mean()) for b in (e < 3.5, l < 4.5, q)]]


def run(load=np.load):
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["run", "chain", "begin_ps", "end_ps", "frames", "E", "L", "Q"])
    for group in ("production", "replicas"):
        ref = read_csv(f"molecular/{group}/contacts.csv")
        for r in ref:
            if group == "production":
                if float(r["start"]) != 65 or float(r["stop"]) != 100:
                    continue
                name, begin, end = r["variant"], 65000, 100000
            else:
                if r["window"] != "common":
                    continue
                name, begin, end = r["rep"], 2100, 20500
            result = occupancy(name, r["chain"], begin, end, load)
            if not np.allclose(result[1:], [float(r[k]) for k in "ELQ"], atol=1e-5, rtol=0):
                raise ValueError((name, r["chain"], result))
            writer.writerow([name, r["chain"], begin, end, *result])


if __name__ == "__main__":
    run()
