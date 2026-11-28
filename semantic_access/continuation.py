"""Exact finite source search and a separate adaptive posterior recursion."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import comb, log2

def coverage(sizes,budget):
    if not sizes or any(type(n)!=int or n<=0 for n in sizes) or type(budget)!=int or budget<0:
        raise ValueError('Positive integer fibers and nonnegative integer budget required.')
    return F(sum(min(budget,n) for n in sizes),sum(sizes))

def entropy(sizes):
    n=sum(sizes)
    return -sum(x/n*log2(x/n) for x in sizes)

def binary_error(budget,accuracy=F(3,4)):
    if not isinstance(budget,int) or budget<0 or not F(1,2)<=accuracy<=1:
        raise ValueError('Invalid binary experiment.')
    error=1-accuracy
    return sum((F(comb(budget,k))*error**k*accuracy**(budget-k)*(F(1,2) if 2*k==budget else 1)
                for k in range((budget+1)//2,budget+1)),F(0))

def experiment_error(budget,accuracy=F(3,4),prior=F(1,2)):
    """Enumerate evidence strings and sum smaller joint probabilities."""
    total=F(0)
    for ys in product((0,1),repeat=budget):
        w0=1-prior; w1=prior
        for y in ys:
            w0*=accuracy if y==0 else 1-accuracy
            w1*=accuracy if y==1 else 1-accuracy
        total+=min(w0,w1)
    return total

def adaptive_error(possible,total,budget,accuracy=F(3,4),prior=F(1,2)):
    """Bellman search with separate possible-route, known-wrong, stop actions.

    Distinct misses are iid clues; repeating a probe is dominated by stopping
    or a new probe. Cache state includes posterior and numbers of each route.
    No use is made of the closed-form coverage factor.
    """
    if not 1<=possible<=total or not 0<=budget<=total or not 0<=prior<=1:
        raise ValueError('Invalid route/prior/budget domain.')
    if not F(1,2)<=accuracy<=1: raise ValueError('Clue accuracy outside [1/2,1].')
    @lru_cache(None)
    def V(n,out,b,p):
        risk=min(p,1-p)
        if b==0:return risk
        def after(nn,oo):
            ans=F(0)
            for y in (0,1):
                like1=accuracy if y else 1-accuracy
                like0=1-accuracy if y else accuracy
                prob=p*like1+(1-p)*like0
                if prob:ans+=prob*V(nn,oo,b-1,p*like1/prob)
            return ans
        candidates=[risk]
        if n==1:candidates.append(F(0))
        else:candidates.append(F(n-1,n)*after(n-1,out))
        if out:candidates.append(after(n,out-1))
        return min(candidates)
    return V(possible,total-possible,budget,prior)

def encoder_error(sizes,budget,accuracy=F(3,4),prior=F(1,2)):
    n=sum(sizes)
    return sum((F(s,n)*adaptive_error(s,n,budget,accuracy,prior) for s in sizes),F(0))

def disclosed_route_trial(hidden_route,hidden_target,*,broken_disclosure=False,broken_decoder=False):
    """Two-probe policy sees only channel observations, across three routes."""
    if hidden_route not in range(3) or hidden_target not in (0,1):raise ValueError('Invalid hidden state.')
    def channel(probe):
        if probe==hidden_route:return ('hit',hidden_target)
        disclosed=(hidden_route+1)%3 if broken_disclosure else hidden_route
        return ('miss',disclosed)
    transcript=[(0,channel(0))]
    status,value=transcript[-1][1]
    if status=='miss':
        # This decision uses the observed disclosure, not the hidden route.
        probe=value;transcript.append((probe,channel(probe)))
    status,value=transcript[-1][1]
    decoded=(1-value if broken_decoder else value) if status=='hit' else None
    return dict(transcript=transcript,decoded=decoded,correct=decoded==hidden_target)
