"""Declared finite experiments, with independent comparison paths.

All inputs are constructed in this module. Saved tables are never calculation inputs.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import product,permutations
import math
import numpy as np
import sympy as sp
from scipy.integrate import quad,solve_ivp
from scipy.optimize import minimize_scalar
from scipy.stats import poisson,gamma as gamma_distribution
from scipy.special import expit
from .checks import Result
from .applications import response_examples,depth_examples,informative_mass_pairs
from .continuation import disclosed_route_trial
from .gibbs import (PA,PB,COST,TARGET,evaluate,cost_levels,calibration_matrix,
                    invert_calibration,sensitivity,optimal_time,uncertain_bound)
from .resolution import vanishing_gaps,horizon_constants,cluster_bounds,certificate
from .continuation import coverage,entropy,binary_error,experiment_error,adaptive_error,encoder_error
from .mechanisms import kinetic,delay_density,cue_final,two_preparation_rates,pick_exact

def semantic():
    r=Result('Semantic access and retained distinctions')
    t=np.linspace(0,5,501)
    A=evaluate(PA,COST,TARGET,t); B=evaluate(PB,COST,TARGET,t)
    r.close('Equal complete-history construction on declared grid',A['depth'],B['depth'])
    r.close('Equal flux',A['rate'],B['rate'])
    z=F(1,5)+F(2,5)*F(1,2)+F(2,5)*F(1,4)
    qA=(F(1,5)+F(3,10)*F(1,2)+F(1,10)*F(1,4))/z
    qB=(F(1,5)+F(1,10)*F(1,2)+F(3,10)*F(1,4))/z
    r.require('Exact animal probabilities',qA==F(3,4) and qB==F(13,20))
    r.close('Direct Gibbs versus exact arithmetic',
            [evaluate(p,COST,TARGET,[np.log(2)])['target'][0] for p in [PA,PB]],[float(qA),float(qB)])
    r.tables['animal_candidates']=[dict(candidate=n,cost=int(c),animal=bool(y),prior_A=a,prior_B=b)
        for n,c,y,a,b in zip(['cat','rat','car','cow','cup'],COST,TARGET,PA,PB)]
    r.tables['animal_results']=[dict(preparation=n,probability_at_log2=float(q),assertion_value=float(10*q-7),
        initial_probability=.6,initial_rate=float(evaluate(p,COST,TARGET,[0])['target_rate'][0]))
        for n,p,q in [('A',PA,qA),('B',PB,qB)]]
    for p in [PA,PB]:
        m=np.array([p[COST==c].sum() for c in [0,1,2]])
        grouped=evaluate(m,[0,1,2],[True,False,False],t)
        full=evaluate(p,COST,TARGET,t)
        r.close('Grouped cost masses recover depth '+str(p[1]),grouped['depth'],full['depth'])
        integral=quad(lambda s:evaluate(p,COST,TARGET,[s])['rate'][0],0,3,epsabs=1e-12)[0]
        r.close('Flux quadrature recovers depth '+str(p[1]),integral,evaluate(p,COST,TARGET,[3])['depth'][0])
    choices={'observed word':np.array([1,0,0,0,0],bool),'animal category':TARGET,
             'cost levels zero and two':np.array([1,0,0,1,1],bool)}
    r.tables['membership']=[dict(target=n,mixed_levels=sum(x['mixed'] for x in cost_levels(COST,v)),
        depth_determines_target=not any(x['mixed'] for x in cost_levels(COST,v))) for n,v in choices.items()]
    r.require('Affirmative whole-level target',r.tables['membership'][0]['depth_determines_target'])
    r.require('Distinct costs remove exact mixed levels',not any(x['mixed'] for x in cost_levels([0,1,1.01,2,2.01],TARGET)))
    sentences=['The reporter that the senator attacked admitted the error.',
               'The reporter that attacked the senator admitted the error.']
    records=[Counter(s.lower().replace('.','').split()) for s in sentences]
    r.require('Word-multiset collision',records[0]==records[1])
    r.require('Direction bit repair',len({(tuple(sorted(v.items())),i) for i,v in enumerate(records)})==2)
    r.tables['binding']=[dict(sentence=s,attacker=a,patient=b,direction_bit=i) for i,(s,a,b) in enumerate(zip(sentences,['senator','reporter'],['reporter','senator']))]
    for p in [PA,PB]:
        # One-sided second-order difference at the origin is independent of covariance evaluation.
        v=evaluate(p,COST,TARGET,[0,1e-5,2e-5])['target']
        r.close('Closure derivative check '+str(p[1]),(-3*v[0]+4*v[1]-v[2])/2e-5,
                evaluate(p,COST,TARGET,[0])['target_rate'][0],2e-9)
    r.close('Actual animal rates',[A['target_rate'][0],B['target_rate'][0]],[.22,.02])
    path=1-np.exp(-t); f1=1-path; f2=(1-path)*(1+.5*(path-(1-np.exp(-t))))
    r.close('Fields agree on one path',f1,f2)
    r.require('Fields differ off observed path',abs((1-.4)*(1+.5*(.4-(1-np.exp(-1))))-(1-.4))>.01)
    r.series=dict(time=t,depth_A=A['depth'],depth_B=B['depth'],q_A=A['target'],q_B=B['target'])
    return r

def calibration():
    r=Result('Calibration and measurement design'); c=[0,1,2]; m=np.array([.2,.4,.4]); mixed=[1,2]
    times=[0,np.log(2)]; q=evaluate(PA,COST,TARGET,times)['target']
    a,A=invert_calibration(c,m,mixed,times,q,[.2,0,0])
    exact_A=sp.Matrix([[1,1],[1,sp.Rational(1,2)]])
    exact_a=exact_A.inv()*sp.Matrix([sp.Rational(2,5),sp.Rational(7,20)])
    r.close('Exact rational calibration versus normalized inverse',a,list(exact_a))
    t=np.linspace(0,6,601); v=calibration_matrix(c,m,mixed,t)
    pure=calibration_matrix(c,m,[0],t)[:,0]*.2
    r.close('Recovered trajectory versus candidate Gibbs',pure+v@a,evaluate(PA,COST,TARGET,t)['target'])
    r.tables['sampling_matrix']=[dict(time=float(tt),cost_one=float(row[0]),cost_two=float(row[1]),observed_probability=float(qq)) for tt,row,qq in zip(times,A,q)]
    r.tables['allocations']=[dict(cost=k,exact=str(exact_a[k-1]),recovered=float(a[k-1])) for k in [1,2]]
    r.tables['transcript']=[dict(preparation=n,first_time=0,first_answer=.6,next_time=float(np.log(2) if .6>=.5 else 1),later_probability=float(qq)) for n,qq in [('A',.75),('B',.65)]]
    r.close('One-query ambiguity preserves answer',(A@np.array([.3,.1]))[0],(A@np.array([.1,.3]))[0])
    eta=np.array([1e-4,2e-4]); tau=.9; v0=calibration_matrix(c,m,mixed,[tau])[0]
    coeff=v0@np.linalg.inv(A); bound=np.abs(coeff)@eta
    errors=[]
    for signs in product([-1,1],repeat=2):
        ahat,_=invert_calibration(c,m,mixed,times,q+eta*np.array(signs),[.2,0,0])
        errors.append(abs(v0@(ahat-a)))
        r.require('Error-box inversion remains feasible '+str(signs),np.all((ahat>0)&(ahat<m[mixed])))
    r.close('Sharp linear probability-error bound',max(errors),bound,2e-15)
    r.tables['error_amplification']=[dict(target_time=tau,error_at_zero=eta[0],error_at_log2=eta[1],bound=float(bound),largest_vertex_error=max(errors))]
    design=[]
    for m0 in [.05,.2,.7]:
        masses=(m0,(1-m0)/2,(1-m0)/2)
        for horizon in [.5,2,8]:
            for eta0 in [0,.01,.04]:
                analytic=optimal_time(m0,eta=.01,eta0=eta0,horizon=horizon)
                obj=lambda tt:uncertain_bound(tt,.01,eta0,masses)
                opt=minimize_scalar(obj,bounds=(1e-7,horizon),method='bounded',options={'xatol':1e-12})
                numeric=min([opt.x,horizon],key=obj)
                r.close('Timing optimum '+str((m0,horizon,eta0)),obj(analytic),obj(numeric),2e-10)
                design.append(dict(m0=m0,eta=.01,eta0=eta0,horizon=horizon,analytic_time=analytic,numerical_time=float(numeric)))
    r.tables['sampling_design']=design
    r.tables['worked_times']=[dict(initial_error=eta0,additional_error=.01,time=optimal_time(.2,eta=.01,eta0=eta0),bound=float(uncertain_bound(optimal_time(.2,eta=.01,eta0=eta0),.01,eta0))) for eta0 in [0,.01]]
    W=.4; riskrows=[]
    for tt in [.1,np.log(2),optimal_time(.2),3]:
        ph=float(sensitivity(tt)); beta=(.2+.4*np.exp(-2*tt))/(.2+.4*np.exp(-tt)+.4*np.exp(-2*tt))
        for noise in [0.,.01,.2]:
            # Worst report centered on the feasible interval gives its maximum radius.
            z=beta+ph*.2; lo=max(0.,(z-noise-beta)/ph); hi=min(.4,(z+noise-beta)/ph)
            actual=max(0,hi-lo)/2; expected=min(noise/ph,W/2)
            r.close('Feasible interval minimax '+str((tt,noise)),actual,expected)
            riskrows.append(dict(time=tt,probability_error=noise,feasible_radius=actual,formula=expected))
    r.tables['feasibility']=riskrows
    r.require('Zero additional error selects finite horizon',optimal_time(.2,eta=0,eta0=.01,horizon=4)==4)
    r.require('Both exact allow any positive sample',uncertain_bound(2,0,0)==0)
    t=np.linspace(.04,4,500)
    r.series=dict(time=t,sensitivity=sensitivity(t),exact_initial=uncertain_bound(t,.01,0),uncertain_initial=uncertain_bound(t,.01,.01))
    response_examples(r)
    return r

def resolution():
    r=Result('Resolution and unstable recovery'); L=4.; eta=.001
    eps=.5*min(.5,.02/np.log(2),2*eta/(2.5*L+25/8*L*L)); t=np.linspace(0,L,2001)
    d=COST+eps*np.array([0,0,1,0,1]); A=evaluate(PA,d,TARGET,t); B=evaluate(PB,d,TARGET,t)
    bd=1.25*eps*L*L; br=eps*(2.5*L+25/8*L*L)
    gap=evaluate(PA,d,TARGET,[np.log(2)])['target'][0]-evaluate(PB,d,TARGET,[np.log(2)])['target'][0]
    r.require('Near-cost certified tolerance',bd<=2*eta and br<=2*eta and gap>.09)
    r.require('Sampled near-cost gaps inside continuous bounds',np.max(abs(A['depth']-B['depth']))<=bd and np.max(abs(A['rate']-B['rate']))<=br)
    r.tables['near_costs']=[dict(epsilon=eps,horizon=L,depth_sample_max=float(np.max(abs(A['depth']-B['depth']))),depth_bound=bd,rate_sample_max=float(np.max(abs(A['rate']-B['rate']))),rate_bound=br,target_gap=float(gap))]
    rows=[]
    for epsilon,horizon,printed in [(1e-3,2,.015999),(1e-3,4,.292758),(1e-3,8,4.912819),(1e-6,4,.000329),(1e-6,8,.041471),(1e-6,16,12.215300)]:
        grid=np.linspace(0,horizon,100001); dg,rg=vanishing_gaps(epsilon,grid)
        p=[(1-epsilon)/2,(1-epsilon)/2,epsilon]; pp=[epsilon,(1-epsilon)/2,(1-epsilon)/2]
        ga=evaluate(p,[0,1,2],[1,0,1],grid); gb=evaluate(pp,[0,1,2],[1,0,1],grid)
        r.close('Stable gap versus direct depth '+str((epsilon,horizon)),dg,gb['depth']-ga['depth'],3e-14)
        r.close('Stable rate versus covariance '+str((epsilon,horizon)),rg,gb['rate']-ga['rate'],3e-14)
        maximum=float(np.max(abs(dg)));r.close('Printed 100001-point depth maximum '+str((epsilon,horizon)),maximum,printed,5.1e-7)
        cd,cr=horizon_constants(horizon);rho=2*epsilon/(1-epsilon)
        r.require('Uniform bounds contain sampled gaps '+str((epsilon,horizon)),maximum<=rho*cd and np.max(abs(rg))<=rho*cr)
        rows.append(dict(epsilon=epsilon,horizon=horizon,depth_endpoint=float(dg[-1]),depth_sample_max=maximum,depth_bound=rho*cd,rate_endpoint=float(rg[-1]),rate_sample_max=float(np.max(abs(rg))),rate_bound=rho*cr))
    r.tables['horizon_gaps']=rows
    asym=[]
    for horizon in [4,8,12,20,40,80]:
        epsilon=np.exp(-horizon)/horizon**2;rho=2*epsilon/(1-epsilon)
        dg,rg=vanishing_gaps(epsilon,horizon);cd,cr=horizon_constants(horizon)
        pd=rho*(horizon-1)*np.exp(horizon);pr=rho*horizon*np.exp(horizon)
        sampled_d,sampled_r=vanishing_gaps(epsilon,np.linspace(0,horizon,20001))
        sup_prediction=2*epsilon*horizon*np.exp(horizon)
        asym.append(dict(horizon=horizon,epsilon=epsilon,rho_exp_L=rho*np.exp(horizon),depth_exact=float(dg),depth_asymptotic=pd,depth_ratio=float(dg/pd),depth_bound=rho*cd,rate_exact=float(rg),rate_asymptotic=pr,rate_ratio=float(rg/pr),rate_bound=rho*cr))
        if 'asymptotic_suprema' not in r.tables:r.tables['asymptotic_suprema']=[]
        r.tables['asymptotic_suprema'].append(dict(horizon=horizon,sup_prediction=sup_prediction,depth_sample_max=float(max(abs(sampled_d))),rate_sample_max=float(max(abs(sampled_r))),depth_sample_ratio=float(max(abs(sampled_d))/sup_prediction),rate_sample_ratio=float(max(abs(sampled_r))/sup_prediction),depth_bound_ratio=float(rho*cd/max(abs(sampled_d))),rate_bound_ratio=float(rho*cr/max(abs(sampled_r)))))
    r.require('Joint-regime endpoint ratios approach one',abs(asym[-1]['depth_ratio']-1)<.001 and abs(asym[-1]['rate_ratio']-1)<.001)
    r.tables['asymptotic_regime']=asym
    last=r.tables['asymptotic_suprema'][-1]
    r.close('Sampled suprema approach the stronger asymptotic constant',[last['depth_sample_ratio'],last['rate_sample_ratio']],[1,1],.02,domain='20001 points at L=80; epsilon=exp(-L)/L^2; numerical illustration')
    r.close('Horizon-bound ratios approach nine quarters',[last['depth_bound_ratio'],last['rate_bound_ratio']],[2.25,2.25],.04,domain='Same joint-regime grid; general limit proved in appendix')
    r.tables['sufficient_mass']=[dict(horizon=h,record_tolerance=eta,epsilon_sufficient=eta/(max(horizon_constants(h))+eta)) for h in [2,4,8,16,32,64]]
    # Arbitrary-precision calculation checks the tiny-prior endpoint without depth cancellation.
    import mpmath as mp
    precision=[]
    with mp.workdps(90):
        for epsilon,h in [(1e-6,8),(1e-100,200),(1e-300,680),(np.nextafter(0.,1.),700)]:
            ee=mp.mpf(float(epsilon)); hh=mp.mpf(h); rho=2*ee/(1-ee)
            fun=lambda x:mp.log1p(rho/(mp.exp(-x)*(1+mp.exp(-x))))-mp.log1p(rho*mp.exp(-2*x)/(1+mp.exp(-x)))
            exact=hh*mp.diff(fun,hh)-fun(hh); actual=float(vanishing_gaps(epsilon,h)[0])
            r.close('High precision stable endpoint '+str((epsilon,h)),actual,float(exact),max(1e-300,abs(float(exact))*2e-12))
            precision.append(dict(epsilon=epsilon,horizon=h,stable_depth_gap=actual,high_precision=float(exact)))
    r.tables['tiny_prior_checks']=precision
    bounds=cluster_bounds(eps,1,L,float(max(d)),np.log(2),.1)
    r.require('Cluster bounds and matched initial probability',np.max(abs(A['depth']-B['depth']))<=bounds['depth'] and np.max(abs(A['rate']-B['rate']))<=bounds['rate'] and gap>=bounds['target_lower'])
    r.tables['cluster_bounds']=[bounds]
    cert=certificate([0,1,2],.1,20,1,2e-6)
    # Independent inverse norm from coefficients of the Lagrange basis.
    z=np.exp(-np.array([0,1,2])); norms=[]
    for k in range(3):
        others=np.delete(z,k);poly=np.poly(others)/np.prod(z[k]-others)
        norms.append(float(np.abs(poly).sum()))
    r.close('Lagrange coefficients versus matrix inverse norm',cert['CE'],max(norms),1e-12)
    r.require('Revised worked certificate below .000321',cert['bound']<.000321)
    r.close('Revised certificate worked value',cert['bound'],.0003204053,5e-11)
    r.require('Separation envelope contains inverse norm',cert['CE']<=cert['separation_CE'])
    r.tables['certificate']=[{k:v for k,v in cert.items() if k!='E'}]
    # Weighted inequality on a declared grid of admissible mass pairs and whole-level targets.
    masses=[np.array([i,j,10-i-j])/10 for i in range(1,9) for j in range(1,10-i)]
    worst=0.;count=0
    for p in masses:
        for pp in masses:
            bound=np.max(abs(p-pp))/.1
            for target in [[1,0,0],[0,1,0],[1,0,1]]:
                err=np.max(abs(evaluate(p,[0,1,2],target,[0,.5,2,10])['target']-evaluate(pp,[0,1,2],target,[0,.5,2,10])['target']))
                worst=max(worst,err-bound);count+=1
    r.require('Weighted mass inequality on positive grid',worst<=1e-12,domain=f'{count} mass-pair/target cases; four times; alpha=.1')
    r.series=dict(time=t,depth_gap=abs(A['depth']-B['depth']),rate_gap=abs(A['rate']-B['rate']),depth_bound=np.full_like(t,bd),rate_bound=np.full_like(t,br))
    depth_examples(r)
    informative_mass_pairs(r)
    return r

def partitions(n):
    if n==0:yield ();return
    for p in partitions(n-1):
        yield p+((n-1,),)
        for i in range(len(p)):yield p[:i]+(p[i]+(n-1,),)+p[i+1:]

def continuation():
    r=Result('Continued consultation and partial evidence'); A=[1,1,3,3,4,4];B=[2,2,2,2,2,6]
    r.close('Equal route entropy',entropy(A),entropy(B),1e-14)
    r.close('Specified entropy',entropy(A),3-3/8*np.log2(3),1e-14)
    route_filler=[]
    for name,groups in [('route-group bit',[[0,1],[2,3]]),('independent filler bit',[[0,1,2,3],[0,1,2,3]])]:
        discovery=F(0);accuracy=F(0)
        for source in range(4):
            for target in (0,1):
                for filler_bit in (0,1):
                    retained=source//2 if name=='route-group bit' else filler_bit
                    probes=groups[retained][:2]
                    hit=source in probes
                    decoded=target if hit else 0
                    discovery+=F(int(hit),16);accuracy+=F(int(decoded==target),16)
        route_filler.append(dict(record=name,record_bits=1,target_probability=.5,budget=2,discovery=float(discovery),accuracy=float(accuracy)))
    r.close('Enumerated route and filler values',[[x['discovery'],x['accuracy']] for x in route_filler],[[1,1],[.5,.75]])
    r.tables['route_filler']=route_filler
    rows=[]
    for b in range(0,7):
        for name,sizes in [('A',A),('B',B)]:
            cov=coverage(sizes,b);err=binary_error(b);analytic=1-err*(1-cov)
            recursive=1-encoder_error(sizes,b)
            r.require('Adaptive accuracy '+str((name,b)),analytic==recursive)
            r.require('Independent evidence enumeration '+str(b),err==experiment_error(b))
            rows.append(dict(encoder=name,budget=b,source_discovery=str(cov),source_discovery_value=float(cov),clue_error=str(err),answer_accuracy=str(analytic),answer_accuracy_value=float(analytic)))
    r.tables['budget_curves']=rows
    r.require('Exact partial-evidence reversal',1-binary_error(2)*(1-coverage(A,2))==F(29,32) and 1-binary_error(2)*(1-coverage(B,2))==F(15,16) and 1-binary_error(3)*(1-coverage(A,3))==F(251,256) and 1-binary_error(3)*(1-coverage(B,3))==F(497,512))
    for sizes in [A,B]:
        recovered=[16*(coverage(sizes,b)-coverage(sizes,b-1)) for b in range(1,8)]
        r.require('Budget increments recover histogram '+str(sizes),all(x==sum(n>=b for n in sizes) for b,x in enumerate(recovered,1)))
    cases=0
    for n in range(1,7):
        ps=list(partitions(n))
        for M in range(1,n+1):
            for b in range(n+1):
                best=max(coverage([len(x) for x in p],b) for p in ps if len(p)<=M)
                r.require('Encoder capacity '+str((n,M,b)),best==min(F(1),F(M*b,n)),domain=f'All {len(ps)} partitions of {n} sources; M={M}, B={b}')
                cases+=1
    # Explicit all-failure schedules independently give coverage for each fiber.
    for n in range(1,7):
        for b in range(n+1):
            schedules=list(permutations(range(n),b))
            best=max(sum(c in schedule for c in range(n)) for schedule in schedules)
            r.require('Schedule coverage '+str((n,b)),F(best,n)==coverage([n],b))
    bounds=[]
    for n in range(1,5):
        for b in range(n+1):
            for acc in [F(1,2),F(3,4),F(1)]:
                for prior in [F(1,2),F(1,3)]:
                    direct=adaptive_error(n,n+1,b,acc,prior)
                    expected=experiment_error(b,acc,prior)*(1-F(min(b,n),n))
                    r.require('Clue boundary '+str((n,b,acc,prior)),direct==expected)
                    bounds.append(dict(routes=n,budget=b,clue_accuracy=str(acc),target_prior=str(prior),optimal_error=str(direct)))
    r.tables['channel_boundaries']=bounds
    t=np.linspace(0,6,301)
    route=np.mean([poisson.sf(k-1,t) for k in [1,2]],axis=0)
    filler=np.mean([poisson.sf(k-1,t) for k in range(1,5)],axis=0)
    r.close('Poisson versus waiting-time distributions',route,np.mean([gamma_distribution.cdf(t,a=k) for k in [1,2]],axis=0))
    r.close('Initial continuation velocities',[route[1]/t[1],filler[1]/t[1]],[.5,.25],5e-5)
    r.require('No common one-probe continuation on two routes',not set([0]).intersection([1]))
    # Enumerate route/target states and group indistinguishable transcripts.
    policy=[dict(route=route,target=target,**disclosed_route_trial(route,target)) for route in range(3) for target in (0,1)]
    route_success=sum(F(int(case['correct']),6) for case in policy)
    r.tables['route_disclosure_policy']=[dict(route=x['route'],target=x['target'],transcript=str(x['transcript']),decoded=x['decoded'],correct=x['correct']) for x in policy]
    r.require('Broken disclosure is detected',any(not disclosed_route_trial(c,t,broken_disclosure=True)['correct'] for c in range(3) for t in (0,1)))
    r.require('Broken decoder is detected',not any(disclosed_route_trial(c,t,broken_decoder=True)['correct'] for c in range(3) for t in (0,1)))
    transcript={}
    flagged={}
    for route_index in range(2):
        for target in (0,1):
            bit=target if route_index==0 else 1-target
            transcript.setdefault(bit,[F(0),F(0)])[target]+=F(1,4)
            flagged.setdefault((route_index==0,bit),[F(0),F(0)])[target]+=F(1,4)
    unflagged_accuracy=sum(max(v) for v in transcript.values())
    flagged_accuracy=sum(max(v) for v in flagged.values())
    r.require('Route-disclosing miss exhaustive states',route_success==1)
    r.require('Unrecognized response Bayes grouping',unflagged_accuracy==F(1,2) and flagged_accuracy==1)
    r.tables['channel_counterexamples']=[dict(channel='Miss reveals route: N=3, B=2',actual_accuracy=float(route_success),route_blind_prediction=float(1-F(1,2)*(1-coverage([3],2)))),dict(channel='Unrecognized opposite hit/miss bits: N=2, B=1',actual_accuracy=float(unflagged_accuracy),recognized_status_accuracy=float(flagged_accuracy))]
    r.series=dict(time=t,route=route,filler=filler)
    return r

def mechanisms():
    r=Result('Analytic and mechanism constructions');t=np.linspace(0,5,501)
    F1,f,h,Q=kinetic(t)
    sol=solve_ivp(lambda tt,y:np.tanh(tt)*(1-y),(0,5),[0],t_eval=t,rtol=1e-11,atol=1e-13)
    r.close('Kinetic trajectory versus ODE',F1,sol.y[0],2e-10)
    r.close('Integrated density recovers probability',quad(lambda tt:kinetic(tt)[1],0,5)[0],F1[-1])
    thresholds=[]
    for g in [.5,1,2]:
        for alpha in [.1,.5,.9]:
            tt=np.arccosh((1-alpha)**(-1/g))
            r.close('Threshold substitution '+str((g,alpha)),kinetic(tt,g)[0],alpha)
            thresholds.append(dict(gamma=g,c=1,criterion=alpha,time=float(tt)))
    r.tables['thresholds']=thresholds
    mask=(t>.1)&(t<3)
    estimate=np.gradient(F1,t,edge_order=2)[mask]/(Q[mask]*np.tanh(t[mask]))
    r.close('Finite-difference inverse on interior',estimate,np.ones(sum(mask)),2e-4)
    r.tables['inverse_sensitivity']=[dict(time=tt,derivative_error_coefficient=float(1/(kinetic(tt)[3]*np.tanh(tt)))) for tt in [.001,.1,1,4,8]]
    P,minors,det=pick_exact()
    r.require('Exact negative Pick determinant',det==-sp.Rational(1243,187500))
    r.require('Positive pair minors',minors==[sp.Rational(19,300),sp.Rational(11011,15625),sp.Rational(8,25)])
    eigen=np.linalg.eigvalsh(np.array(P,float));r.require('Floating joint exclusion',min(eigen)<0)
    hh=np.arctanh(.5);r.close('Strip nodes at specified origin',np.tanh(np.array([0,hh,2*hh])-hh),[-.5,0,.5])
    r.tables['pick_matrix']=[dict(row=i+1,**{f'column_{j+1}':str(P[i,j]) for j in range(3)}) for i in range(3)]
    r.tables['pick_checks']=[dict(quantity='pair '+str(i+1),value=str(x)) for i,x in enumerate(minors)]+[dict(quantity='full determinant',value=str(det))]
    # Direct complex Gibbs evaluation checks a grid inside the analytically certified strip.
    strip=[]
    for p,c,tar,name in [(PA,COST,TARGET,'animal'),(np.array([.5,.5]),np.array([0,1]),np.array([1,0],bool),'two costs'),(np.full(4,.25),np.array([0,1,1,2]),np.array([1,1,0,0],bool),'common factor')]:
        delta=max(abs(c[i]-c[j]) for i in np.flatnonzero(tar) for j in np.flatnonzero(~tar))
        a=np.pi/(2*delta);z=np.linspace(-3,3,61)[:,None]+1j*np.linspace(-.95*a,.95*a,51)
        U=sum(p[i]*np.exp(-z*c[i]) for i in np.flatnonzero(tar));V=sum(p[i]*np.exp(-z*c[i]) for i in np.flatnonzero(~tar))
        maxg=float(np.max(abs((U-V)/(U+V))));r.require('Strip interior grid '+name,maxg<1)
        out=evaluate(p,c,tar,t);ratio=abs(out['target_rate'])/(delta*out['target']*(1-out['target']))
        r.require('Real calibrated speed '+name,max(ratio)<=1+1e-12)
        if name=='two costs':r.close('Saturating two-group costs',ratio,1,allow_scalar=True)
        if name=='common factor':r.close('Common-factor certificate slack',ratio,.5,allow_scalar=True)
        strip.append(dict(model=name,delta=delta,certified_half_width=a,interior_grid_max_modulus=maxg,real_speed_max_ratio=float(max(ratio))))
    r.tables['strip_checks']=strip
    hidden=[]
    for W in [0,1,4,10]:
        costs=[0,W,1,W+1];tar=[1,1,0,0];p=[.25]*4
        full=evaluate(p,costs,tar,t);binary=evaluate([.5,.5],[0,1],[1,0],t);hiddenD=evaluate([.5,.5],[0,W],[1,0],t)['depth']
        r.close('Hidden factor target '+str(W),full['target'],expit(t))
        r.close('Product KL decomposition '+str(W),full['depth'],binary['depth']+hiddenD)
        hidden.append(dict(hidden_range=W,certificate_slack=1+W,probability_at_one=float(full['target'][100]),depth_at_one=float(full['depth'][100])))
    r.tables['hidden_factor']=hidden
    r.close('Logistic/tanh alias',expit(2*(t-.4)),(1+np.tanh(t-.4))/2)
    realcap=(2+np.cos(t))/3;r.require('Nonlogistic real-cap witness',np.max(realcap)<=1 and np.ptp(realcap)>.5)
    cue=[]
    for b in [0,.2]:
        for start in [0,1,2,3]:
            a=1.;w=1.;T=5.
            # Integrate the separate exposure and retention intervals.
            on=solve_ivp(lambda tt,y:a*(1-y)-b*y,(0,w),[0],rtol=1e-12,atol=1e-14).y[0,-1]
            off=solve_ivp(lambda tt,y:-b*y,(0,T-start-w),[on],rtol=1e-12,atol=1e-14).y[0,-1]
            expected=cue_final(start,a,b,w,T);r.close('Cue ODE '+str((b,start)),off,expected,2e-12)
            persistent=1-np.exp(-(T-start))
            integral=quad(lambda s:np.exp(-(T-s)),start,T)[0]
            r.close('Arrival-weighted persistent budget '+str((b,start)),persistent,integral)
            cue.append(dict(start=start,loss=b,pulse_final=expected,persistent_budget_final=persistent,boundary_retention_half=expected*.5))
    r.tables['cue_timing']=cue
    delay=[]
    for g in [.5,1,2]:
        for beta in [g,2*g]:
            mass=quad(lambda tt:delay_density(tt,g,beta=beta),0,np.inf,epsabs=1e-11)[0]
            r.close('Initiation density integrates to one '+str((g,beta)),mass,1.,2e-10)
            errors=[]
            for tt in [.1,.5,1,2,5]:
                conv=quad(lambda u:delay_density(u,g,beta=beta)*beta*np.exp(-beta*(tt-u)),0,tt,epsabs=1e-12)[0]
                errors.append(abs(conv-kinetic(tt,g)[1]))
            r.close('Independent convolution '+str((g,beta)),max(errors),0,1e-11)
            hstep=1e-5
            deriv=(-3*delay_density(0,g,beta=beta)+4*delay_density(hstep,g,beta=beta)-delay_density(2*hstep,g,beta=beta))/(2*hstep)
            r.close('Shared-onset derivative diagnostic '+str((g,beta)),deriv,g,2e-8)
            delay.append(dict(gamma=g,beta=beta,integrated_mass=mass,convolution_max_error=max(errors),onset_derivative=float(deriv)))
    r.require('Subcritical exponential rate yields negative density',delay_density(8,1,beta=.5)<0)
    r.tables['completion_decomposition']=delay
    ss=[F(3,4),F(1,4)]
    ff=lambda s,k:1-s**k
    contrast=(ff(ss[0],3)-ff(ss[0],1))*(ff(ss[1],2)-ff(ss[1],1))-(ff(ss[1],3)-ff(ss[1],1))*(ff(ss[0],2)-ff(ss[0],1))
    r.require('Exact shared-component contrast',contrast==F(9,512))
    curves=np.array([kinetic(t,g)[0] for g in [1,2,3]])
    ratio=(curves[2,1:]-curves[0,1:])/(curves[1,1:]-curves[0,1:])
    r.close('Variable ratio formula',ratio,1/np.cosh(t[1:])+1,2e-11)
    mix=np.array([w*curves[0]+(1-w)*curves[1] for w in [.2,.5,.8]])
    r.close('Two-component control cross-product',(mix[2,100]-mix[0,100])*(mix[1,200]-mix[0,200])-(mix[2,200]-mix[0,200])*(mix[1,100]-mix[0,100]),0)
    r.tables['mixture_contrast']=[dict(first_time=float(np.arccosh(4/3)),second_time=float(np.arccosh(4)),exact_contrast=str(contrast),decimal=float(contrast))]
    tt=np.linspace(0,3,601);initial=[.2,.7,.4];acq=.6;loss=.3
    solutions=[solve_ivp(lambda s,y:acq*(1-y)-loss*y,(0,3),[x],t_eval=tt,rtol=1e-12,atol=1e-14).y[0] for x in initial]
    deriv=[np.gradient(x,tt,edge_order=2) for x in solutions]
    aa,bb,ok=two_preparation_rates(solutions[0],solutions[1],deriv[0],deriv[1])
    r.close('Recovered acquisition from numerical trajectories',aa[2:-2],acq,3e-6,allow_scalar=True)
    r.close('Recovered loss from numerical trajectories',bb[2:-2],loss,2e-6,allow_scalar=True)
    r.require('Nonnegative recovered rates',np.all(ok))
    ratio3=(solutions[0]-solutions[1])/(solutions[0]-solutions[2])
    r.close('Third preparation invariant',ratio3,(initial[0]-initial[1])/(initial[0]-initial[2]),1e-10,allow_scalar=True)
    _,_,bad=two_preparation_rates([.2],[.4],[-.1],[.1]);r.require('Expanding difference rejects shared nonnegative rates',not bad[0])
    r.tables['two_preparations']=[dict(true_acquisition=acq,true_loss=loss,recovered_acquisition=float(aa[300]),recovered_loss=float(bb[300]),third_preparation_ratio=float(ratio3[300]))]
    r.tables['ceiling']=[dict(gap=x,regular_coefficient=2.,singular_coefficient=1/np.sqrt(x)) for x in [1e-1,1e-3,1e-6]]
    z=sp.symbols('z',positive=True)
    r.require('Regular and singular ceiling limits',sp.limit(2*z/z,z,0,dir='+')==2 and sp.limit(sp.sqrt(z)/z,z,0,dir='+')==sp.oo)
    r.series=dict(time=t,completion=F1,hazard=h,logistic=expit(2*t),curves=curves,ratio=ratio)
    return r

SUITES={'01':semantic,'02':calibration,'03':resolution,'04':continuation,'05':mechanisms}
