import re
src = open('yuan_minimal_v2.py').read()
print("文件行数:", src.count('\n'), " sha:", )
import hashlib
print(hashlib.sha256(src.encode()).hexdigest())

# 关键常量
for pat in [r'check_every\s*=\s*\d+', r'len\(self\.buf_x\)\s*>\s*\d+',
            r'BUF\w*\s*=\s*\d+', r'WINDOW\w*\s*=\s*\d+', r'thr\w*\s*=\s*[\d.]+']:
    for m in re.finditer(pat, src):
        s = max(0, m.start()-60); print(f"  ... {src[s:m.end()+40]!r}")

print("\n=== 类与主要方法 ===")
for m in re.finditer(r'^(class \w+.*|    def \w+\(.*)', src, re.M):
    print(m.group(1)[:110])
