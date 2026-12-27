"""Contrôles légers hors ligne. Le contrôle intégral se lance avec explore.py verify."""
import unittest
from collections import Counter, defaultdict
from molecular.explore import catalog, read_csv, shared, verify


class MolecularTests(unittest.TestCase):
    def test_inventory(self):
        rows = catalog()
        paths = {r["path"] for r in rows}
        self.assertGreaterEqual(len(paths), 848)
        for r in rows:
            self.assertRegex(r["sha256"], r"^[0-9a-f]{64}$")
            self.assertGreater(int(r["bytes"]), 0)
        required = {"molecular/replicas/common_blocks.csv", "molecular/replicas/continuite.csv",
                    "molecular/production/contacts.csv", "molecular/controls/conditions.csv"}
        self.assertTrue(required <= paths)
        verify([r for r in rows if r["path"] in required or r["path"].endswith("/segments.csv")])

    def test_site(self):
        rows = read_csv("molecular/replicas/continuite.csv")
        self.assertEqual(len(rows), 9)
        self.assertEqual({r["rep"] for r in rows if r["complete"] == "True"}, {"WT1", "A2"})
        for r in rows:
            self.assertEqual(int(r["last_ps"]), (int(r["frames"]) - 1)*7)
        data = {(r["orientation"], r["role"], r["contact"]): float(r["median"]) for r in shared()}
        self.assertEqual(len(data), 18)
        for chain, wt, w in [("A", 5.05896, 85.35565), ("B", 33.51084, 92.50666)]:
            self.assertAlmostEqual(data[chain, "WT", "L"], wt)
            self.assertAlmostEqual(data[chain, "W252", "L"], w)
        contacts = read_csv("molecular/controls/conditions.csv")
        self.assertEqual(len({r["name"] for r in contacts if r["complete"] == "True"}), 38)

    def test_durations(self):
        for campaign, expected in {
            "repT582": {11000: 12}, "T582": {11000: 3, 11500: 3},
            "S725-S730": {3000: 36}, "six": {4000: 24},
            "paired_OXCL": {3500: 7, 4000: 8, 20000: 16},
            "TLCL": {20000: 24}, "TLCL50": {50000: 16}, "E2mem": {25000: 4},
        }.items():
            jobs = defaultdict(list)
            for r in read_csv(f"molecular/archive/{campaign}/segments.csv"):
                if r["mode"] == "free":
                    jobs[r["job"]].append((float(r["start"]), float(r["ps"])))
            for segments in jobs.values():
                previous = 100 if campaign == "E2mem" else 0
                for start, end in sorted(segments):
                    self.assertEqual(start, previous, campaign)
                    self.assertGreater(end, start)
                    previous = end
            self.assertEqual(Counter(max(parts)[1] for parts in jobs.values()), expected, campaign)

    def test_we_weights(self):
        rows = read_csv("molecular/archive/WE/segments.csv")
        for genotype in ("WT", "RW"):
            for arm in ("we", "direct"):
                for cycle in range(8):
                    r = [x for x in rows if x["variant"] == genotype and x["arm"] == arm
                         and int(x["cycle"]) == cycle]
                    self.assertEqual(len(r), 4)
                    self.assertAlmostEqual(sum(float(x["weight"]) for x in r), 1.0)
