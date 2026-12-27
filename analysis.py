"""Recalculate exploratory contrasts from public-data extracts. Python 3.10+."""
import argparse
import csv
from itertools import combinations
from math import log2, isfinite
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent
RATIO = "ARMCX1/SNPH"


def read(name):
    with (ROOT / 'data' / (name + '.csv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def percent(delta):
    return 100 * (2**delta - 1)


def diff(values):
    n = len(values) // 2
    return mean(values[n:]) - mean(values[:n])


def exact(values):
    """Two-sided test under exchangeable labels with equal group sizes."""
    n = len(values) // 2
    if n < 2 or 2*n != len(values):
        raise ValueError('Two equal groups of at least two observations required')
    d = abs(diff(values))
    scores = [2*abs(mean(x)-mean(values)) for x in combinations(values, n)]
    return sum(s >= d-1e-10 for s in scores) / len(scores)


def adjust(ps):
    result = {}
    bound = 1.0
    for rank, (g, p) in reversed(list(enumerate(sorted(ps.items(), key=lambda x:x[1]), 1))):
        bound = min(bound, p*len(ps)/rank)
        result[g] = bound
    return result


def compare(name, matrix, test=False):
    a, b = matrix["ARMCX1"], matrix["SNPH"]
    matrix = {**matrix, RATIO: [x-y for x, y in zip(a, b, strict=True)]}
    ps = {g: exact(v) for g, v in matrix.items()} if test else {}
    qs = adjust(ps)
    for gene, values in matrix.items():
        if not all(map(isfinite, values)):
            raise ValueError(gene)
        yield [name, gene, round(percent(diff(values)), 4), ps.get(gene,''), qs.get(gene,'')]


def contrasts():
    for source in ('dee2', 'recount3'):
        rows = read(source)
        for ref, first in [('WT',151), ('mock',148)]:
            keys = ['SRR5296'+str(i) for i in [*range(first,first+3),154,155,156]]
            mat = {r['gene']:[float(r[k]) for k in keys] for r in rows}
            yield from compare(source+'_RW_vs_'+ref, mat)
    for batch in ('1706','1805'):
        keys = [batch+'_ctrl',batch+'_E']
        mat = {r['gene']:[log2(float(r[k])) for k in keys] for r in read('estradiol')
               if all(r[k] and float(r[k])>=1 for k in keys)}
        yield from compare('organoid_E2_'+batch, mat)
    keys = [s+str(i) for s in ('vehicle','E2') for i in range(1,5)]
    mat = {r['gene']:[float(r[k]) for k in keys] for r in read('estradiol')
           if all(r[k] for k in keys)}
    yield from compare('striatum_E2', mat, True)
    for t in ('2wk','6wk'):
        rows = read('p25_'+t)
        sf = next(r for r in rows if r['gene']=='size_factor')
        keys = sorted(k for k in sf if k.startswith('CK'))
        assert len(keys)==6 and all(k.startswith('CK_') for k in keys[:3])
        mat = {r['gene']:[log2(float(r[k])/float(sf[k])+.5) for k in keys]
               for r in rows if r['gene']!='size_factor' and
               all(r[k] for k in keys) and sum(float(r[k]) for k in keys)>=10}
        yield from compare('CKp25_'+t, mat, True)


def movement():
    data = read('motility')
    base = {r['cell']:r for r in data if r['treatment']=='DMSO'}
    for r in data:
        if r['treatment']=='DMSO':
            continue
        control = base[r['cell']]
        speed = float(r['velocity']) / float(control['velocity'])
        delta = float(r['mobile_pct']) - float(control['mobile_pct'])
        yield [r['cell'],r['treatment'],round(100*(speed-1),3),round(delta,3)]


def write(folder, name, columns, rows):
    with (folder / (name+'.csv')).open('w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(columns.split())
        writer.writerows(rows)


def run(folder):
    from transport import scenarios
    folder.mkdir(parents=True, exist_ok=True)
    write(folder,'contrasts','contrast gene percent p_exact q_panel',contrasts())
    write(folder,'mobility','line treatment speed_change_pct moving_change_points',movement())
    write(folder,'transport','length_m scenario reserve_change_pct return_time_change_pct',scenarios())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=ROOT/'results')
    run(parser.parse_args().out)
