"""Lecture hors ligne du catalogue et contrôle des fichiers publiés."""
import argparse
import csv
import hashlib
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]


def read_csv(path):
    with (ROOT / path).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def catalog():
    rows = read_csv("molecular/catalog.csv")
    seen = set()
    for r in rows:
        path = r["path"]
        if path in seen or not path.startswith("molecular/") or ".." in Path(path).parts:
            raise ValueError(path)
        seen.add(path)
    return rows


def verify(rows):
    for r in rows:
        f = ROOT / r["path"]
        digest = hashlib.sha256()
        with f.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
        if f.stat().st_size != int(r["bytes"]) or digest.hexdigest() != r["sha256"]:
            raise ValueError(f"Empreinte ou taille incorrecte pour {f}")


def shared():
    for r in read_csv("molecular/replicas/common_blocks.csv"):
        if r["window"] == "shared" and r["contact"] in ("L", "Q", "E"):
            values = [float(r[key]) for key in ("r1", "r2", "r3")]
            if abs(median(values) - float(r["median"])) > 1e-4:
                raise ValueError(r)
            yield r


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["list", "verify", "contacts"])
    parser.add_argument("pattern", nargs="?", default="")
    args = parser.parse_args()
    if args.action == "contacts":
        print("Fenêtre commune [2,1 – 20,5[ ns, occupations en %")
        print("orientation rôle chaîne contact   rép.1  rép.2  rép.3  médiane")
        for r in shared():
            print(r["orientation"], r["role"], r["chain"], r["contact"],
                  *(f"{float(r[k]):.2f}" for k in ("r1", "r2", "r3", "median")))
        return
    rows = [r for r in catalog() if args.pattern.casefold() in r["path"].casefold()]
    if not rows:
        parser.error("aucun fichier correspondant")
    if args.action == "verify":
        verify(rows)
        print(f"{len(rows)} fichiers vérifiés")
    else:
        for r in rows:
            print(r["path"], r["kind"], r["bytes"], sep="\t")


if __name__ == "__main__":
    main()
