# Run from the project root.
#   python3 remove-resized.py          preview only
#   python3 remove-resized.py --move   move resized copies to ../uploads-resized
import os, re, shutil, sys, collections

SRC, DEST = 'src/assets/uploads', '../uploads-resized'
SIZE = re.compile(r'^(.*)-(\d+)x(\d+)(\.(?:jpe?g|png|gif|webp|avif))$', re.I)

if not os.path.isdir(SRC):
    sys.exit(f'{SRC} not found. Run this from your project root.')

move, kept_largest, total = [], 0, 0
for folder, _, names in os.walk(SRC):
    have = {n.lower() for n in names}
    groups = collections.defaultdict(list)
    for n in names:
        m = SIZE.match(n)
        if m:
            groups[(m[1] + m[4]).lower()].append((int(m[2]) * int(m[3]), n))
    for original, copies in groups.items():
        stem, ext = os.path.splitext(original)
        if original not in have and f'{stem}-scaled{ext}' not in have:
            copies.sort()
            copies.pop()  # no original: keep the largest copy
            kept_largest += 1
        move += [os.path.join(folder, n) for _, n in copies]

total = sum(os.path.getsize(p) for p in move)
print(f'Resized copies: {len(move)} ({total / 1e6:.0f} MB)')
print(f'Images with no original (largest copy kept): {kept_largest}')

if '--move' in sys.argv:
    for p in move:
        target = os.path.join(DEST, os.path.relpath(p, SRC))
        os.makedirs(os.path.dirname(target), exist_ok=True)
        shutil.move(p, target)
    print(f'Moved to {DEST}')
else:
    print('\n'.join(move[:15]))
    print('Preview only. Add --move to move them.')
