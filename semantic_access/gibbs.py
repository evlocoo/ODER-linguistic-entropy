"""Gibbs probabilities, depth, and target-specific calibration.

Model time is nonnegative; costs may have any common origin. Natural logs.
"""
import numpy as np
from scipy.special import logsumexp

PA = np.array([.2,.3,.1,.1,.3])
PB = np.array([.2,.1,.3,.3,.1])
COST = np.array([0.,1.,1.,2.,2.])
TARGET = np.array([True,True,False,True,False])

def evaluate(p, costs, target, times, kappa=1.):
    p,c = np.asarray(p,float),np.asarray(costs,float)
    target = np.asarray(target,bool)
    t = np.atleast_1d(np.asarray(times,float))
    if p.ndim!=1 or c.shape!=p.shape or target.shape!=p.shape or t.ndim!=1:
        raise ValueError('One-dimensional priors, costs, target mask, and times required.')
    if not all(np.all(np.isfinite(x)) for x in (p,c,t)) or not np.isfinite(kappa):
        raise ValueError('Inputs must be finite.')
    if np.any(p<=0) or not np.isclose(p.sum(),1,atol=1e-12,rtol=0) or kappa<=0 or np.any(t<0):
        raise ValueError('Positive normalized prior, positive clock, nonnegative times required.')
    c=c-c.min()
    logw=np.log(p)[None,:]-kappa*t[:,None]*c
    logz=logsumexp(logw,axis=1)
    logP=logw-logz[:,None]
    P=np.exp(logP)
    mean=P@c
    variance=np.sum(P*(c[None,:]-mean[:,None])**2,axis=1)
    q=P[:,target].sum(axis=1)
    return dict(probabilities=P, log_partition=logz,
                depth=np.sum(P*(logP-np.log(p)),axis=1),
                rate=kappa**2*t*variance,target=q,
                target_rate=kappa*(q*mean-P[:,target]@c[target]))

def cost_levels(costs, target):
    c=np.asarray(costs,float); target=np.asarray(target,bool)
    return [dict(cost=float(x),indices=np.flatnonzero(c==x).tolist(),
                 mixed=bool(np.any(target[c==x]) and not np.all(target[c==x])),
                 target_level=bool(np.all(target[c==x]))) for x in np.unique(c)]

def calibration_matrix(costs, masses, mixed, times, kappa=1.):
    c=np.asarray(costs,float); m=np.asarray(masses,float); t=np.asarray(times,float)
    evaluate(m,c,np.ones(len(c),bool),t,kappa)
    c=c-c.min()
    logs=-kappa*t[:,None]*c
    logz=logsumexp(logs+np.log(m),axis=1)
    return np.exp(logs[:,mixed]-logz[:,None])

def invert_calibration(costs,masses,mixed,times,observations,pure_allocations,kappa=1.):
    A=calibration_matrix(costs,masses,mixed,times,kappa)
    if A.shape[0]!=A.shape[1] or len(np.unique(times))!=len(times):
        raise ValueError('Use one distinct time per unresolved allocation.')
    all_A=calibration_matrix(costs,masses,np.arange(len(costs)),times,kappa)
    q=np.asarray(observations,float)
    if not np.all(np.isfinite(q)) or np.any((q<0)|(q>1)):
        raise ValueError('Finite probabilities required.')
    a=np.linalg.solve(A,q-all_A@np.asarray(pure_allocations,float))
    return a,A

def recover_synthetic_target(costs,prior,target,times,evaluation_times,kappa=1.):
    """Recover target allocations from exact synthetic probability observations.

    Candidate-level inputs supply known level masses. One distinct observation
    time per mixed level is required. This demonstrates exact-mass calibration;
    it does not estimate unknown masses or fit an empirical response model.
    Returns the grouped inputs, sampling matrix, allocations and two trajectories.
    """
    c,p=np.asarray(costs,float),np.asarray(prior,float)
    mask=np.asarray(target)
    if mask.shape!=p.shape or not np.all(np.isin(mask,[0,1])):
        raise ValueError('A matching Boolean target is required.')
    mask=mask.astype(bool)
    observations=evaluate(p,c,mask,times,kappa)['target']
    direct=evaluate(p,c,mask,evaluation_times,kappa)['target']
    groups=cost_levels(c,mask)
    levels=np.array([g['cost'] for g in groups])
    masses=np.array([p[g['indices']].sum() for g in groups])
    mixed=np.array([i for i,g in enumerate(groups) if g['mixed']],dtype=int)
    pure=np.array([m if g['target_level'] else 0. for m,g in zip(masses,groups)])
    allocations=pure.copy()
    if len(mixed):
        recovered,matrix=invert_calibration(levels,masses,mixed,times,observations,pure,kappa)
        if np.any(recovered < -1e-11) or np.any(recovered-masses[mixed]>1e-11):
            raise ValueError('Recovered allocations violate level-mass feasibility.')
        allocations[mixed]=recovered
    else:matrix=np.empty((len(times),0))
    weights=calibration_matrix(levels,masses,np.arange(len(levels)),evaluation_times,kappa)
    supplied=np.array([np.sum(p[g['indices']]*mask[g['indices']]) for g in groups])
    return dict(groups=groups,costs=levels,masses=masses,mixed=mixed,
                observations=observations,sampling_matrix=matrix,
                allocations=allocations,supplied_allocations=supplied,
                reconstructed=weights@allocations,direct=direct)

def sensitivity(t,m=(.2,.4,.4),kc=1.):
    if kc<=0 or np.any(np.asarray(t)<=0): raise ValueError('Positive time and clock required.')
    u=np.exp(-kc*np.asarray(t))
    return u*(-np.expm1(-kc*np.asarray(t)))/(m[0]+m[1]*u+m[2]*u*u)

def optimal_time(m0,kc=1.,eta=1.,eta0=0.,horizon=np.inf):
    if not np.all(np.isfinite([m0,kc,eta,eta0])) or np.isnan(horizon):
        raise ValueError('Finite parameters and a positive horizon required.')
    if not 0<m0<1 or kc<=0 or eta<0 or eta0<0 or horizon<=0:
        raise ValueError('Invalid timing domain.')
    if eta==0: return horizon if eta0>0 else min(1./kc,horizon)
    return min(np.log1p(np.sqrt((1+eta0/eta)/m0))/kc,horizon)

def uncertain_bound(t,eta,eta0,m=(.2,.4,.4),kc=1.):
    if eta<0 or eta0<0: raise ValueError('Errors must be nonnegative.')
    u=np.exp(-kc*np.asarray(t))
    return eta/sensitivity(t,m,kc)+eta0*u/(-np.expm1(-kc*np.asarray(t)))
