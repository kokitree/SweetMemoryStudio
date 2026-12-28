# Run from the project root:  python3 check-images.py
# Case-sensitive (like Cloudflare), and flags images that are on disk but not in Git.
import glob, os, re, subprocess
from urllib.parse import unquote, quote

def norm(p): return os.path.normpath(p).replace(os.sep, '/')
disk = {norm(os.path.join(d, n)) for d, _, ns in os.walk('src/assets/uploads') for n in ns}
lower = {p.lower(): p for p in disk}
out = subprocess.run(['git', 'ls-files', '-z', 'src/assets/uploads'], capture_output=True).stdout
tracked = {p for p in out.decode('utf-8').split('\0') if p}

missing, duplicates, untracked, fixed = [], [], set(), 0
for f in glob.glob('src/**/*.md*', recursive=True):
    text = old = open(f, encoding='utf-8').read()
    for ref in set(re.findall(r'(?:\.\./)+assets/uploads/[^)"\'\s]+', text)):
        path = norm(os.path.join(os.path.dirname(f), unquote(ref)))
        if path not in disk:
            stem, ext = os.path.splitext(path)
            alt = lower.get(path.lower())
            if not alt:
                pat = re.escape(stem) + r'-(\d+x\d+|scaled)' + re.escape(ext)
                sizes = [p for p in disk if re.fullmatch(pat, p, re.I)]
                alt = max(sizes, key=os.path.getsize) if sizes else None
            if not alt:  # WordPress duplicate upload: name-1.jpg, name-2.jpg
                pat = re.escape(stem) + r'-[1-9](-(\d+x\d+|scaled))?' + re.escape(ext)
                dups = [p for p in disk if re.fullmatch(pat, p, re.I)]
                if dups:
                    alt = max(dups, key=os.path.getsize)
                    duplicates.append(f'{f}: {ref} -> {alt}')
            if not alt:
                missing.append(f'{f}: {ref}')
                continue
            new = quote(os.path.relpath(alt, os.path.dirname(f)).replace(os.sep, '/'))
            text = text.replace(ref, new)
            path = alt
            fixed += 1
        if path not in tracked:
            untracked.add(path)
    if text != old:
        open(f, 'w', encoding='utf-8').write(text)

open('missing-images.txt', 'w', encoding='utf-8').write('\n'.join(sorted(missing)))
open('duplicate-matches.txt', 'w', encoding='utf-8').write('\n'.join(duplicates))
print(f'Matched to -1 style copies: {len(duplicates)} (see duplicate-matches.txt)')
print(f'Images on disk: {len(disk)}')
print(f'Links fixed: {fixed}')
print(f'Still missing: {len(missing)} (see missing-images.txt)')
print(f'On disk but not in Git: {len(untracked)}')
