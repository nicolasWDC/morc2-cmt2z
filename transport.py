"""Illustrative renewal model. See docs/methods.md for definitions and assumptions."""
from math import exp, isfinite


def cycle(length=.5, nf=1., restart=1., dephos=0., forward=1., backward=1.,
          capture=.35, damage=1., tip_days=2.):
    positive = (length,nf,restart,forward,backward,damage,tip_days)
    if not all(x>0 and isfinite(x) for x in positive) or not (
            0<=capture<=1 and 0<=dephos<=1):
        raise ValueError('Invalid transport parameters')
    base = .5 * .0864  # 0.5 micrometre per second in metres per day
    def pause(binding):
        return (1-capture+capture*nf*(1+dephos*(binding-1)))/restart
    va = base*forward/(1+2*pause(6.3/5.3))
    vr = base*backward/(1+pause(5.4))
    hazard = damage/30
    travel = length/va
    arrived = exp(-hazard*travel)
    tip = arrived/(hazard+1/tip_days)
    healthy = (1-arrived)/hazard + tip
    distal = (exp(-.9*hazard*travel)-arrived)/hazard + tip
    refreshed = tip/tip_days
    distance = (1-arrived)*va/hazard
    damaged_return = (distance-refreshed*length)/vr + (1-refreshed)*.5/restart
    normal_return = refreshed*length*2/(base*backward)
    total = healthy + damaged_return + normal_return + 1
    return distal/total, .5/restart + length/vr


def scenarios():
    pair = dict(nf=.70,restart=.72)
    combined = dict(**pair,dephos=1.)
    variants = {'reference':{}, 'NF_only':dict(nf=.70), 'restart_only':dict(restart=.72),
                'pair':pair, 'combined':combined, 'more_damage':dict(**combined,damage=1.5),
                'faster_out':dict(**combined,forward=1.25),
                'faster_both':dict(**combined,forward=1.25,backward=1.25),
                'longer_tip':dict(**combined,tip_days=3.),
                'less_damage':dict(**combined,damage=.75)}
    for length in (.1,.5,1.):
        ref = cycle(length)
        for name, kw in variants.items():
            current = cycle(length,**kw)
            yield [length,name,*[round(100*(x/y-1),3) for x,y in zip(current,ref)]]
