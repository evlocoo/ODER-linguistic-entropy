"""Explicit analytic profiles and acquisition/retention constructions."""
import numpy as np
from scipy.special import expit

def logcosh(x):
    return np.logaddexp(x,-np.asarray(x))-np.log(2.)

def kinetic(t,gamma=1.,c=1.):
    t=np.asarray(t,float)
    if gamma<=0 or c<=0 or np.any(~np.isfinite(t)) or np.any(t<0):
        raise ValueError('Positive rates and finite nonnegative times required.')
    logQ=-gamma/c*logcosh(c*t); Q=np.exp(logQ); h=np.tanh(c*t)
    return -np.expm1(logQ),gamma*h*Q,gamma*h,Q

def delay_density(t,gamma=1.,c=1.,beta=None):
    beta=gamma if beta is None else beta
    if beta<=0:raise ValueError('Positive exponential rate required.')
    _,_,_,Q=kinetic(t,gamma,c); h=np.tanh(c*np.asarray(t))
    return gamma*Q*(h*(1-gamma/beta*h)+c/beta*(1-h*h))

def cue_final(start,a,b,width,deadline):
    if a<=0 or b<0 or width<=0 or start<0 or start+width>deadline:
        raise ValueError('Cue must fit the acquisition window.')
    return a/(a+b)*(-np.expm1(-(a+b)*width))*np.exp(-b*(deadline-start-width))

def two_preparation_rates(pA,pB,dpA,dpB):
    pA,pB,dpA,dpB=map(lambda x:np.asarray(x,float),(pA,pB,dpA,dpB))
    if any(np.any(~np.isfinite(x)) for x in (pA,pB,dpA,dpB)) or np.any(pA==pB):
        raise ValueError('Finite separated preparation trajectories required.')
    s=-(dpA-dpB)/(pA-pB); a=dpB+s*pB; b=s-a
    return a,b,(s>=-1e-12)&(a>=-1e-12)&(b>=-1e-12)

def pick_exact():
    """Return only the manuscript's fixed three-node rational Pick example.

    This no-argument function is not a checker for arbitrary interpolation data.
    """
    import sympy as sp
    x=list(map(sp.Rational,['-1/2','0','1/2']))
    g=list(map(sp.Rational,['-9/20','0','1/10']))
    P=sp.Matrix([[(1-u*v)/(1-a*b) for b,v in zip(x,g)] for a,u in zip(x,g)])
    return P, [P.extract(pair,pair).det() for pair in ([0,1],[0,2],[1,2])],P.det()
