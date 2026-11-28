"""Worked measurement routes from the current manuscript."""
import numpy as np
from .gibbs import evaluate,cost_levels
from .measurement import depth_error,reconstruct_depth,completion_interval,eligible_certificate,fitted_certificate

def response_examples(r):
    rows=[]
    for label,pr,gr,ell,expected in [
        ('Exact response',[.8,.8],[0,.2],0,[.75,.8]),
        ('Response band',[.78,.82],[0,.2],0,[.725,.82]),
        ('Nondiscriminating',[.8,.8],[.8,.8],.2,[0,1])]:
        interval=completion_interval(pr,gr,ell)
        r.close('Completion interval '+label,interval,expected,1e-14)
        # Independent endpoint witnesses substituted into the response equation.
        guesses=[gr[1],gr[0]]
        for F,g,p in zip(interval,guesses,pr):
            r.close('Response endpoint witness '+str((label,F)),g+(1-ell-g)*F,p,1e-14)
        if ell==0:
            # Analytic derivative signs on the entire admissible rectangle.
            r.require('Response monotonicity '+label,pr[1]<=1 and gr[1]<1)
            gridp=np.linspace(*pr,13);gridg=np.linspace(*gr,11)
            values=[(p-g)/(1-g) for p in gridp for g in gridg]
            r.require('Response grid inside certified range '+label,min(values)>=interval[0]-1e-14 and max(values)<=interval[1]+1e-14)
        width=interval[1]-interval[0]
        rows.append(dict(example=label,response_lower=pr[0],response_upper=pr[1],guess_lower=gr[0],guess_upper=gr[1],lapse=ell,completion_lower=interval[0],completion_upper=interval[1],width=width,supports_threshold_point7=interval[0]>=.7,midpoint_worst_error=width/2))
    r.require('Separated completion witnesses defeat .02 accuracy',rows[1]['width']>2*.02)
    r.require('Incompatible constant response gives empty family',completion_interval([.7,.7],[.8,.8],.2) is None)
    r.tables['completion_intervals']=rows
    r.tables['application_outcomes']=[
        dict(outcome='Certified conclusion',example='F in [.725,.82]',conclusion='Every feasible F is at least .7'),
        dict(outcome='Separated witnesses',example='F=.725 and F=.82',conclusion='No single estimate has uniform error .02'),
        dict(outcome='Empty family',example='g=.8; lapse=.2; p=.7',conclusion='Observation and response model are incompatible'),
        dict(outcome='Unresolved',example='Depth certificate about .03091',conclusion='Bound does not establish .001 accuracy; no impossibility follows')]

def depth_examples(r):
    t=np.linspace(0,20,2001);m=np.array([.2,.4,.4]);target=[1,0,0]
    D=evaluate(m,[0,1,2],target,t)['depth'];Dmax=-np.log(.2)
    a,ahat,b,bhat,bmin=1.,.999,2.002,2.,2.
    discrepancy=.003*np.sin(t);noise=.004*np.cos(2*t)
    Y=a+b*D+discrepancy+noise
    reconstructed=reconstruct_depth(Y,ahat,bhat,bmin)
    eta=depth_error(.004,.003,.001,.002,Dmax,bmin)
    error=float(max(abs(reconstructed-D)))
    r.require('Nonzero affine calibration satisfies budget',error<=eta)
    r.close('Independent affine error decomposition',reconstructed-D,((a-ahat)+(b-bhat)*D+discrepancy+noise)/bhat,1e-14)
    r.tables['observation_budget']=[dict(mean_estimation_error=.004,model_discrepancy=.003,intercept_error=.001,slope_error=.002,depth_max=Dmax,slope_floor=bmin,depth_error_bound=eta,sampled_reconstruction_error=error)]
    r.tables['measurement_curve']=[dict(time=float(t[i]),true_depth=float(D[i]),measurement=float(Y[i]),reconstructed_depth=float(reconstructed[i])) for i in range(0,len(t),100)]
    rows=[]
    for measurement_budget in [2e-6,2e-4]:
        etaD=depth_error(measurement_budget/2,measurement_budget/2,0,0,Dmax,2)
        # Both bounded errors are constant and attain their positive allowances.
        # Thus Dhat = D + etaD at EVERY t, not merely at sampled points.
        observed=1+2*D+measurement_budget
        dhat=reconstruct_depth(observed,1,2,2)
        result=fitted_certificate([0,1,2],target,m,m,t,dhat,etaD,.1,20,1)
        r.close('Whole-interval fit identity '+str(measurement_budget),dhat-D,etaD,1e-14,allow_scalar=True)
        r.require('Admissible floor for worked reconstruction '+str(measurement_budget),min(m)>=.1 and np.isclose(sum(m),1))
        if measurement_budget==2e-6:r.require('Strong measurement certificate meets .001',result['bound']<.000321)
        else:r.close('Weaker measurement certificate',result['bound'],.03090579175518477,1e-10)
        rows.append(dict(measurement_budget=measurement_budget,depth_tolerance=etaD,fitting_tolerance=etaD,pair_depth_tolerance=2*etaD,fit_residual=result['sampled_fit_residual'],reconstructed_masses='(.2, .4, .4)',target='zero-cost level',target_error_bound=result['bound'],establishes_point001=result['bound']<=.001))
    r.tables['measurement_certificates']=rows
    labels=['cat','rat','car','cow','cup'];costs=[0,1,1,2,2]
    own=[]
    for name,mask in [('cat only',[1,0,0,0,0]),('animal',[1,1,0,1,0])]:
        groups=cost_levels(costs,mask);mixed=any(g['mixed'] for g in groups)
        try:bound=eligible_certificate(costs,mask,.1,20,1,2e-6)['bound']
        except ValueError:bound=None
        r.require('Own-model eligibility '+name,(bound is None)==mixed)
        for g in groups:own.append(dict(target=name,cost=g['cost'],candidates=', '.join(labels[i] for i in g['indices']),mixed=g['mixed'],route='Semantic calibration with known level masses' if mixed else 'Whole-level certificate',target_error_bound=bound))
    r.tables['own_model_groups']=own

def informative_mass_pairs(r):
    rows=[];costs=np.array([0,1,2.]);times=[0,.05,.5,2,10,40]
    for base in ([.1001,.2,.6999],[.1,.45,.45],[.3,.3,.4]):
        for delta in (1e-5,.001,.02):
            p=np.array(base);q=p+np.array([delta,-delta,0]);bound=max(abs(p-q))/.1
            for target in ([1,0,0],[0,1,0],[1,0,1],[0,1,1]):
                # Evaluate raw weighted sums independently of the bound.
                w=np.exp(-np.asarray(times)[:,None]*costs)
                a=(w@(p*np.array(target)))/(w@p);b=(w@(q*np.array(target)))/(w@q)
                errors=abs(a-b);maximum=float(max(errors))
                r.require('Informative weighted inequality '+str((base,delta,target)),min(q)>=.1 and 0<bound<1 and 0<maximum<=bound+1e-14)
                rows.append(dict(base_masses=str(base),perturbation=delta,target=str(target),mass_floor=.1,bound=bound,max_target_difference=maximum,slack=bound-maximum,error_to_bound=maximum/bound))
    r.tables['informative_mass_pairs']=rows
