"""Make the public build: dev/index.html minus the test-coin cheat -> index.html at the repo root.
usage (from the repo root): python3 tools/build_public.py
The PNG assets (sprites/, icons/...) live at the repo root and are shared by both builds."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s = open(f'{ROOT}/dev/index.html', encoding='utf-8').read()
a = s.index('/* TEST ONLY:'); b = s.index(',true)}', a) + len(',true)}')
s = s[:a] + s[b:].lstrip('\n')
assert 'TEST ONLY' not in s and '테스트 코인' not in s
open(f'{ROOT}/index.html', 'w', encoding='utf-8').write(s)
print('index.html written (test coins removed)')
