import csv,json,sys
from collections import Counter
s=json.load(open('summary.json'))
w=csv.writer(sys.stdout)
keys=['mse','nmse','cost','wall_ms','infer_ms','overrun','hits']
arms=['yuan','sparse_omp','poly2','truncdict']
w.writerow(['d','support','fit','jitter','target','budget','joint','strict_pass','all_error_wins','all_clock_wins','all_valid','score_saving','score_saving_no_mse_loss'] + [a+'_'+k for a in arms for k in keys] + [a+'_pair_pareto' for a in arms[1:]])
for r in s['cells']:
    q=r['support']
    w.writerow([*r['factors'],r['mode'],q['joint'],r['pass_gate'],q['all_accuracy'],q['all_wall'],q['all_valid'],q['score'],q['error_preserving_score']] + [r['arms'][a][k] for a in arms for k in keys]+[q['pairwise'][a]['pareto'] for a in arms[1:]])
