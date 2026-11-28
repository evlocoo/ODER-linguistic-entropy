# Verification and reproduction

The saved notebooks were executed in five fresh kernels using Python 3.11.5 on Windows, from a clean local checkout with a newly created virtual environment and the declared dependencies. All 45 code cells completed in 25.0 seconds. The full test, verification, notebook, comparison, export, and path-check sequence took 38.3 seconds, excluding installation. All 45 reference tables matched, all nine figures matched pixel for pixel, and tracked files remained clean. The commands and results are recorded in [reproduction.json](reports/reproduction.json); dependency versions are listed below.

## Scientific inputs and source

Inputs are stipulated constructions in `semantic_access/experiments.py`, `semantic_access/applications.py`, and the editable input cell in Notebook 2. No participant data or restricted source collection is included. Computational companion to Linguistic ODER: A Theory of Semantic Access, version 3.0.0. The coverage map identifies the worked measurement routes and exact known-mass calibration examples. Experimental stages and prospective protocol comparisons are methodological guidance only. The manuscript itself stays outside this companion.

## Computed checks

| Notebook | Records | Independent comparisons |
|---|---:|---|
| Semantic access and retained distinctions | 17 | Candidate-level KL versus grouped costs; exact fractions versus Gibbs probabilities; flux quadrature and numerical derivatives. |
| Calibration and measurement design | 64 | Exact rational solve versus normalized numerical inversion; error-box vertices; direct optimization; response-equation endpoint substitution and monotonicity. |
| Resolution and unstable recovery | 85 | Stable gaps versus direct KL/variance and 90-digit derivatives; Lagrange coefficients versus inverse norm; direct affine reconstruction; continuous fit identity; informative nearby mass pairs. |
| Continued consultation and partial evidence | 264 | Evidence-string enumeration versus binomial error and Bellman recursion; exhaustive source states and route-disclosure transcripts; broken-channel and decoder controls. |
| Analytic and mechanism constructions | 78 | Closed trajectories versus ODE integration; density and convolution quadrature; exact Pick determinant versus eigenvalues; exact mixture contrast and shared-rate inversion. |

These are 508 verification records; they are not independent experiments or unit tests. [The report](reports/verification.json) records domains, tolerances, residuals, shapes, and failures. Separately, 28 unit tests cover input domains, probability feasibility, shape rejection, explicit scalar comparison, nonfinite diagnostics, optimizer-location drift, target eligibility, and broken disclosure/decoding. The editable calibration example additionally asserts allocation and trajectory agreement with independent direct evaluation. Its four mixed levels recover target masses .05, .08, .10, and .12; these executable assertions are separate from the 508 fixed-suite records. The added unit tests exercise that example, changed pure-level inputs and clock, invalid observation times, and retained assertion diagnostics. A notebook regression also changes candidate labels and cost levels to check that the editable certificate table follows its inputs. Unexpected discrepancies cause a nonzero verifier exit.

Discrete constructions use fractions or symbolic rationals. Ordinary floating comparisons typically use absolute tolerance 1e-11; record-gap comparisons use 3e-14, ODE and optimum-objective comparisons 2e-10, and numerical derivatives use their recorded method-specific tolerances. The six-decimal manuscript table uses 5.1e-7. High-precision endpoint checks use relative scale 2e-12 with an absolute floor of 1e-300. Displayed upper bounds round outward; CSV values retain full precision.

The six vanishing-mass examples use 100,001 points each. The asymptotic sequence uses epsilon = exp(-L)/L² at L = 4, 8, 12, 20, 40, 80, including 20,001-point sampled suprema. The appendix establishes the continuous limits. The weighted inequality retains 3,888 coarse mass-pair/target cases at four times and adds 36 nearby-pair/target cases at six times. All new bounds lie strictly between zero and one; the CSV reports errors, slack, and error-to-bound ratios. Masses include the .1 floor and .1001 just above it.

The affine observation example uses nonzero calibration errors. The two certificate examples provide the measurement curve, admissible true and reconstructed masses, and a continuous fit identity. Their certificate values are approximately .00032040533 and .03090579176. Completion intervals are certified by derivative signs and endpoint witnesses, not grid extrema. A loose bound, separated witnesses, and an empty feasible family are recorded as different outcomes.

## Reference comparisons

`compare_reference.py` compares 45 freshly computed tables after calculation. Reference files are never scientific inputs. Shapes, labels, identifiers, integer values, and exact fraction strings remain exact; ordinary floating columns use absolute tolerance 1e-10 and relative tolerance 1e-9.

For `02/sampling_design.csv`, only `numerical_time` uses a different rule: the candidate must lie in (0, horizon], and its objective value must agree with the analytic optimum within 2e-10. Coordinate differences remain diagnostics. This addresses platform variation in that declared scalar optimization without relaxing other columns. Failure reports retain assertion messages and identify the table, column, affected rows, values, difference, and tolerance where applicable. Focused tests accept a 2.7e-8 coordinate perturbation and reject bad objectives, invalid candidates, changed analytic times, labels, and shapes.

## Artifacts and scope

The package contains five executed notebooks, matching offline HTML editions, 45 reference CSV tables, nine PNG figures, reusable modules, runners, tests, and concise documentation. The manuscript is distributed separately. Generated runs belong in the ignored `outputs/` directory.

The [coverage map](reports/source_to_computation_map.csv) includes the observation lemma, worked depth route, response intervals, and outcome guidance. Historical spectral/constant-rate artifacts are excluded specifically; current measurement examples are implemented. Empirical analyses remain in the linked empirical companion. The manuscript’s table “Claims and comparisons in the role-binding protocol” is prospective protocol guidance, summarized in README; the notebooks do not implement or validate a human study. General proofs and general sequential-channel results are not claimed as exhaustive simulations.

HTML reads the included MathJax asset. Offline browser checks block HTTP/HTTPS and inspect equations, all principal figures, major tables, openings, conclusions, and local links. [Rendering evidence](reports/rendering.json) and [reproduction evidence](reports/reproduction.json) record the completed checks. Reproduction writes only under ignored outputs directories and preserves the distributed artifacts.

## Find a claimed calculation

The coverage map records exact notebook headings and output paths. Multiple headings or files are separated by semicolons. Each `reference/NN/` file corresponds to a fresh file in `outputs/<run>/NN/`. Some supporting checks, including the logistic/tanh identity, appear only in `reports/verification.json`; their disposition names the check rather than implying a separate result table. The editable calibration assertions run in Notebook 2 and are recorded through successful notebook execution. Empirical analyses and prospective protocols have no executed output paths in this theory companion.

The clean-checkout audit checked all 35 coverage rows against the identified manuscript, validated their notebook headings and output paths, and covered every one of the 45 CSV and nine PNG reference artifacts. Relative documentation links are checked against the distributed files. The empirical DOI resolved successfully, and the linked historical release page was reachable. These source and link checks are separate from the scientific verification count.

## Tested dependencies

The reference run used Python 3.11.5 on Windows. Install the direct dependencies from `requirements.txt`. The full installed package versions below record the tested environment; they are not a second installation command.

```text
asttokens==3.0.2
attrs==26.1.0
beautifulsoup4==4.15.0
bleach==6.4.0
colorama==0.4.6
comm==0.2.3
contourpy==1.3.3
cycler==0.12.1
debugpy==1.8.22
defusedxml==0.7.1
executing==2.3.0
fastjsonschema==2.22.3
fonttools==4.68.0
ipykernel==7.4.0
ipython==9.19.1
ipython_pygments_lexers==1.1.1
jedi==0.20.1
Jinja2==3.1.6
jsonschema==4.26.0
jsonschema-specifications==2025.9.1
jupyter_client==8.10.0
jupyter_core==5.9.1
jupyterlab_pygments==0.3.0
kiwisolver==1.5.1
MarkupSafe==3.0.4
matplotlib==3.11.2
matplotlib-inline==0.2.2
mistune==3.4.0
mpmath==1.3.0
nbclient==0.11.0
nbconvert==7.17.2
nbformat==5.11.1
nest-asyncio2==1.7.4
numpy==2.4.6
packaging==26.4
pandas==3.1.1
pandocfilters==1.5.1
parso==0.8.7
pillow==13.0.0
pip==23.2.1
platformdirs==4.14.8
prompt_toolkit==3.0.53
psutil==7.2.2
pure_eval==0.2.4
Pygments==2.21.0
pyparsing==3.3.3
python-dateutil==4.0.0
pyzmq==27.3.0
referencing==0.37.0
rpds-py==2026.9.1
scipy==1.17.1
setuptools==65.5.0
soupsieve==4.1.3
stack-data==0.6.3
sympy==1.14.0
tinycss2==1.5.1
tornado==6.6.1
traitlets==5.16.1
typing_extensions==4.16.0
tzdata==2026.6
wcwidth==0.9.5
webencodings==0.6.1
```

## Verification carried forward

The version 3.0.0 reproduction results above remain applicable: calculation modules, notebook cells and saved outputs, dependencies, inputs, and reference files are unchanged. Removal of descriptive notebook metadata does not change execution. The notebook generator was checked to reproduce the same cell sources, and relative links and coverage paths were checked after cleanup.
