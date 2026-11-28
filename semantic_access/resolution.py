"""Finite-resolution constructions and the revised weighted certificate."""
import numpy as np
from scipy.special import expit

def horizon_constants(L):
    if not np.isfinite(L) or L<=0 or L>700: raise ValueError('Use 0 < L <= 700.')
    return L*L+2.25*((L-1)*np.exp(L)+1), L*(2+2.25*np.exp(L))

def vanishing_gaps(epsilon,times):
    """Exact depth and rate differences via log factors; avoids subtracting depths.

    Accepts positive representable epsilon. log(rho) is formed without 2*epsilon
    to preserve subnormal priors. Derivatives are analytic, not finite differences.
    """
    if not np.isfinite(epsilon) or not 0<epsilon<1: raise ValueError('0 < epsilon < 1 required.')
    t=np.asarray(times,float)
    if np.any(~np.isfinite(t)) or np.any(t<0): raise ValueError('Finite nonnegative times required.')
    u=np.exp(-t); lr=np.log(2.)+np.log(epsilon)-np.log1p(-epsilon)
    la=-2*t-np.log1p(u); lb=t-np.log1p(u)
    wa=expit(lr+la); wb=expit(lr+lb)
    H=np.logaddexp(0,lr+lb)-np.logaddexp(0,lr+la)
    da=-2+u/(1+u); db=1+u/(1+u); dd=-u/(1+u)**2
    Hp=wb*db-wa*da
    Hpp=wb*((1-wb)*db*db+dd)-wa*((1-wa)*da*da+dd)
    return t*Hp-H,t*Hpp

def cluster_bounds(epsilon,kappa,L,W,tau,coarse_gap):
    if not np.all(np.isfinite([epsilon,kappa,L,W,tau,coarse_gap])): raise ValueError('Finite parameters required.')
    if min(epsilon,L,W,tau)<0 or kappa<=0: raise ValueError('Invalid cluster domain.')
    return dict(depth=epsilon*kappa**2*L**2*W,
                rate=epsilon*kappa**2*L*(2*W+kappa*L*W**2),
                target_lower=max(0.,coarse_gap-epsilon*kappa*tau))

def certificate(costs,alpha,L,h,eD,kappa=1.):
    if not np.all(np.isfinite([alpha,L,h,eD,kappa])): raise ValueError('Finite parameters required.')
    c=np.asarray(costs,float)
    if c.ndim!=1 or len(c)<2 or np.any(~np.isfinite(c)) or np.any(np.diff(c)<=0):
        raise ValueError('Strictly increasing finite costs required.')
    K=len(c); c=c-c[0]; W=c[-1]; delta=np.min(np.diff(c)); T0=(K-1)*h
    if not 0<alpha<=1/K or h<=0 or L<T0 or eD<0 or kappa<=0:
        raise ValueError('Mass floor, horizon, spacing, error, or clock invalid.')
    E=np.exp(-kappa*np.arange(K)[:,None]*h*c)
    CE=float(np.linalg.norm(np.linalg.inv(E),ord=np.inf))
    BL=kappa*W*(1-alpha)/alpha*np.exp(-kappa*delta*L)
    raw=CE/alpha*(eD+T0*BL)
    return dict(E=E,CE=CE,BL=BL,raw=raw,bound=min(1.,raw),
                separation_CE=(2*np.exp(kappa*h*W)/(kappa*h*delta))**(K-1))
