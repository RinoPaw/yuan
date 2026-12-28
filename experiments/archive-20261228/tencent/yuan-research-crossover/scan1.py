import os, subprocess, json, time

BASE = os.path.expanduser('~/yuan-research-crossover')

print("=== 1. crossover 目录按时间排序（最近 40 项）===")
out = subprocess.run(['bash','-lc', f'ls -lat --time-style=+%m-%d_%H:%M {BASE} | head -45'],
                     capture_output=True, text=True).stdout
print(out)

print("=== 2. 是否有 round* / ROUND* 命名的产物 ===")
out = subprocess.run(['bash','-lc',
    f'ls -d {BASE}/round* {BASE}/r[0-9]* {BASE}/*ROUND* 2>/dev/null; '
    f'find {BASE} -maxdepth 2 -iname "*round*" 2>/dev/null | head -30'],
    capture_output=True, text=True).stdout
print(out or '(none)')

print("=== 3. 所有 results*.json / 日志文件，按时间 ===")
out = subprocess.run(['bash','-lc',
    f'cd {BASE} && ls -lat --time-style=+%m-%d_%H:%M *.json *.log *.md 2>/dev/null | head -40'],
    capture_output=True, text=True).stdout
print(out)

print("=== 4. home 下最近修改的目录（1 天内）===")
out = subprocess.run(['bash','-lc',
    'find ~ -maxdepth 1 -type d -newermt "-30 hours" 2>/dev/null | head -20; '
    'echo ---; find ~ -maxdepth 2 -name "*.md" -newermt "-30 hours" 2>/dev/null | head -30'],
    capture_output=True, text=True).stdout
print(out)
