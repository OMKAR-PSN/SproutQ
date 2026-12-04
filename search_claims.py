import os

targets = ['100.67', '89.30', '89.3', '0.18', 'two runs', 'previous run']

for root, dirs, files in os.walk('.'):
    if any(x in root for x in ['.git', 'node_modules', '.pytest_cache', 'brain', 'envs']):
        continue
    for f in files:
        if f.endswith(('.md', '.py', '.txt')):
            p = os.path.join(root, f)
            try:
                content = open(p, 'r', encoding='utf-8', errors='ignore').read()
                for t in targets:
                    if t in content:
                        print(f'{p}: contains "{t}"')
                        for i, line in enumerate(content.splitlines()):
                            if t in line:
                                print(f'   line {i+1}: {line.strip()[:110]}')
            except Exception:
                pass
