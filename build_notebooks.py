"""Maintain the narrative and code of the five independently runnable notebooks.

Rebuilding removes saved outputs. Execute the generated notebooks before distribution.
"""
from pathlib import Path
import nbformat as nb

ROOT=Path(__file__).resolve().parent
NAMES=['01_Semantic_Access','02_Calibration_and_Measurement','03_Resolution_and_Recovery','04_Continued_Consultation','05_Analytic_and_Mechanism_Constructions']

READER_GUIDE = {1: ('Compare `animal_results.csv` with `semantic.png`: at the same time and depth, the animal '
     'probabilities are .75 and .65, on opposite sides of the stipulated .7 use criterion. The '
     'final rate comparison asks a separate question about what predicts change.',
     'To explore a different preparation, call `evaluate(prior, costs, target, times, kappa)` from '
     '`semantic_access.gibbs` in a new cell. Keep priors positive and normalized. Preserving equal '
     'total masses at each cost level preserves the matched-depth comparison; changing those '
     'totals changes the question.',
     'When processing depth determines semantic access; When an access state supports a law'),
 2: ('The `allocations.csv` table recovers .3 and .1 from exact probabilities. Later tables '
     'distinguish probability-error amplification, a sampling-time optimum, and completion '
     'intervals under a calibrated response equation.',
     'Start with the editable input cell in “Apply this to your own calibration model.” You can '
     'change candidates, costs, priors, target membership, and observation times. Use one distinct '
     'time per mixed level and keep total level masses known. Noisy probabilities or estimated '
     'masses require a separate uncertainty analysis.',
     'The semantic observations needed to complete the record; Where semantic calibration is most '
     'informative; From an observed response to an access variable'),
 3: ('Read exact or sampled gaps beside their continuous bounds, rather than as interchangeable '
     'estimates. The `measurement_certificates.csv` table then translates two declared measurement '
     'budgets into target-error bounds of about .0003204053 and .03090579.',
     'The editable whole-level example lets you change the cost list, target, horizon, mass floor, '
     'and justified depth discrepancy. It checks target eligibility before calling the '
     'certificate. The fixed near-cost and vanishing-mass sweeps are in '
     '`semantic_access.experiments.resolution`; changing a grid does not establish a new uniform '
     'bound.',
     'Exact identification can remain unstable at finite precision; Resolution bounds for a '
     'specified cost model; From an observed response to an access variable'),
 4: ('The `budget_curves.csv` table shows the preferred record reversing between two and three '
     'probes. Its discovery and answer-accuracy columns differ because a correct answer can come '
     'from a clue or a guess without discovering the source.',
     'For a new finite record, use `coverage(sizes, budget)` from `semantic_access.continuation` '
     'with positive integer fiber sizes. A fiber is the set of source locations left possible by '
     'one retained label. Compare `encoder_error` only under its declared recognizable-hit and '
     'independent binary-clue channel; changing the response channel requires a new policy '
     'calculation.',
     'What must survive for further comprehension; Partial evidence changes accuracy without '
     'removing the route effect'),
 5: ('Follow the score named in each output: completion probability, analytic compatibility, or '
     'retained possession. The negative determinant in `pick_checks.csv` rejects one specified '
     'analytic class; the cue and shared-preparation tables test different mechanism restrictions.',
     'Use `kinetic(t, gamma, c)` and `cue_final(start, a, b, width, deadline)` from '
     '`semantic_access.mechanisms` to explore onset, acquisition, or loss in new cells. Keep rates '
     'admissible and the pulse inside its window. The exact three-observation Pick example is '
     'fixed; `pick_exact()` does not accept arbitrary measurements.',
     'Retrieval dynamics under bounded access; Analytic constraints and their linguistic '
     'realization; Distinguishing retrieval mechanisms')}

def build(index,title,intro,sections,conclusion):
    if index==2:
        intro+='\n\nStart here for timed-response intervals as well as mixed-level semantic calibration. The Gibbs calibration branch assumes known costs, clock, and total level masses. Completion responses use their own response equation; uncertain level masses require a larger feasible-family analysis.'
    if index==3:
        intro+='\n\nFor an observation-to-depth route, begin with the worked measurement budget below. The recovery certificate applies to whole-level targets with a positive level-mass floor. Mixed-level targets instead need semantic calibration under its own known-mass assumptions.'
    sections=sections+application_sections(index)
    if index==2:sections.insert(1,editable_calibration_section())
    key=f'{index:02d}'
    meaning, vary, manuscript_sections = READER_GUIDE[index]
    intro += '\n\n' + meaning + '\n\n**What you can vary.** ' + vary
    conclusion += '\n\n**Manuscript sections:** ' + '; '.join('“'+title+'”' for title in manuscript_sections.split('; ')) + '. The coverage map gives the corresponding labels and output files.'
    cells=[nb.v4.new_markdown_cell('# '+title+'\n\n'+intro+r'''

Read the saved tables and figures in order; no kernel is needed for reading. The matching HTML edition hides code and includes its results. To reproduce, install the dependencies in the [README](../README.md), start Jupyter with the companion root as the working directory, and restart the kernel and run all cells. This notebook computes its examples independently of the others. All times below are model-clock times unless stated otherwise. The setup cell prints the relative output directory for this run. Tables are written there as CSV files; figures are written as PNG and SVG files. The supplied `reference/` files are comparison targets, not calculation inputs.

The calculation uses stipulated examples from *Linguistic ODER: A Theory of Semantic Access*. No participant observations enter these examples. The [coverage map](../reports/source_to_computation_map.csv) connects each construction to stable manuscript labels.
'''),nb.v4.new_code_cell(f'''from pathlib import Path
import sys
# Editors may start kernels either beside the notebook or at the package root.
root = next((p for p in [Path.cwd(), *Path.cwd().parents] if (p / 'semantic_access').is_dir()), None)
if root is None:
    raise RuntimeError('Open this notebook within the complete companion folder.')
if str(root) not in sys.path:
    sys.path.insert(0, str(root))
from semantic_access.experiments import SUITES
from semantic_access.presentation import begin, table, figure, finish
output = begin('{key}')
# The suite computes this notebook's examples and independent comparisons from
# their declared inputs. It does not load saved answer tables.
result = SUITES['{key}']()
print('Calculated this notebook from its declared inputs. Outputs: ' + output.relative_to(root).as_posix())''')]
    for heading,prose,commands,interpretation in sections:
        cells.append(nb.v4.new_markdown_cell('## '+heading+'\n\n'+prose))
        if commands:
            for command in commands if isinstance(commands,list) else [commands]:
                cells.append(nb.v4.new_code_cell(command))
        if interpretation:cells.append(nb.v4.new_markdown_cell(interpretation))
    cells.extend([nb.v4.new_markdown_cell('## What the calculation establishes\n\n'+conclusion),nb.v4.new_code_cell('verification = finish(result, output)')])
    n=nb.v4.new_notebook(cells=cells,metadata={'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'language_info':{'name':'python'}})
    # Stable cell ids make narrative changes reviewable.
    for i,c in enumerate(n.cells):c.id=f'n{key}-{i:03d}'
    (ROOT/'notebooks').mkdir(exist_ok=True)
    nb.write(n,ROOT/'notebooks'/(NAMES[index-1]+'.ipynb'))

def main():
    build(1,'Semantic access and retained distinctions',
      'What must a processing record retain for the semantic question being asked? A reader can retain the words in a sentence while losing who did what. A processing summary can likewise preserve how much an interpretation changed while losing which semantic category gained probability.\n\nWe begin with two relative clauses, then calculate the manuscript\'s cat/animal example. The same candidates support a comparison of exact target recovery and dynamical closure.',[
      ('Words can survive without their binding',r'''The two sentences use the same word multiset. The target is the ordered attacker–patient pair. The word record discards order, so its single shared value cannot determine two different targets. An additional direction bit distinguishes this admitted pair.

This is a finite representation test. It does not assign a bag-of-words memory to an actual reader. The next example asks a different question using an explicit interpretation mechanism.''',"table(result, 'binding', output)",
       'Both records contain reporter, senator, and attacked. The missing distinction is their binding. The additional bit repairs this two-sentence family, without claiming to encode arbitrary sentence meaning.'),
      ('Animal-category uncertainty under a common processing history',r'''For the input *cat*, the candidates are cat, rat, car, cow, and cup. Their character-edit costs are $d=(0,1,1,2,2)$. The semantic target is the animal event $T=\{\mathrm{cat},\mathrm{rat},\mathrm{cow}\}$.

A preparation is a prior over these interpretations. It can describe different readers' prior information or different conditions for the same reader. With a common clock $\kappa=1$, the Gibbs probabilities are
$$P_j(t)=\frac{p_j e^{-t d_j}}{\sum_i p_i e^{-t d_i}}.$$
The scalar depth is $D=\sum_jP_j\log(P_j/p_j)$, measured in nats. The target probability is $q_T=\sum_{j\in T}P_j$. They are different functions of the same interpretation policy.

The table specifies every candidate and both priors. The implementation uses log-sum-exp normalization and evaluates depth directly as KL divergence. Grouped cost masses and an independent integral of $\dot D=t\operatorname{Var}_t(d)$ check the calculation.''',
       "table(result, 'animal_candidates', output)\nfigure(result, 'semantic', output)\ntable(result, 'animal_results', output)",
       r'''*Figure 1. Equal depth curves and unequal animal probabilities on the same model clock. The dashed depth curve lies on the solid curve. The horizontal line marks the stipulated .7 use criterion.*

At $t=\log2$, exact rational evaluation gives $q_A=3/4$ and $q_B=13/20$. Asserting the target with payoff +3 for truth and −7 for error has expected value $10q_T-7$: positive for A and negative for B. A binary MAP rule at .5 would give the same answer and would not reveal this difference. Both preparations start at .6 and tend to 1.'''),
      ('Which targets does the depth record determine?',r'''Group the candidates by equal cost. Both preparations have total masses $m=(.2,.4,.4)$. Target-bearing masses are instead $a_A=(.2,.3,.1)$ and $a_B=(.2,.1,.3)$. Their trajectory is
$$q_T(t)=\frac{\sum_k a_k e^{-t c_k}}{\sum_k m_k e^{-t c_k}}.$$
The complete exact depth history identifies $m$ under the manuscript's fixed occupied support and positive-prior assumptions. Recovering the target additionally requires $a$. Over the full positive-prior family, a whole cost level must be either entirely in or entirely outside the target for depth alone to suffice.

We inspect three events on the actual cat candidate list. The observed-word event occupies the zero-cost level. An event containing costs zero and two is another affirmative example: correct candidates need not all be cheaper than incorrect candidates.''',
       "table(result, 'membership', output)",
       r'''This is a conditional application to cost specifications of the kind discussed by Hamilton and Li (2026) and Li and Futrell (2024), as cited in the manuscript. We do not claim to have analyzed their actual GPT-2 candidate sets. With all costs distinct, the complete exact depth history determines the target probability trajectory under the stated positive-prior and common-clock assumptions. Target membership is supplied. Close costs can still make recovery unstable. Notebook 3 addresses that precision question. A restricted preparation family can also fix target-bearing fractions within mixed levels; the full-family criterion must not be imposed on a different family.'''),
      ('The current probability does not close its own dynamics',r'''For the animal event,
$$\dot q_T=\kappa q_T(1-q_T)\bigl(\mathbb E[d\mid T^c]-\mathbb E[d\mid T]\bigr).$$
At time zero, both readers assign .6 to the animal category and have mean cost 1.2. Their target-weighted costs are .5 and .7, giving rates .22 and .02. We compare this covariance calculation with a separate one-sided numerical derivative.

The interpretation distribution, or adequate combinations of level masses, retain the missing state. Retaining only the present conditional cost contrast repairs the present derivative; its future evolution needs a closure check of its own.''',
       "table(result, 'animal_results', output)",
       r'''Closure and identification answer separate questions. The suite also evaluates the manuscript's two fields along $S_*(t)=1-e^{-t}$: $f_1=1-S$ and $f_2=(1-S)[1+\tfrac12(S-S_*(t))]$. They agree along the observed path and differ away from it. Exact knowledge of that path therefore cannot choose the governing field for unobserved preparations.''')],
      'The retained distinction is relative to the target. Word identity can omit binding; complete depth can omit the allocation of mass to an animal category; a current target probability can omit its rate. The examples make each failure inspectable. General characterization and closure results remain established by the manuscript proofs. Continue to Notebook 2 to measure the unresolved allocation.')

    build(2,'Calibration and measurement design',
      'When two readers have the same processing history but different animal probabilities, which additional observations distinguish them? A measurement can supply the missing semantic allocation, but its timing controls how strongly error is amplified.\n\nWe recover the animal trajectory, exhibit a one-query ambiguity, enumerate bounded-error perturbations, and compare exact timing formulas with numerical optimization.',[
      ('Two exact probabilities recover two mixed allocations',r'''Keep costs $(0,1,2)$ and masses $(.2,.4,.4)$ known. The zero-cost level belongs entirely to the animal target. Costs one and two are mixed, leaving $a_1,a_2$ unknown.

At times $t_i$, the normalized matrix is $\mathsf A_{ik}=e^{-t_i c_k}/Z(t_i)$ for $k=1,2$. Subtract the known pure-target contribution $.2/Z(t_i)$ from each probability. Then $y=\mathsf A a$.

We use $t=(0,\log2)$ and probabilities computed freshly from preparation A. Linear inversion is checked against an exact rational solve and direct candidate-level Gibbs evaluation at 601 times on $[0,6]$.''',
       "table(result, 'sampling_matrix', output)\ntable(result, 'allocations', output)",
       r'''The recovered masses are .3 and .1. The initial probability alone fixes only their sum .4. Preparation B gives the same initial answer with allocations .1 and .3. The count concerns exact probability values, not the number of binary-response trials.'''),
      ('What an adaptive transcript retains',r'''Consider a finite query strategy that asks at zero, then chooses $\log2$ if the first answer is at least .5 and time 1 otherwise. A and B return the same first answer and select the same next query. If the strategy stops after that first answer, its transcript cannot distinguish them. The second answer resolves this particular one-dimensional ambiguity.

The manuscript's general lower bound uses a null direction of the exponential evaluation matrix at the realized query times. The finite table illustrates transcript preservation; it does not prove that bound for all adaptive strategies.''',
       "table(result, 'transcript', output)",''),
      ('Probability error must be normalized correctly',r'''For a requested time $\tau$, let $v_k(\tau)=e^{-\tau c_k}/Z(\tau)$. Componentwise measurement errors satisfy $|\epsilon_i|\leq\eta_i$. The linear reconstruction obeys
$$|\widehat q_T(\tau)-q_T(\tau)|\leq\sum_i |(v(\tau)^\top\mathsf A^{-1})_i|\eta_i.$$
The implementation enumerates all four error-box vertices for $\eta=(10^{-4},2\cdot10^{-4})$ and checks that every reconstructed allocation remains inside $(0,m_k)$. Each vertex is inverted separately; the largest actual error is compared with the analytic row bound.''',
       "table(result, 'error_amplification', output)",
       'The worst signed perturbation attains the bound for this linear reconstruction. Feasibility constraints can improve larger-error estimates. Errors in probabilities and in unnormalized numerators are not interchangeable.'),
      ('Choose the time when the unknown mass matters most',r'''With exact $q_T(0)=.6$, let $s=.4$ and $u=e^{-t}$. The admissible allocation interval is $I=(0,.4)$, and
$$q_T(t)=\frac{.2+.4u^2}{.2+.4u+.4u^2}+\phi(t)a_1,\qquad
\phi(t)=\frac{u(1-u)}{.2+.4u+.4u^2}.$$
A bounded probability error $\eta$ gives minimax coefficient risk $\min\{\eta/\phi(t),|I|/2\}$. We independently form the compatible allocation interval for a report centered on $I$, then compare its radius with this formula.

For costs $(0,c,2c)$ the sensitivity maximum is
$$t_* = \frac{\log(1+1/\sqrt{m_0})}{\kappa c}.$$
The timing sweep checks three mass specifications, three finite horizons, and three initial-error levels by bounded numerical optimization, including the exact horizon endpoint.''',
       "figure(result, 'calibration', output)\ntable(result, 'worked_times', output)\ntable(result, 'feasibility', output)\ntable(result, 'sampling_design', output, limit=9)",
       r'''*Figure 1. Left: sensitivity peaks before it decays toward zero. Right: initial uncertainty shifts the coefficient-bound optimum later. The vertical scale shows the useful range; the bound diverges as sampling approaches zero.*

For exact initial probability the optimum is about 1.174 rather than $\log2\approx.693$. The coefficient error changes from $2\eta$ to about $1.694\eta$ before the feasible-width cap binds. With a short horizon, the optimum clips to that horizon. Large noise can make several times tie the minimax risk.'''),
      ('Uncertain initial probability changes the design problem',r'''If the initial probability has error $\eta_0$ and the additional probability has fixed error $\eta>0$, direct reconstruction gives
$$B(t)=\eta/\phi(t)+\eta_0u/(1-u),\qquad
t_{\rm lin}=\frac{1}{\kappa c}\log\!\left(1+\sqrt{\frac{1+\eta_0/\eta}{m_0}}\right).$$
Equal errors move the worked optimum to about 1.426. This is the linear coefficient-bound optimum. It does not automatically minimize error in a requested target probability, which also receives a direct initial-error contribution.

If the additional value is exact but the initial one is uncertain, the bound decreases with time and a finite horizon is optimal. If both are exact, every positive additional time suffices. The scientific checks include these cases. Bernoulli sampling, a time-dependent confidence interval, or uncertain cost masses would define another design problem.''','', '')],
      'Calibration completes the record by measuring the unresolved target allocation. Exact sample count and informative sample placement are separate requirements. The reported minimax claim uses exact initial probability and the stated feasible interval; the uncertain-initial result optimizes a linear reconstruction bound. Notebook 3 examines precision losses that semantic calibration does not remove from depth-only recovery.')

    build(3,'Resolution and unstable recovery',
      'Which differences in cost and prior mass make semantic recovery unstable? A record can determine an animal probability in exact arithmetic while conveying too little at a declared resolution.\n\nWe perturb the actual cat costs, reproduce the fixed-cost vanishing-prior example, compare exact gaps with rigorous bounds and joint-limit predictions, and evaluate the positive-mass recovery certificate.',[
      ('Distinct but nearly equal costs',r'''Keep the cat priors and animal target from Notebook 1. Replace the costs by $(0,1,1+\varepsilon,2,2+\varepsilon)$. Every cost is now distinct, so exact identification holds. On horizon $L=4$, set record tolerance $\eta=.001$ and choose half the manuscript's sufficient upper limit for $\varepsilon$.

The analytic interval bounds are
$$\|D_A-D_B\|_\infty\leq\tfrac54\varepsilon L^2,\quad
\|\dot D_A-\dot D_B\|_\infty\leq\varepsilon(\tfrac52L+\tfrac{25}{8}L^2).$$
At $t=\log2$, the target gap remains greater than .09. A midpoint depth record and its derivative are within $\eta$ of both preparations. The grid illustrates the bounds; the covariance argument in the appendix certifies the full interval.''',
       "table(result, 'near_costs', output)\nfigure(result, 'resolution', output)",
       r'''*Figure 1. The exact model is evaluated at 2,001 times. Dashed lines are continuous-interval bounds, not fitted envelopes. A common noisy record leaves target ambiguity even though the costs are unequal.*'''),
      ('Small prior mass can hide a fixed cost origin',r'''Now keep costs $(0,1,2)$ and target costs zero and two. Compare
$$p^A=((1-\varepsilon)/2,(1-\varepsilon)/2,\varepsilon),\quad
p^B=(\varepsilon,(1-\varepsilon)/2,(1-\varepsilon)/2).$$
The target difference at $\log2$ tends to $1/3$ as $\varepsilon\downarrow0$. Both positive-prior preparations start at $(1+\varepsilon)/2$ and tend to target probability 1.

We reproduce all six manuscript depth rows on **100,001 equally spaced times per interval**. Endpoint gaps and sampled maxima are reported separately. With $\rho=2\varepsilon/(1-\varepsilon)$,
$$C_D(L)=L^2+\tfrac94[(L-1)e^L+1],\quad C_{\dot D}(L)=L(2+\tfrac94e^L)$$
give rigorous sup-norm bounds $\rho C_D$ and $\rho C_{\dot D}$.''',
       "table(result, 'horizon_gaps', output)",
       r'''At $\varepsilon=10^{-6}$, the endpoint depth gaps at horizons 4 and 8 are approximately .000329377 and .041470561. Their corresponding depth bounds are about .000773576 and .094032771. These are different quantities. A fixed preparation pair need not remain indistinguishable as the observation horizon grows.'''),
      ('Exact gaps, rigorous bounds, and asymptotic predictions',r'''The appendix establishes, in the **joint regime** $L\to\infty$ and $\rho e^L\to0$,
$$D_B(L)-D_A(L)\sim\rho(L-1)e^L,\qquad
\dot D_B(L)-\dot D_A(L)\sim\rho Le^L.$$
The appendix also controls the late interval uniformly and bounds the early interval separately. It thereby establishes the stronger sup-norm equivalents $\|D_A-D_B\|_\infty\sim2\varepsilon Le^L$ and $\|\dot D_A-\dot D_B\|_\infty\sim2\varepsilon Le^L$. The rigorous horizon bounds divided by the true sup gaps tend to $9/4$. This implies the matching-order statement for this family.

To approach the regime explicitly we take $\varepsilon=e^{-L}/L^2$. The table retains $\rho e^L$ so the regime can be checked. A separate 20,001-point grid illustrates the sup-norm equivalents and the $9/4$ bound ratio; its maxima remain sampled maxima. The sufficient mass table separately evaluates $\varepsilon\leq\eta/(C(L)+\eta)$ for fixed record tolerance.''',
       "table(result, 'asymptotic_regime', output)\nfigure(result, 'asymptotic', output)\ntable(result, 'asymptotic_suprema', output)\ntable(result, 'sufficient_mass', output)",
       r'''*Figure 2. Ratios of exact endpoint gaps to asymptotic predictions approach one along the stated joint-limit path. The appendix establishes the asymptotics; these finite numerical examples illustrate them.*

The mass scale $e^{-L}/L$ has matching orders within this preparation family and regime. It is not a universal threshold for other preparations. Fixing epsilon and sending L beyond its crossover would leave the regime.'''),
      ('Keep tiny priors visible in the calculation',r'''For $u=e^{-t}$, let $A=u^2/(1+u)$, $B=1/[u(1+u)]$, and $H=\log(1+\rho B)-\log(1+\rho A)$. Exact differences are $tH'-H$ and $tH''$. The implementation evaluates the logarithms with log-add-exp and their derivatives with bounded logistic weights. It forms $\log\rho$ without multiplying a subnormal epsilon by two.

The checks compare direct Gibbs subtraction at ordinary scales with a separate 90-digit calculation at tiny scales, including the smallest positive binary64 prior. A supplied zero prior is rejected; it changes occupied support. The global depth formulas use log-sum-exp and never take a logarithm of an already underflowed posterior.''',
       "table(result, 'tiny_prior_checks', output)",''),
      ('Unresolved clusters preserve an ambiguity',r'''A coarsened vector $\bar d$ is a proof construction; the supplied cost model remains $d$. If $\|d-\bar d\|_\infty\leq\varepsilon$, both vectors lie in a common width $W$, and the two priors have equal coarse-level masses, then
$$B_D=\varepsilon\kappa^2L^2W,\qquad B_{\dot D}=\varepsilon\kappa^2L(2W+\kappa LW^2).$$
At target time $\tau$, the surviving target gap is at least $[\Delta_\tau-\varepsilon\kappa\tau]_+$. The cat construction supplies compensating transfers across two clusters, so it also matches the initial target probability.

For a single cross-target pair, the manuscript's midpoint transfer need not match that extra initial observation. A positive candidate-mass floor permits only transfers that leave both candidates above the floor. These constraints belong to the ambiguity construction, not merely to its numerical solver.''',
       "table(result, 'cluster_bounds', output)",''),
      ('A positive mass floor gives a computable certificate',r'''For known distinct costs, a whole-level target, and **both** level-mass vectors at least $\alpha$, define $E_{ik}=e^{-\kappa ihc_k}$, $T_0=(K-1)h\leq L$, $C_E=\|E^{-1}\|_\infty$, and $B_L=\kappa W(1-\alpha)e^{-\kappa\delta L}/\alpha$.

The weighted estimate is
$$|q_{T,m}(\tau)-q_{T,\widetilde m}(\tau)|\leq
\min\{1,(C_E/\alpha)(e_D+T_0B_L)\}.$$
Keeping the weights in numerator and denominator gives $|\Delta q|\leq\|\Delta m\|_\infty/\alpha$, removing the unnecessary factor $K$. The cost dependence remains through $C_E$.

The worked values are costs $(0,1,2)$, $\alpha=.1$, $L=20$, $h=1$, $\kappa=1$, and fitted-record tolerance $10^{-6}$, so $e_D=2\cdot10^{-6}$. An independent Lagrange-polynomial calculation checks the matrix inverse norm.''',
       "table(result, 'certificate', output)",
       r'''The resulting bound is approximately **.0003204053**, below .000321. Short-horizon certificates may be vacuous even with exact records. The compact-family continuity result and this conservative explicit certificate answer different questions. A grid of admissible mass pairs also checks the revised weighted inequality directly; it does not replace the proof.''')],
      'Exact identification, stable recovery, and a quantitative certificate are distinct achievements. Near costs and vanishing mass give two different obstructions. The certificate avoids an unnecessary dimension factor, while the vanishing-mass asymptotics establish matching orders only in the stated family and joint regime. All plotted maxima remain sampled maxima unless paired with an analytic interval bound.')

    build(4,'Continued consultation and partial evidence',
      'How much does a retained route help when only a few consultations remain? A reader who does not know who attacked whom may still know where to look.\n\nWe compare route and filler records, two encoders with equal route information, and wrong-source clues that inform the answer without locating its source. Exact fractions and a separate adaptive policy recursion make the reversal inspectable.',[
      ('A route bit and a filler bit',r'''Let the decisive source $C$ be uniform on four locations, the target direction $\Theta$ a fair bit, and filler $U$ an independent fair bit. The route record is $\lfloor C/2\rfloor$; the filler record is $U$. Both records carry one bit about the input and zero bits about the current target.

One addressed source probe either reveals the target with a recognizable hit flag or returns a common failure symbol. The observer retains subsequent outcomes. With two probes, the route record searches its pair completely; the filler record can cover only two of four possible locations.''',
       "table(result, 'route_filler', output)",
       'Conclusive retrieval is 1 versus 1/2. Forced-answer accuracy adds guessing on unresolved trials and is 1 versus 3/4. Counting correct guesses as discovered sources would erase the distinction being tested.'),
      ('The shape of the unresolved sets matters',r'''For a deterministic encoder of a uniform route, let $n_r$ be its fiber sizes. The optimal conclusive-retrieval probability with budget $B$ is
$$P_q^*(B)=N^{-1}\sum_r\min\{B,n_r\}.$$
The two manuscript encoders have sizes $A=(1,1,3,3,4,4)$ and $B=(2,2,2,2,2,6)$. Both have six labels, 16 routes, and entropy $3-\frac38\log_2 3$ bits. The coverage curve nevertheless differs.

The implementation enumerates all distinct all-failure schedules for fibers up to size six. It also enumerates every set partition through six sources and checks the optimum $\min(1,MB/N)$ over encoders with at most $M$ labels.''',
       "table(result, 'budget_curves', output, limit=14)\nfigure(result, 'budgets', output)",
       r'''*Figure 1. Left: conclusive discovery changes preference between budgets two and three. Right: independent 3/4-correct wrong-source clues improve final answer accuracy but preserve the direction of the reversal.*

At budget two, A covers $10/16$ and B $12/16$. At budget three, A covers $14/16$ and B $13/16$. The increments $N[P(b)-P(b-1)]$ count fibers of size at least $b$; the checks recover each size histogram from its curve. Equal entropy does not determine these unresolved sets.'''),
      ('Wrong-source clues can improve the answer without repairing the route',r'''On each distinct miss, observe the next bit in a common experiment about $\Theta$. Here the bits are independent given the target and correct with probability $3/4$. Repeats return cached responses. The miss likelihood depends on the target but not on the source location, retained label, or probed address.

Let $e_B$ be Bayes error after $B$ clues alone. The manuscript gives
$$\operatorname{Err}_q^*(B)=e_B[1-P_q^*(B)].$$
For a fair target, a binomial majority calculation gives $e_2=1/4$ and $e_3=5/32$. A second implementation enumerates all evidence strings. A third uses posterior Bellman recursion, comparing a possible-route probe, a known-wrong outside probe, and stopping, without using the coverage formula.

The boundary sweep includes fair and one-third target priors, uninformative clues, perfect clues, zero budget, and complete coverage on up to four possible routes.''',
       "table(result, 'channel_boundaries', output, limit=12)",
       r'''The exact accuracies are $29/32<15/16$ at budget two and $251/256>497/512$ at budget three. The recursion agrees. General conditionally dependent sequential experiments remain covered by the manuscript proof; this executable family uses iid binary clues. If clues alone determine the target, their zero Bayes error removes the accuracy difference.'''),
      ('A different response channel changes the answer',r'''Two counterexamples locate the assumptions. With three sources and two probes, a miss that identifies the decisive route guarantees the next hit. It supplies route information excluded by the preceding model. With two sources and one probe, an unflagged hit returning the target and an unflagged miss returning its opposite yield no target information for a fair prior.

The table states these finite channels separately. Neither is substituted into the route-blind, recognizable-hit formula.''',
       "table(result, 'channel_counterexamples', output)",''),
      ('Continued access also exposes missing dynamical state',r'''Condition on retained label zero and use the common probe order 0,1,2,3. Independent exponential waiting times with rate $\lambda=1$ produce a Poisson opportunity count $N_t$. The route preparation averages $\Pr(N_t\geq k)$ for $k=1,2$; the filler preparation averages it for $k=1,2,3,4$.

A successful transcript reveals the fair target and a failed transcript leaves it fair. Transcript information in bits therefore equals success probability. The independent comparison uses gamma waiting-time CDFs for the kth opportunity.''',
       "figure(result, 'poisson', output)",
       r'''*Figure 2. Both preparations begin with zero target information and approach one bit. Their initial velocities are 1/2 and 1/4 bit per model-clock unit. The scalar information state and clock alone omit the retained route belief.*

This clock is a constructed access schedule, not a model fitted to human serial search. The continuation intersection check likewise concerns only the declared finite source operations.''')],
      'A retained record can organize the next operation even when it does not change the present answer posterior. Source discovery, answer accuracy, and transcript information are evaluated under explicit channels. Matching entropy leaves the budget-dependent value unresolved; adding answer clues preserves the reversal while route-revealing responses change the problem.')

    build(5,'Analytic and mechanism constructions',
      'What does a rising access curve identify, and what becomes testable when the model supplies a clock, an analytic certificate, or shared conditions? The same curve can reflect several mechanisms.\n\nWe distinguish the tanh-onset kinetic trajectory from the logistic analytic extremal, calculate the three-observation Pick obstruction, follow cue acquisition and loss, and reproduce the manuscript\'s completion and shared-preparation comparisons.',[
      ('A rate multiplier is different from a completion probability',r'''The kinetic branch specifies $\Gamma(t)=\gamma\tanh(ct)$, with $c^{-1}$ an onset timescale and $\gamma$ the late-time gap rate. Starting from zero normalized completion,
$$F_\gamma(t)=1-\cosh(ct)^{-\gamma/c},\qquad f_\gamma(t)=\gamma\tanh(ct)[1-F_\gamma(t)].$$
When interpreted as a completion CDF, the hazard is $f/(1-F)=\Gamma$. A graded access variable requires its own observation model. We compare the formula with an independently integrated remaining-gap ODE and integrate its density by quadrature.

Threshold times use $t_\alpha=c^{-1}\operatorname{arcosh}((1-\alpha)^{-c/\gamma})$. The code verifies each returned time by substitution.''',
       "figure(result, 'kinetics', output)\ntable(result, 'thresholds', output)\ntable(result, 'inverse_sensitivity', output)",
       r'''*Figure 1. The tanh rate multiplier, integrated completion, and logistic probability are labeled as separate objects. Their common visual saturation does not make them the same model.*

Pathwise inverse recovery divides by both the remaining gap and the envelope. The sensitivity table shows why onset and near-saturation are fragile. The numerical derivative check uses an interior interval. A regular field $2(1-S)$ has a finite ceiling coefficient 2, while $\sqrt{1-S}$ gives a diverging coefficient; the latter lacks the differentiability hypothesis of the regular-gap result.'''),
      ('A Gibbs model supplies a strip, not just a curve',r'''For nonempty target and complement, let $U(z)=\sum_{i\in T}p_i e^{-\kappa zd_i}$ and $V(z)=\sum_{j\notin T}p_j e^{-\kappa zd_j}$. Their centered probability is $g=(U-V)/(U+V)$. With $\Delta=\max_{i\in T,j\notin T}|d_i-d_j|>0$, the certified strip half-width is $a=\pi/(2\kappa\Delta)$.

The manuscript proves $\operatorname{Re}(U\overline V)>0$ throughout that strip, giving $|g|<1$ and the real bound $|\dot q|\leq\kappa\Delta q(1-q)$. The table evaluates a 61-by-51 complex grid strictly inside each certified strip and separately checks the real derivative formula. The grid illustrates the theorem; it cannot certify global holomorphy.

Common costs within each group attain the calibrated speed ceiling. The four equal-prior costs $(0,1,1,2)$ with the first two in the target instead cancel a common factor and give $q=1/(1+e^{-t})$ at half their cost-certified ceiling.''',
       "table(result, 'strip_checks', output)\ntable(result, 'hidden_factor', output)",
       r'''Adding a common hidden cost distribution preserves the logistic target while changing depth. Direct full-distribution evaluation agrees with the sum of hidden KL and binary KL. The table varies the hidden range; certificate slack grows as $1+W/\delta$. Logistic output alone therefore need not saturate the width certified by the full cost specification. The general proportional-translation characterization remains an analytic result.'''),
      ('Three individually plausible observations can fail jointly',r'''Take strip half-width $a=\pi/4$, $h=\operatorname{atanh}(1/2)$, origin $t_c=h$, times $(0,h,2h)$, and target values $(11/40,1/2,11/20)$. The transformed nodes are $x_i=\tanh[\pi(t_i-t_c)/(4a)]=(-1/2,0,1/2)$ and $g_i=2q_i-1=(-9/20,0,1/10)$.

The Pick matrix is $P_{ij}=(1-g_i g_j)/(1-x_i x_j)$. We construct it from the exact rational nodes and values, rather than enter the printed matrix as data. All pairwise principal minors are positive, but the full determinant is negative. Floating eigenvalues independently check that sign.''',
       "table(result, 'pick_matrix', output)\ntable(result, 'pick_checks', output)",
       r'''The exact determinant is $-1243/187500$. Under $\kappa\Delta\leq2$, this excludes the calibrated Gibbs class for these exact observations. Pairwise timing compatibility misses the joint obstruction. Finite-sample rejection would need uncertainty regions; these points are a constructed exclusion, not a human data fit.

The suite also evaluates the real-speed-cap witness $r(t)=(2t+\sin t)/3$, $q=(1+\tanh r)/2$: it attains the real cap at zero but has nonaffine log odds. A real cap does not supply the analytic rigidity premise. Conversely, matched logistic and shifted-tanh formulas are numerically identical; relabeling them does not create two mechanisms.'''),
      ('Cue timing depends on what remains available',r'''A persistent budget increment at cue time $u$ contributes $\delta[1-e^{-k(T-u)}]$ by deadline $T$. Earlier availability permits more acquisition. A bounded cue instead follows
$$\dot p=a\mathbf1_{[u,u+w]}(1-p)-bp,\qquad p(0)=0.$$
Its final possession is $a(1-e^{-(a+b)w})e^{-b(T-u-w)}/(a+b)$. We use $a=1,w=1,T=5$ and loss rates 0 and .2, integrating exposure and post-cue loss as separate ODE intervals. The persistent contribution is checked by an independent arrival-weighted integral.

A cue ending before a stipulated boundary with retention factor $\rho=1/2$ receives that additional factor if no acquisition follows. The table includes this conditional outcome.''',
       "figure(result, 'cue', output)\ntable(result, 'cue_timing', output)",
       r'''*Figure 2. The persistent schedule favors earlier availability. Shifting a bounded pulse has no final effect without loss and favors later exposure with loss. These contrasts change the availability schedule explicitly; they do not infer a mechanism from a clause-local empirical benefit.*'''),
      ('One completion distribution can have two mechanisms',r'''For the tanh-onset survival $Q$, density $f$, and an independent exponential stage of rate $\beta$, the uniquely required initiation density is
$$g_{\gamma,\beta}=f+f'/\beta
=\gamma Q\{h[1-(\gamma/\beta)h]+(c/\beta)(1-h^2)\},\quad h=\tanh(ct).$$
It is admissible when $\beta\geq\gamma$. We integrate it over the half-line, then independently convolve it with the exponential density at five times. A subcritical beta gives a negative tail value and is rejected as a probability density.

The same initiation law cannot serve two distinct gamma values at fixed c: its required initial derivative is $\gamma c$. A finite-difference check reproduces that diagnostic. The general measure-level argument remains in the appendix.''',
       "table(result, 'completion_decomposition', output)",
       'A rising hazard and a random initiation followed by exponential completion can have exactly the same single-condition CDF. More deadlines on that same CDF do not resolve the mechanism. A justified shared-initiation restriction across conditions adds a different observation requirement.'),
      ('Three conditions test a shared-component restriction',r'''For two common completion components $K_0,K_1$, changing only mixture weights makes three curves affinely collinear. Their difference ratio is constant. The fixed-c kinetic curves with $\gamma=c,2c,3c$ instead give ratio $1+\sech(ct)$.

At times where $\sech(ct)=3/4$ and $1/4$, the cross-product contrast is exactly $9/512$. The implementation evaluates that value with fractions and checks a separate two-component mixture control, whose contrast is zero. This applies the explicit shared-component restriction discussed in the manuscript, not every possible repair model.''',
       "figure(result, 'mixture', output)\ntable(result, 'mixture_contrast', output)",
       r'''*Figure 3. Three kinetic completion curves have a time-varying difference ratio. The exact contrast supplies a division-free comparison. A common response delay preserves the full-distribution separation but need not preserve this numeric contrast at the original two times.*'''),
      ('Separate acquisition from loss with shared-rate preparations',r'''If two separated preparation trajectories obey $\dot p=a(1-p)-bp$ with common rates, their difference $d=p_A-p_B$ gives $s=-\dot d/d=a+b$, then $a=\dot p_B+sp_B$ and $b=s-a$. Both recovered rates must be nonnegative.

We integrate three preparations from initial probabilities .2, .7, and .4 under acquisition .6 and loss .3. Central numerical derivatives recover the rates on the interior; the third trajectory checks the constant difference ratio. An expanding-difference example fails nonnegativity. Manipulations that change subsequent access cannot simply be treated as shared-rate preparations.''',
       "table(result, 'two_preparations', output)\ntable(result, 'ceiling', output)",
       'The calculation states the additional observations needed to separate acquisition and loss. An uncalibrated affine response may identify turnover without identifying the two components. No new role-binding experiment or participant-level estimate is introduced here.')],
      'The kinetic, analytic, and measurement constructions constrain different objects. The companion reproduces explicit examples, exact matrices, and finite numerical comparisons. Global rigidity, interpolation, deconvolution uniqueness, and general cross-condition impossibility remain mathematical proofs. The empirical companion and prospective protocols retain their separate evidentiary roles.')

def application_sections(index):
    if index==2:return [
      ('What a timed semantic answer tells us about completion',r'''Suppose a reader answers a role-relation question at one assigned delay. A correct answer may reflect completion or guessing; a completed relation can still be followed by a lapse. The specified response model is
$$p=g+(1-\ell-g)F,$$
where $F$ is completion probability, $g$ is guessing probability, and $\ell$ is lapse probability. These are constructed response-calibration examples, distinct from Gibbs interpretation-policy probabilities.

With zero lapse, $F=(p-g)/(1-g)$. It increases with $p$ and decreases with $g$: the derivatives are $1/(1-g)>0$ and $(p-1)/(1-g)^2\leq0$. The corners therefore certify the entire feasible interval. We also substitute the endpoint witnesses back into the response equation, independently of interval construction.''',
       "table(result, 'completion_intervals', output)",
       r'''Exact $p=.8$ with $g\in[0,.2]$ gives $F\in[.75,.8]$. Allowing $p\in[.78,.82]$ gives $F\in[.725,.82]$. Both support the claim $F\geq.7$. The second interval has width .095, so its endpoints rule out one estimate with uniform absolute error .02; the midpoint's worst error is .0475.

For $g=.8$, $\ell=.2$, the response coefficient is zero. Every completion value produces $p=.8$. A different exact response probability, such as .7, makes this fixed response model infeasible. Coverage of a response band transfers conditionally on the calibration and response-model restrictions; a single observed proportion is not itself an exact response probability.'''),
      ('Report the conclusion that the feasible family supports',r'''The target and admitted parameters determine the feasible family. A certified interval can support a threshold even when no unique latent state is recovered. Separated feasible witnesses establish a different conclusion from a loose upper bound. The following outcomes keep those distinctions explicit.''',
       "table(result, 'application_outcomes', output)",
       'An empty family rejects the joint observations and assumptions. A failed optimizer or a loose certificate leaves the calculation unresolved. Sampled extrema alone do not certify a global feasible range. Uncertain Gibbs masses, costs, or clocks must remain variables in that family; substituting their estimates into an exact-mass calibration theorem does not propagate their uncertainty.')]
    if index==3:return [
      ('From measurement units to a depth-error budget',r'''What precision would an assigned-opportunity measurement curve need before a depth certificate is useful? The manuscript's conditional observation model is
$$Y(t)=a+bD(t)+r(t)+\xi(t),\qquad \widehat D=(Y-\widehat a)/\widehat b.$$
Here $r$ is observation-model discrepancy and $\xi$ is error in the estimated mean curve. Assume $0\leq D\leq D_{\max}$, $\|r\|_\infty\leq\delta_{\rm obs}$, $\|\xi\|_\infty\leq\eta_Y$, $|a-\widehat a|\leq\eta_a$, $|b-\widehat b|\leq\eta_b$, and $\widehat b\geq b_{\min}>0$. Then
$$\eta_D=\frac{\eta_Y+\delta_{\rm obs}+\eta_a+\eta_bD_{\max}}{b_{\min}}$$
bounds the reconstruction error throughout the declared window. The numerator terms have measurement units: mean-estimation error, model discrepancy, intercept uncertainty, and slope uncertainty times the dimensionless depth bound. The positive slope floor has measurement units per unit depth; division converts the budget to depth units.

We generate a true Gibbs depth for masses $(.2,.4,.4)$ and costs $(0,1,2)$ over $[0,20]$. Its depth is bounded by $D_{\max}=-\log(.2)$. Set $a=1$, $\widehat a=.999$, $b=2.002$, $\widehat b=b_{\min}=2$, $r=.003\sin t$, and $\xi=.004\cos(2t)$. Both calibration errors are nonzero. Direct reconstruction is compared with the bound and with the separately evaluated error decomposition.''',
       "table(result, 'observation_budget', output)\ntable(result, 'measurement_curve', output, limit=6)",
       r'''The sinusoidal errors satisfy their allowances on the entire interval; the displayed maximum is sampled, while the lemma supplies the continuous bound. This calculation does not establish that reading time or ERP amplitude measures psychological depth. A finite observation grid needs an independently justified interpolation allowance. Depth precision alone supplies no derivative-error bound. Probabilistic coverage must hold on the joint calibration, discrepancy, and mean-estimation event.'''),
      ('Two measurement budgets and an explicit admissible fit',r'''Use the whole zero-cost level as target, known costs $(0,1,2)$, clock 1, level-mass floor .1, horizon 20, and interpolation spacing 1. With known $a=1,b=2$, choose constant discrepancy and mean-estimation error, each half a total measurement budget $M$.

For the true masses $m=(.2,.4,.4)$, the generated measurement is $Y=1+2D_m+M$, hence $\widehat D=D_m+M/2$ for every time. Supply the reconstructed vector $\widetilde m=(.2,.4,.4)$ explicitly. Both vectors satisfy the floor, and its continuous fit error is exactly $M/2$, justified by this identity as well as checked on a grid. Thus $\eta_D=M/2$ and the triangle-inequality input is $e_D=2\eta_D$. These are admissible constructed reconstructions, not an estimate obtained from human observations.''',
       "table(result, 'measurement_certificates', output)",
       r'''For $M=2\cdot10^{-6}$, the certificate is below .000321 and meets the requested .001 accuracy. For $M=2\cdot10^{-4}$, it is approximately .03091 and fails to establish that accuracy. This loose sufficient bound does not prove recovery impossible. In this particular construction the two mass vectors are identical, so the actual target error is zero: a useful demonstration of the distinction between a certificate and the error it bounds. Upper-bound displays are rounded outward; machine-readable tables retain full precision.'''),
      ('Apply this to your own model',r'''Enter your candidate labels, costs, and target membership. The animal target divides cost levels, while the cat-only target is a whole-level event. The executable wrapper checks eligibility before evaluating a certificate. Here alpha is a floor on total level masses, not a claim about participant priors.''',
       "from semantic_access.gibbs import cost_levels\nfrom semantic_access.measurement import eligible_certificate\nlabels = ['cat', 'rat', 'car', 'cow', 'cup']\ncosts = [0, 1, 1, 2, 2]\ntargets = [('cat only', [1, 0, 0, 0, 0]), ('animal', [1, 1, 0, 1, 0])]\nalpha, horizon, spacing, pair_depth_error = .1, 20, 1, 2e-6\nassert len(labels) == len(costs), 'Supply one label per candidate.'\nown_groups = []\nfor name, target in targets:\n    assert len(target) == len(costs), 'Supply one target indicator per candidate.'\n    groups = cost_levels(costs, target)\n    mixed = any(group['mixed'] for group in groups)\n    bound = None\n    if mixed:\n        print(name + ': mixed levels; semantic calibration needs known costs, clock, and total level masses.')\n    else:\n        certified = eligible_certificate(costs, target, alpha=alpha, L=horizon,\n                                         h=spacing, eD=pair_depth_error)\n        bound = certified['bound']\n        import math\n        print(name + ': target-error upper bound: ' + str(math.ceil(bound * 1e9) / 1e9))\n    for group in groups:\n        own_groups.append(dict(target=name, cost=group['cost'],\n            candidates=', '.join(labels[i] for i in group['indices']), mixed=group['mixed'],\n            route='Semantic calibration with known level masses' if mixed else 'Whole-level certificate',\n            target_error_bound=bound))\nresult.tables['own_model_groups'] = own_groups\ntable(result, 'own_model_groups', output)",
       r'''Change labels, costs, target membership, horizon, floor, and justified depth-error inputs to match a declared model. Recheck the branch after every change. The whole-level certificate requires both true and reconstructed level masses above the floor and a justified continuous-history discrepancy. Mixed-level calibration assumes total level masses are known exactly; uncertain masses must instead be carried through the feasible-family analysis. Numerical inputs do not by themselves establish an empirically calibrated linguistic model.'''),
      ('Exercise the weighted inequality below the unit bound',r'''The earlier .1 mass grid checks valid but often uninformative bounds. We additionally transfer $10^{-5}$, .001, or .02 between nearby masses, including vectors at or just above the .1 floor. Four nontrivial whole-level targets are evaluated at six times. Direct ratios of weighted sums are compared with $\|m-\widetilde m\|_\infty/.1$; every new bound lies strictly between zero and one.''',
       "table(result, 'informative_mass_pairs', output, limit=8)",
       'The full table reports all 36 nearby-pair/target cases, the largest observed target difference, the slack, and the error-to-bound ratio. These checks exercise the informative regime; the weighted-sum argument supplies the general inequality.')]
    if index==4:return [
      ('A route-disclosing miss changes the next action',r'''With three routes, a fair binary target, and two probes, the first probe is route zero. A hit returns the target. A miss returns the hidden route through the declared observation channel. The policy selects its second probe using only that disclosure, and decodes the target only from a hit. Enumerating all six route/target states checks both target values.''',
       "table(result, 'route_disclosure_policy', output)",
       'All six transcripts recover their target. Deliberately corrupting the disclosed route or flipping the decoded target breaks the check. The adjacent route/filler comparison is also computed by enumerating source, target, and filler states, with a fixed zero guess after unsuccessful probes. For prospective human studies, see the [protocol guidance](../README.md#protocol-guidance) for the manuscript table “Claims and comparisons in the role-binding protocol”; these finite calculations do not validate that experiment.')]
    return []

def editable_calibration_section():
    return ('Apply this to your own calibration model',r'''Suppose a declared interpretation model has four cost levels, each containing one target and one nontarget candidate. Its depth history retains the four total masses but loses the target allocation within each level. Four exact probability observations can supply those allocations when the costs, clock, and total masses are known.

The next input cell is editable: change the candidate labels, costs, positive normalized prior, target membership, and observation times without editing `experiments.py`. These are stipulated model inputs and exact synthetic probability observations, not binary trial outcomes. The supplied prior generates the observations and the known total level masses; its target allocations are withheld from the inverse and used only for comparison afterward.

`recover_synthetic_target` groups candidates with `cost_levels`, generates observations with `evaluate`, and calls `invert_calibration` with the known masses and pure-level contributions. One distinct observation time per mixed level is required. It then evaluates the recovered allocations with `calibration_matrix` on a new grid and compares them with direct candidate-level probabilities.''',
    ["""# Editable model inputs: candidate order is shared by these five lists.
candidates = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H']
costs = [0, 0, 0.7, 0.7, 1.9, 1.9, 3.2, 3.2]
prior = [0.05, 0.10, 0.08, 0.12, 0.10, 0.15, 0.12, 0.28]
target = [True, False, True, False, True, False, True, False]
times = [0, 0.4, 1.3, 2.8]
kappa = 1.0""",
    """import numpy as np
from semantic_access.gibbs import recover_synthetic_target
assert len(candidates) == len(costs), 'Supply one label per candidate.'
evaluation_times = np.linspace(0, 4, 81)
cal = recover_synthetic_target(costs, prior, target, times, evaluation_times, kappa)
result.tables['editable_groups'] = [
    dict(cost=g['cost'], candidates=', '.join(candidates[j] for j in g['indices']),
         mixed=g['mixed'], known_total_mass=cal['masses'][i],
         supplied_target_mass=cal['supplied_allocations'][i], recovered_target_mass=cal['allocations'][i])
    for i, g in enumerate(cal['groups'])]
result.tables['editable_observations'] = [dict(time=t, exact_probability=q)
    for t, q in zip(times, cal['observations'])]
result.tables['editable_trajectory'] = [dict(time=evaluation_times[i],
    direct=cal['direct'][i], reconstructed=cal['reconstructed'][i])
    for i in range(0, len(evaluation_times), 20)]
np.testing.assert_allclose(cal['allocations'], cal['supplied_allocations'], atol=1e-11, rtol=0)
np.testing.assert_allclose(cal['reconstructed'], cal['direct'], atol=1e-11, rtol=0)
table(result, 'editable_groups', output)
table(result, 'editable_observations', output)
table(result, 'editable_trajectory', output)
print(f"Maximum trajectory error over 81 new times: {max(abs(cal['reconstructed']-cal['direct'])):.3g}")"""],
    r'''All four levels are mixed in the supplied example. The recovered target masses are .05, .08, .10, and .12, and the target trajectory agrees at the new evaluation times. This comparison exercises a different cost specification from the cat example.

An empirical application must independently establish its candidate family, cost and clock scales, target membership, level masses, and the calibration of reported probabilities. Estimated masses or noisy probabilities require their uncertainties to be carried through the analysis. Closely spaced costs or poorly placed times can make the numerical inverse sensitive even when exact identification holds. The helper supports edited inputs within these stated assumptions; it does not infer those assumptions from data.''')

if __name__=='__main__':main()
