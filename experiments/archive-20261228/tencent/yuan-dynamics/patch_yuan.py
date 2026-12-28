with open('/home/ubuntu/yuan-dynamics/yuan_dyn.py') as f:
    src = f.read()

old_block = """        slot_nlls = []
        for be, bw, bP, bs2 in self.bank:
            fm = eval_exprs(be, x[None, :], dx[None, :], mx[None, :])[0]
            em = y - float(fm @ bw)
            sm = float(fm @ bP @ fm) + max(0.005, bs2)
            slot_nlls.append(0.5 * (math.log(sm) + (em * em) / sm))"""
new_block = """        slot_nlls = []
        for be, bw, bP, bs2 in self.bank:
            if be == self.brain.exprs:
                slot_nlls.append(1e9)
                continue
            fm = eval_exprs(be, x[None, :], dx[None, :], mx[None, :])[0]
            em = y - float(fm @ bw)
            sm = float(fm @ bP @ fm) + max(0.005, bs2)
            slot_nlls.append(0.5 * (math.log(sm) + (em * em) / sm))"""
assert old_block in src
src = src.replace(old_block, new_block, 1)

old_save = """        for be, bw, _, _ in self.bank:
            bmse = float(np.mean((eval_exprs(be, Xb, dXb, mXb) @ bw - yb) ** 2))
            if bmse <= 1.25 * mse + 0.002: return"""
new_save = """        for be, bw, _, _ in self.bank:
            if be == self.brain.exprs: return
            bmse = float(np.mean((eval_exprs(be, Xb, dXb, mXb) @ bw - yb) ** 2))
            if bmse <= 1.25 * mse + 0.002: return"""
assert old_save in src
src = src.replace(old_save, new_save, 1)

with open('/home/ubuntu/yuan-dynamics/yuan_dyn.py', 'w') as f:
    f.write(src)
print('PATCH1_OK')
