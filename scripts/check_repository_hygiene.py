"""Check tracked source hygiene without inspecting any untracked secrets."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
SECRET_OR_BUILD_SUFFIXES = {'.jks', '.keystore', '.p12', '.pfx', '.dpapi', '.apk', '.aab', '.idsig', '.pyc'}
GENERATED_DIRS = {'__pycache__', '.gradle', 'node_modules', 'dist', '.keys'}
CODE_SUFFIXES = {'.py', '.js', '.cjs', '.css', '.html', '.java', '.gradle', '.json'}
FORBIDDEN_MIRRORS = ('android/app/src/main/python/mechfem/', 'android/app/src/main/assets/ui/')
# Any deliberately duplicated tracked file must be reviewed and documented here.
ALLOWED_DUPLICATES = set()


def main():
    paths = [p for p in subprocess.check_output(['git', 'ls-files', '-z'], cwd=ROOT).decode().split('\0') if p]
    exact, normalized = defaultdict(list), defaultdict(list)
    problems = []
    for name in paths:
        p = Path(name)
        if (p.suffix.lower() in SECRET_OR_BUILD_SUFFIXES or p.name == 'signing.properties'
                or set(p.parts) & GENERATED_DIRS or name.startswith(FORBIDDEN_MIRRORS)):
            problems.append(f'Forbidden generated or signing file: {name}')
            continue  # never read a potential credential
        b = (ROOT / p).read_bytes()
        exact[sha256(b).hexdigest()].append(name)
        if p.suffix.lower() in CODE_SUFFIXES:
            normalized[sha256(re.sub(rb'\s+', b'', b)).hexdigest()].append(name)
    for group in exact.values():
        if len(group) > 1 and frozenset(group) not in ALLOWED_DUPLICATES:
            problems.append('Exact duplicate files: ' + ', '.join(group))
    for group in normalized.values():
        if len(group) > 1:
            print('Review whitespace-normalized code match: ' + ', '.join(group))
    print(f'Tracked files: {len(paths)}; exact duplicate groups: {sum(len(g)>1 for g in exact.values())}')
    for problem in problems:
        print(problem)
    return bool(problems)


if __name__ == '__main__':
    raise SystemExit(main())
