# Structure

Thai national law as the Office of the Council of State (สำนักงานคณะกรรมการกฤษฎีกา, OCS) consolidates it: the
Constitution in `constitution/` and every other law in the folder of its kind, named as the OCS names the kind. The
kind is the category in the law's OCS timeline code (`laws.csv`, column `ocs_timeline`: `ค0077-1B-0001-00` is an Act).

## Top-level folders

- `constitution/`: the Constitution of the Kingdom of Thailand, B.E. 2560 (2017).
- `พระราชบัญญัติ/`: Acts (OCS category 1B; 1,078), one folder per year, the year (ค.ศ.) the Act was promulgated as
  `laws.csv` records it, and in it one folder per Act: `พระราชบัญญัติ/1998/labour-protection/` (the Labour Protection
  Act, B.E. 2541), `พระราชบัญญัติ/2011/กองทุนการออมแห่งชาติ-พ.ศ.-2554/`.
- `พระราชบัญญัติประกอบรัฐธรรมนูญ/`: Organic Acts (1A; 14), one folder each.
- `พระราชกำหนด/`: Royal Ordinances (1C; 51), one folder each: `พระราชกำหนด/alien-working/`.
- `ประมวลกฎหมาย/`: codes (1D; 8), one folder each: `ประมวลกฎหมาย/civil-commercial-code/`,
  `ประมวลกฎหมาย/criminal-code/`.
- `data/`: the README charts, and `paths.json`: each act's folder, by the name its folder had at the top of the
  repository until 2026-12-17, with the rules for a new act's folder, in the form the shared publisher reads.
- `tools/`: `tools/thai.py` reads an act on a given day; `tools/build/` holds the parser, the OCS client and the
  checks (`check_repo.py`, `test_repo.py`).
- `vulnerabilities/` and `visualisations/`: placeholders, each with a README.

An act's folder keeps the name it was first given: in English for the first 40 acts (`labour-protection`,
`criminal-code`), from the Thai title for the rest. Eleven names were cut at 70 characters and end in a dot
(`...-พ.` or `...-พ.ศ.`), which Windows cannot check out; read those with git or `tools/thai.py`.

Until 2026-12-17 every act folder was at the top of the repository (`labour-protection/`, `criminal-code/`). The
commit `Layout: acts by kind, as the OCS files them; Acts by year` moved them, file for file, with no change to any
text, so commits and tags before it hold the old paths: `git log --follow
พระราชบัญญัติ/1998/labour-protection/s-118.md` follows a file across the move, and `tools/thai.py` takes an act's
folder name or its whole folder and reads either layout.

## Inside an act folder

- `README.md`: the act's sections, how often each changed and when.
- `title.md`: the title, the royal name and date, and the preamble.
- `s-083.md`, `s-011-1.md`, `s-277-bis.md`: one file per section (มาตรา ๘๓, มาตรา ๑๑/๑, มาตรา ๒๗๗ ทวิ), with the
  headings of the chapters and parts that begin with it on top.
- `end/01.md`, `end/02.md`, ...: what the OCS prints after the text, in its order (the countersignature, the note of
  reasons, each amending instrument's transitional provisions).

## Top-level files

- `README.md` (Thai) and `README.en.md` (English): what the repository holds, the commands, the dating rules.
- `laws.csv`: every instrument behind a version: the act's folder name, the instrument, its Gazette reference,
  promulgation and in-force days, and the OCS timeline.
- `REPRODUCE.md`: the sources, every act with its versions, and the checks.
- `corpus.json`: describes the corpus for tools that read several Lexifina law repositories.
- `LICENSE`: the terms.

## Reading an act

    python tools/thai.py 2019-01-01 labour-protection 118
    python tools/thai.py 2019-01-01 ประมวลกฎหมาย/criminal-code 277
    python tools/thai.py changes labour-protection 118
