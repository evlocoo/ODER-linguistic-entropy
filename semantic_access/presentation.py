"""Tables, figures, and per-notebook evidence written to isolated run folders."""
from pathlib import Path
from datetime import datetime,timezone
import os,json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from IPython.display import display,HTML,Image

ROOT=Path(__file__).resolve().parents[1]

def begin(section):
    name=os.environ.get('LINGUISTIC_RUN_NAME',datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S_%f'))
    if Path(name).name!=name or name in ('.','..'):raise ValueError('Invalid run name.')
    output=ROOT/'outputs'/name/section
    output.mkdir(parents=True,exist_ok=False)
    plt.rcParams.update({'figure.figsize':(9,4.5),'figure.dpi':120,'font.size':11,
                         'axes.spines.top':False,'axes.spines.right':False})
    return output

def table(result,key,output,limit=12):
    df=pd.DataFrame(result.tables[key]);df.to_csv(output/(key+'.csv'),index=False)
    from decimal import Decimal,ROUND_CEILING,ROUND_FLOOR
    shown=df.head(limit).copy()
    def outward(x,upper=True):
        if pd.isna(x):return 'Not applicable'
        d=Decimal(str(x))
        if d==0:return '0'
        return str(d.quantize(Decimal(1).scaleb(d.adjusted()-7),rounding=ROUND_CEILING if upper else ROUND_FLOOR))
    for column in shown:
        if pd.api.types.is_numeric_dtype(shown[column]):
            if ('bound' in column or column in ('raw','BL','CE','separation_CE','completion_upper')) and 'ratio' not in column:
                shown[column]=shown[column].map(outward)
            elif column in ('completion_lower','target_lower'):shown[column]=shown[column].map(lambda x:outward(x,False))
    labels={'CE':'Inverse norm C_E','BL':'Tail bound B_L','raw':'Unclipped target bound','bound':'Target error upper bound' if key=='certificate' else 'Error upper bound','separation_CE':'Separation bound for C_E'}
    shown=shown.rename(columns=lambda name:labels.get(name,name.replace('_',' ')))
    display(HTML('<div class="table-scroll">'+shown.to_html(index=False,float_format=lambda x:f'{x:.8g}',na_rep='Not applicable',border=0)+'</div>'))
    if len(df)>limit:print(f'Showing {limit} of {len(df)} rows. Full table: {key}.csv in this run directory.')

def figure(result,kind,output):
    s=result.series
    if kind=='semantic':
        fig,ax=plt.subplots(1,2,figsize=(10,4),layout='constrained')
        for who,style in [('A','-'),('B','--')]:
            ax[0].plot(s['time'],s['depth_'+who],style,label=who)
            ax[1].plot(s['time'],s['q_'+who],style,label=who)
        ax[0].set(ylabel='KL depth (nats)',title='Same processing history')
        ax[1].set(ylabel='Animal probability',title='Different semantic access');ax[1].axhline(.7,color='gray',linestyle=':',label='Use criterion .7')
        for a in ax:a.set_xlabel('Model time t (kappa = 1)');a.legend()
    elif kind=='calibration':
        fig,ax=plt.subplots(1,2,figsize=(10,4),layout='constrained')
        ax[0].plot(s['time'],s['sensitivity']);ax[0].set(ylabel='Allocation sensitivity phi(t)',title='Information about the unknown mass')
        ax[1].plot(s['time'],s['exact_initial'],label='Exact initial probability');ax[1].plot(s['time'],s['uncertain_initial'],label='Initial error also .01')
        ax[1].set(ylabel='Coefficient error bound',ylim=(0,.13),title='A later optimum with initial uncertainty');ax[1].legend()
        for a in ax:a.set_xlabel('Model sampling time')
    elif kind=='resolution':
        fig,ax=plt.subplots(1,2,figsize=(10,4),layout='constrained')
        for a,key in zip(ax,['depth','rate']):
            a.plot(s['time'],s[key+'_gap'],label='Exact gap on grid');a.plot(s['time'],s[key+'_bound'],'--',label='Uniform analytic bound')
            a.set(xlabel='Model time',ylabel='Depth gap (nats)' if key=='depth' else 'Depth-rate gap (nats/model time)');a.legend()
    elif kind=='asymptotic':
        df=pd.DataFrame(result.tables['asymptotic_regime']);fig,ax=plt.subplots(layout='constrained')
        for key in ['depth','rate']:ax.plot(df.horizon,df[key+'_ratio'],'o-',label=key+' endpoint / prediction')
        ax.axhline(1,color='gray',linestyle=':');ax.set(xlabel='Observation horizon L',ylabel='Exact / asymptotic',title='epsilon = exp(-L) / L²');ax.legend()
    elif kind=='budgets':
        df=pd.DataFrame(result.tables['budget_curves']);fig,ax=plt.subplots(1,2,figsize=(10,4),layout='constrained')
        for name in ['A','B']:
            d=df[df.encoder==name]
            ax[0].plot(d.budget,d.source_discovery_value,'o-',label=name);ax[1].plot(d.budget,d.answer_accuracy_value,'o-',label=name)
        for a in ax:a.set(xlabel='Distinct-source probe budget',ylim=(0,1.03));a.legend()
        ax[0].set_ylabel('Conclusive source discovery');ax[1].set_ylabel('Answer accuracy with 3/4-correct clues')
    elif kind=='poisson':
        fig,ax=plt.subplots(layout='constrained')
        for key in ['route','filler']:ax.plot(s['time'],s[key],label=key)
        ax.set(xlabel='Opportunity-clock time (lambda = 1)',ylabel='Transcript information (bits)');ax.legend()
    elif kind=='kinetics':
        fig,ax=plt.subplots(layout='constrained')
        for key in ['completion','hazard','logistic']:ax.plot(s['time'],s[key],label=key)
        ax.set(xlabel='Model time (c = gamma = 1)',ylabel='Normalized probability or rate multiplier');ax.legend()
    elif kind=='cue':
        df=pd.DataFrame(result.tables['cue_timing']);fig,ax=plt.subplots(layout='constrained')
        for loss in [0,.2]:
            d=df[df.loss==loss];ax.plot(d.start,d.pulse_final,'o-',label=f'Bounded pulse, loss {loss}')
        ax.plot(d.start,d.persistent_budget_final,'s--',label='Persistent budget increment')
        ax.set(xlabel='Cue start (model time)',ylabel='Final acquired increment / possession',title='Exposure schedule determines the timing comparison');ax.legend()
    elif kind=='mixture':
        fig,ax=plt.subplots(1,2,figsize=(10,4),layout='constrained')
        for i,g in enumerate([1,2,3]):ax[0].plot(s['time'],s['curves'][i],label=f'gamma = {g}')
        ax[0].set(xlabel='Model time (c = 1)',ylabel='Completion probability');ax[0].legend()
        ax[1].plot(s['time'][1:],s['ratio']);ax[1].set(xlabel='Model time',ylabel='Three-curve difference ratio',title='Two fixed components require a constant ratio')
    else:raise ValueError('Unknown figure.')
    fig.savefig(output/(kind+'.png'),dpi=160);fig.savefig(output/(kind+'.svg'))
    display(Image(filename=str(output/(kind+'.png'))));plt.close(fig)

def finish(result,output):
    for key,rows in result.tables.items():pd.DataFrame(rows).to_csv(output/(key+'.csv'),index=False)
    report=result.verify();(output/'verification.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    print(f"Verification records: {report['record_count']}; unexpected failures: {report['failure_count']}.")
    if report['failure_count']:raise AssertionError('Unexpected scientific disagreement; see this run verification.json.')
    return report
