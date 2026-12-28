with open('/home/ubuntu/yuan-dynamics/yuan_dyn.py') as f:
    src = f.read()

# 1. Require broken fit (R2 < 0.85) before 'replace' wipes out a multi-term model
old_rep = """        # 4. Replace (full reset to single term after regime change)
        if len(g) > 1:"""
new_rep = """        # 4. Replace (full reset to single term only when active model actually fails on buffer)
        var_yb = float(np.var(yb))
        r2_cur = 1.0 - float(np.mean(resid * resid)) / max(var_yb, 1e-8)
        if len(g) > 1 and (r2_cur < 0.85 or len(yb) >= 36):"""
assert old_rep in src, 'old_rep not found'
src = src.replace(old_rep, new_rep, 1)

# 2. Only trigger opportunistic pruning/refinement of already-accurate (>0.985) multi-term model once buffer >= 36
old_trig = "if var_y > 1e-4 and (1.0 - cur_mse / var_y < 0.985 or len(self.brain.exprs) > 2):"
new_trig = "if var_y > 1e-4 and (1.0 - cur_mse / var_y < 0.985 or (len(self.brain.exprs) > 2 and len(yb) >= 36)):"
assert old_trig in src, 'old_trig not found'
src = src.replace(old_trig, new_trig, 1)

# 3. Tighter same-regime check when updating bank in-place (avoid cross-regime overwrite)
old_bm = "if 1.0 - bmse / var_y >= 0.65 and bmse < best_bmse:"
new_bm = "if 1.0 - bmse / var_y >= 0.80 and bmse < best_bmse:"
assert old_bm in src, 'old_bm not found'
src = src.replace(old_bm, new_bm, 1)

# 4. Also only accept a bank update if current brain fits strictly better (or subset grows) and buffer >= 20
old_save_len = "if len(self.brain.exprs) <= 1 or len(yb) < 18: return"
new_save_len = "if len(self.brain.exprs) <= 1 or len(yb) < 20: return"
assert old_save_len in src, 'old_save_len not found'
src = src.replace(old_save_len, new_save_len, 1)

# 5. Recall hysteresis: require current brain's R2/NLL isn't already tiny by keeping bank slot's s2 floor reasonable
# Note: also keep the last 2 points if they match the recalled regime (already true after streak>=3)
with open('/home/ubuntu/yuan-dynamics/yuan_dyn.py', 'w') as f:
    f.write(src)
print('PATCH3_OK')
