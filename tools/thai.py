"""Read Thai law in this repository as it stood on a day. Standard library only.

    python tools/thai.py <YYYY-MM-DD> <act> [<section>]      the act (or one section) in force that day
    python tools/thai.py changes <act> <section>             every change to a section: day, instrument, commit

<act> is an act's folder name (constitution, labour-protection, criminal-code, civil-commercial-code, ...) or its
whole folder (ประมวลกฎหมาย/criminal-code, พระราชบัญญัติ/1998/labour-protection). <section> is a section number as the
Thai text writes it in Arabic digits (83, 11/1, 157 ทวิ or 157bis), or a file name without .md (title, end/03).

The version is chosen by the In-force trailer of each commit (the day the change took effect), never by commit
dates, so the answer does not depend on the reader's time zone.

Each act lives in the folder of its kind: พระราชบัญญัติ/<year>/<act>/, พระราชบัญญัติประกอบรัฐธรรมนูญ/<act>/,
พระราชกำหนด/<act>/, ประมวลกฎหมาย/<act>/, and constitution/. Until 2026-12-17 every act folder was at the top of the
repository, so commits before then hold it there; this tool reads both.
"""
import re
import subprocess
import sys

KINDS = ('พระราชบัญญัติ', 'พระราชบัญญัติประกอบรัฐธรรมนูญ', 'พระราชกำหนด', 'ประมวลกฎหมาย')


def git(*args: str) -> str:
    out = subprocess.run(['git', '-c', 'core.quotePath=false', *args], capture_output=True, text=True,
                         encoding='utf-8')
    if out.returncode:
        raise SystemExit(out.stderr.strip())
    return out.stdout


_FOLDERS: dict[str, str] = {}


def folder(act: str) -> str:
    """An act's folder on main: <kind>/<act> (Acts: พระราชบัญญัติ/<year>/<act>), or the act itself (constitution, or a
    folder given in full)."""
    act = act.strip('/')
    if '/' in act or act == 'constitution':
        return act
    if not _FOLDERS:
        for line in git('ls-tree', '-r', '-d', '--name-only', 'main', '--', *KINDS).split('\n'):
            parts = line.split('/')
            if (len(parts) == 2 and parts[0] != KINDS[0]) or (len(parts) == 3 and parts[0] == KINDS[0]
                                                               and parts[1].isdigit()):
                _FOLDERS.setdefault(parts[-1], line)
    return _FOLDERS.get(act, act)


def act_id(act: str) -> str:
    """The act's folder name, which was its whole path before the move."""
    return act.strip('/').rsplit('/', 1)[-1]


def folder_at(commit: str, act: str) -> str:
    """The act's folder in a given commit: its folder now, or the top-level one before the move."""
    f = folder(act)
    return f if git('ls-tree', '--name-only', commit, f).strip() else act_id(act)


def history(act: str) -> list[tuple[str, str]]:
    """(in-force day, commit) of every commit that changed the act, under its folder now or before the move,
    oldest first."""
    out = git('log', '--no-merges', '--reverse', '--format=%H%x09%(trailers:key=In-force,valueonly,separator=)',
              'main', '--', *dict.fromkeys([f'{folder(act)}/', f'{act_id(act)}/']))
    rows = []
    for line in out.split('\n'):
        if line.strip():
            h, day = line.split('\t')
            rows.append((day.strip(), h))
    return rows


def commit_on(day: str, act: str) -> str | None:
    best = None
    for d, h in history(act):
        if d <= day:
            best = h
    return best


LATIN = {'ทวิ': 'bis', 'ตรี': 'ter', 'จัตวา': 'quater', 'เบญจ': 'quinquies', 'ฉ': 'sexies', 'สัตต': 'septies',
         'อัฏฐ': 'octies', 'อัฎฐ': 'octies', 'นว': 'novies', 'ทศ': 'decies', 'เอกาทศ': 'undecies',
         'ทวาทศ': 'duodecies', 'เตรส': 'terdecies', 'จตุทศ': 'quaterdecies', 'ปัณรส': 'quindecies',
         'โสฬส': 'sexdecies', 'สัตตรส': 'septdecies', 'อัฏฐารส': 'octodecies'}
NAMES = ['bis', 'ter', 'quater', 'quinquies', 'sexies', 'septies', 'octies', 'novies', 'decies', 'undecies',
         'duodecies', 'terdecies', 'quaterdecies', 'quindecies', 'sexdecies', 'septdecies', 'octodecies']
ORDER = {v: i + 2 for i, v in enumerate(NAMES)}
KEY = re.compile(r's-(\d+)(?:-(\d+))?(?:-(' + '|'.join(NAMES) + r'))?(?:-(\d+))?(?:-to-(\d+)(?:-(\d+))?)?'
                 r'(?:-n(\d+))?')


def key_of(section: str) -> str:
    """'83' -> s-083, '11/1' -> s-011-1, '157 ทวิ' or '157bis' -> s-157-bis, '172 ทวิ/1' -> s-172-bis-1."""
    m = re.fullmatch(r'(\d+)(?:/(\d+))?\s*([a-z]+|' + '|'.join(sorted(LATIN, key=len, reverse=True)) + r')?(?:/(\d+))?',
                     section.strip())
    if not m:
        return section
    suffix = LATIN.get(m.group(3), m.group(3))
    return f's-{int(m.group(1)):03d}' + (f'-{m.group(2)}' if m.group(2) else '') + (f'-{suffix}' if suffix else '')         + (f'-{m.group(4)}' if m.group(4) else '')


def order(rel: str) -> tuple:
    """The order of a file given by its path inside the act's folder (s-083.md, end/03.md)."""
    name = rel[:-3]
    if name == 'title':
        return (0,)
    m = KEY.fullmatch(name)
    if m:
        return (1, int(m.group(1)), int(m.group(2) or 0), ORDER.get(m.group(3) or '', 0), int(m.group(4) or 0),
                int(m.group(7) or 0))
    m = re.fullmatch(r'end/(\d+)', name)
    if m:
        return (2, int(m.group(1)))
    return (3, name)


def main(argv: list[str]) -> int:
    if len(argv) >= 3 and argv[0] == 'changes':
        act, key = argv[1], key_of(argv[2])
        out = git('log', '--no-merges', '--reverse', '--format=%(trailers:key=In-force,valueonly,separator=)%x09%an%x09%h',
                  'main', '--', *dict.fromkeys([f'{folder(act)}/{key}.md', f'{act_id(act)}/{key}.md']))
        if not out.strip():
            print(f'no such provision: {folder(act)}/{key}.md', file=sys.stderr)
            return 1
        sys.stdout.write(out)
        return 0
    if len(argv) not in (2, 3) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', argv[0]):
        print(__doc__, file=sys.stderr)
        return 2
    day, act = argv[0], argv[1]
    h = commit_on(day, act)
    if h is None:
        first = history(act)
        print(f'{act} was not in force on {day}' + (f' (first in force {first[0][0]})' if first else ''),
              file=sys.stderr)
        return 1
    where = folder_at(h, act)
    if len(argv) == 3:
        key = key_of(argv[2])
        out = subprocess.run(['git', 'show', f'{h}:{where}/{key}.md'], capture_output=True, text=True, encoding='utf-8')
        if out.returncode:
            print(f'{folder(act)}/{key}.md did not exist on {day}', file=sys.stderr)
            return 1
        sys.stdout.write(out.stdout)
        return 0
    files = [f for f in git('ls-tree', '-r', '--name-only', h, f'{where}/').split('\n')
             if f.endswith('.md') and not f.endswith('/README.md')]
    files = sorted(files, key=lambda f: order(f[len(where) + 1:]))
    data = subprocess.run(['git', 'cat-file', '--batch'], capture_output=True,
                          input=''.join(f'{h}:{f}\n' for f in files).encode('utf-8')).stdout
    pos = 0
    for _ in files:
        nl = data.index(b'\n', pos)
        size = int(data[pos:nl].split()[2])
        sys.stdout.write(data[nl + 1:nl + 1 + size].decode('utf-8') + '\n')
        pos = nl + 1 + size + 1
    return 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    raise SystemExit(main(sys.argv[1:]))
