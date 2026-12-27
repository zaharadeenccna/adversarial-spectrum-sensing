"""Print the key numbers from a finished run.  Usage: python check_results.py check2"""
import json, sys
folder = sys.argv[1] if len(sys.argv) > 1 else 'check2'
r = json.load(open(f'{folder}/seed0.json'))
for kind in ['awgn', 'rayleigh', 'rician']:
    if kind not in r:
        continue
    print(f'\n=== {kind} ===')
    for sn in ['-20', '-16', '-12', '-10', '-8', '-4', '0']:
        c = r[kind]['clean'].get(sn)
        if c:
            print(f"clean SNR={sn:>4}  Pd/Pfa  ed={c['ed']['pd']:.2f}/{c['ed']['pfa']:.2f}  srd={c['edr']['pd']:.2f}/{c['edr']['pfa']:.2f}  "
                  f"cnn={c['cnn']['pd']:.2f}/{c['cnn']['pfa']:.2f}  lstm={c['lstm']['pd']:.2f}/{c['lstm']['pfa']:.2f}")
    print('train time (s):', r[kind]['train_time_s'])
    for k in sorted(r[kind]['attack']):
        if '|cnn|' in k and (k.endswith('|md') or k.endswith('|fa')):
            x = r[kind]['attack'][k]
            lab = 'Pd ' if k.endswith('|md') else 'Pfa'
            print(f"  {k:28s} {lab} cnn={x['cnn']:.2f} lstm={x['lstm']:.2f} ed={x['ed']:.2f} srd={x['edr']:.2f}")
