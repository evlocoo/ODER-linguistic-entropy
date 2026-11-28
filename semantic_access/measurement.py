"""Conditional observation budgets and completion-response feasible intervals."""
import numpy as np
from .gibbs import cost_levels,evaluate
from .resolution import certificate

def depth_error(eta_Y,delta_obs,eta_a,eta_b,Dmax,bmin):
    values=np.asarray([eta_Y,delta_obs,eta_a,eta_b,Dmax,bmin],float)
    if not np.all(np.isfinite(values)) or np.any(values[:-1]<0) or bmin<=0:
        raise ValueError('Finite nonnegative budgets and a positive slope floor required.')
    return (eta_Y+delta_obs+eta_a+eta_b*Dmax)/bmin

def reconstruct_depth(Y,ahat,bhat,bmin):
    Y=np.asarray(Y,float)
    if not np.all(np.isfinite(Y)) or not np.all(np.isfinite([ahat,bhat,bmin])) or not bhat>=bmin>0:
        raise ValueError('Finite curve and calibration with bhat >= bmin > 0 required.')
    return (Y-ahat)/bhat

def completion_interval(p_range,g_range,lapse=0.):
    """Sharp interval for fixed lapse and nonnegative discrimination.

    Return None for an empty feasible family. Zero discrimination is handled
    without division. The current examples use fixed zero lapse or fixed g=.8.
    """
    pl,pu=map(float,p_range);gl,gu=map(float,g_range);ell=float(lapse)
    if not np.all(np.isfinite([pl,pu,gl,gu,ell])) or not 0<=pl<=pu<=1 or not 0<=gl<=gu<=1 or not 0<=ell<=1 or gu>1-ell+1e-14:
        raise ValueError('Ordered probability ranges and nonnegative discrimination required.')
    ceiling=1-ell
    if pl>ceiling+1e-14 or pu<gl-1e-14:return None
    if abs(gl-ceiling)<1e-14:
        return (0.,1.) if pl-1e-14<=ceiling<=pu+1e-14 else None
    lowp=max(pl,gl);highp=min(pu,ceiling)
    if lowp<=gu:lower=0.
    else:lower=(lowp-gu)/(ceiling-gu)
    upper=(highp-gl)/(ceiling-gl)
    return max(0.,lower),min(1.,upper)

def eligible_certificate(costs,target,alpha,L,h,eD,kappa=1.):
    c=np.asarray(costs,float);mask=np.asarray(target)
    if c.ndim!=1 or mask.shape!=c.shape or not np.all(np.isfinite(c)) or not np.all(np.isin(mask,[0,1])):
        raise ValueError('Finite costs and a matching Boolean target required.')
    groups=cost_levels(c,mask.astype(bool))
    if any(g['mixed'] for g in groups):raise ValueError('Mixed cost levels require semantic calibration, not this certificate.')
    return certificate(sorted(set(c)),alpha,L,h,eD,kappa)

def fitted_certificate(costs,target,true_masses,fitted_masses,times,reported_depth,eta_D,alpha,L,h):
    """Check supplied masses and sampled fit; return a conditional certificate.

    A sampled fit alone is explicitly not a continuous-history certificate.
    Callers must independently justify the interval fit before using the bound.
    """
    for m in (true_masses,fitted_masses):
        if np.any(np.asarray(m)<alpha):raise ValueError('Both level-mass vectors must meet the floor.')
        evaluate(m,costs,target,times)
    if not np.isfinite(eta_D) or eta_D<0:raise ValueError('Finite nonnegative depth tolerance required.')
    fitted=evaluate(fitted_masses,costs,target,times)['depth']
    residual=float(np.max(abs(fitted-np.asarray(reported_depth))))
    if residual>eta_D+1e-14:raise ValueError('The supplied fit exceeds the depth tolerance.')
    result=eligible_certificate(costs,target,alpha,L,h,2*eta_D)
    result['sampled_fit_residual']=residual
    return result
