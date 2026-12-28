import json
d = json.load(open('results_stress.json'))
print("keys:", list(d.keys()))
for k in ['S5_MultiTerm_3Active', 'S1_Misspecified_OutOfLib', 'S6_Scale_D32_Depth3']:
    print("\n===", k)
    print(json.dumps(d.get(k), indent=1, ensure_ascii=False)[:1800])
print("\n=== S6_DictD2_1seed ===")
print(json.dumps(d.get('S6_DictD2_1seed'), indent=1))
