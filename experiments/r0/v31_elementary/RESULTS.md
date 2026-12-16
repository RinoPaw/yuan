# V3.1 elementary finite-state reference — 2026-12-12

[Frozen protocol](PROTOCOL.md), 5108a774096fd57c23935a32aed886fe6e74106e. Owner continuation after concrete V3.1 h=0 proposal authorizes this scope. No native replacement, new spatial histories, B1/B2, formal seeds, earlier denied operation or independent reviewer. Existing native source unchanged (verified local SHA256 be92d69012673e2d7a38f2881aee87ee2e920f146d79491f9188481f900cca97 and fetched blob d579f1273ded8742583e7ab29db96218ddacd646). Prior V3 static checker SHA256 57eaee7b29c227f484aeb5965421f6dba9b569ab714ea333b0418be64bad17e2.

## Exact enumeration and numerical stationary calculation

L2, four undirected edges, Rbase with no independent bits; R0-bit passive relation state; Rcap adds eighth-slot in-place chemical conversion with contact arm, no bit change; R1-bit adds reversible chemically coupled bit production/consumption. No parameter tuning, h=0. Energy represented by E,K integer components, H=E/20+K log2 (K=0 for Rbase). Bound bits preserved on existing eligible edges, newly eligible contacts start unbound. Square-lattice nearest-neighbor material movement cannot preserve an incident relation by transferring its edge to a new spatial edge (source and destination share no nearest neighbor). Rotation keeps surviving edges. All microchannel identities retained, including parallel anchored bit toggles. 

| arm | states | directed microchannels | DRIVE power iterations |
|---|---:|---:|---:|
|Rbase|14641|252384|9100|
|R0-bit|43553|810912|8900|
|Rcap|43553|819552|10300|
|R1-bit|43553|815232|10200|

Total 2,698,080 directed channel instances, 5,396,160 rate-ratio comparisons across both baths. Reverse key/target/weight bijection, state/bit validity, conservation, stoichiometry, occupied-bit balance and energy component antisymmetry pass. Max log rate-ratio residual 4.44e-16. Equilibrium projected Gibbs L1 discrepancy <=1.117e-16, mean contacts .8581451048863, mean material2.085669209781 and resource1.467336500397 across all arms; lifted mean bound .429072552443. EQ stationarity L1 <=1.620e-16; driven max stationarity L1 9.640523e-12 (threshold 1e-11); max species balance residual1.278e-11; maximum EP/work discrepancy1.750e-11 (threshold1e-8). Numerical stationary solve, not rigorous error interval; all states enumerated but no independent connectivity certification beyond analytic ability to unbind/rotate/deactivate/exit and reverse from empty. No interior on L2, so regional-v2 spatial flow not tested in this experiment.

## Driven steady descriptors (per proposal)
|arm|mean contacts|mean bound|gross conversion|net conversion|
|---|---:|---:|---:|---:|
|Rbase|.924198613|0|.004384984|.000898595|
|R0-bit|.925176449|.462588224|.004369354|.000893637|
|Rcap|.932330329|.466165164|.004957284|.000914916|
|R1-bit|.932747712|.468021489|.004664232|.000903836|

R1 vs Rcap mean bound +.3982%, contacts +.04477%, gross conversion -5.9115%, net conversion -1.2110%. R1 coupled birth .000180452074, death .000128963542, difference .000051488532; passive birth .007261347239, death .007312835766, balancing driven excess. Net coupled bond production only .7091% of passive birth current. Thus elementary chemical bias exists with a stationary bond turnover, but no demonstrated advantage over added capacity, no useful function, no organization. Capacity control realized gross activity differs; no isolated causal superiority claim. Driven site TV vs Rbase .00344861/.00956075/.00703344 for R0-bit/Rcap/R1-bit. EQ/DRIVE stationary distributions archived. P2 elementary reference passes frozen numerical checks, not full spatial integration gate, no P3/A1 promotion. Do not tune h or new attempt rates on these results; next implement approved V3.1 law with symbolic E,K ledger and regional-v2 conservation, independent native/reference channel matching, larger-lattice tests and calibrated stochastic equilibrium validation.

## Reproduction
Verified local v31_elementary_reference.zip 1168600 bytes SHA256 967210146b6fcfb2969481291ba382c6efe9edc43fac6dc0e3f58f063f686931;13 payload checksums and ZIP integrity pass. run.py SHA256 15a75e39cc0ea15f453757aaf9970d9cad9a97958282189f58c624a27060e8ec, results.json cfbe82687414ddbccc3e0d75dcd4624127e9a7e7597a0da37863a7c93b040451. Includes prior checker, executed script, log, eight probability NPZs, results, README, manifest. Run OPENBLAS_NUM_THREADS=1 python -u run.py (NumPy/SciPy). Two previous launch invocations did not execute because unsupported tool parameters/streaming; successful synchronous run passed all assertions. Native source untouched, executable reference and raw GitHub sync outstanding. Reserved32 frozen.