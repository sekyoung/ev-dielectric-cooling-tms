# Setting up a Windows machine

For team members on Windows. The project is a Linux project (shell scripts, OpenFOAM, TeX Live), so the supported way is **WSL2 with Ubuntu 24.04**: a real Linux that runs inside Windows. Everything below happens inside Ubuntu, except step 1 and the editor. What the environment contains and why is in [manual.md](manual.md) §1 (the devcontainer); this page only gets a Windows PC to the same place. Korean edition: [windows_setup_ko.md](windows_setup_ko.md).

**Which of the five goals needs what**

| Goal | Needs | Time / size |
|---|---|---|
| 1 Clone | WSL2, git | repository about 1 GB, `.git` about 0.7 GB |
| 2 Calculation chain (`run_all.sh`) | Python 3.14 venv | about 2.5 min without `refs/` (public release), about 5 min with |
| 3 Notebooks | the same venv, VS Code (notebook 02 redraws fig27 only with TeX Live, goal 4) | seconds for 01, 02, 04; 03 about 2.5 min, 05 about 7 min |
| 4 Report PDFs | TeX Live + Korean fonts (Typst notes: only the venv) | 41 s per report after the install; TeX install about 1.5 GB |
| 5 CFD (optional) | OpenFOAM v2406 | large; only if you run cases |

Plan on 15 GB of free disk and 8 GB of RAM for goals 1–4.

## 1 Windows side (once)

1. Windows 10 22H2 or Windows 11. In an administrator PowerShell: `wsl --install -d Ubuntu-24.04`, then reboot and create the Linux user name and password when Ubuntu starts. (`wsl --version` must show WSL 2; virtualisation must be enabled in the BIOS.)
2. Install VS Code and the extension **WSL** (`ms-vscode-remote.remote-wsl`). Later, from the Ubuntu shell, `code .` opens a folder in VS Code attached to Ubuntu. The extensions of `.devcontainer/devcontainer.json` (Python, Jupyter, tinymist for Typst, LaTeX Workshop, PDF viewer) install into that WSL window ("Install in WSL: Ubuntu-24.04").
3. Optional, for CFD with containers: Docker Desktop with "WSL integration" switched on for Ubuntu-24.04.

## 2 Ubuntu side

Open "Ubuntu 24.04" from the Start menu. **Work in the Linux home (`~`, i.e. `\\wsl$\Ubuntu-24.04\home\<you>`), not under `/mnt/c/...`**: the Windows drives are slow from WSL (file-heavy builds take several times longer), do not keep Linux file permissions, and `.sh` files cloned there can get CRLF line endings.

### 2.1 Packages, git, clone (goal 1)

```bash
sudo apt update && sudo apt install -y git curl ca-certificates build-essential poppler-utils python3-venv
git config --global core.autocrlf input        # BEFORE the clone: never write CRLF, see §4
git config --global user.name  "Your Name"
git config --global user.email "you@example.com"
git clone <repository URL> ~/thermoproject      # the URL from the team's remote (the origin of this repo)
cd ~/thermoproject
```

In a container where you are root (no `sudo` installed, e.g. a bare `ubuntu:24.04` image), drop `sudo` from every command of this page. `poppler-utils` provides `pdftoppm` and `pdfimages` (see §4). Authentication for the clone is whatever the remote asks for (SSH key or token); set it up in Ubuntu, not in Windows.

### 2.2 Python 3.14 and the venv (goal 2)

Ubuntu 24.04 ships Python 3.12 but `requirements.txt` needs 3.14. Same route as the Dockerfile: take 3.14 from `uv`.

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"             # the installer adds this to ~/.bashrc for new shells
uv python install 3.14
$(uv python find 3.14) -m venv .venv
.venv/bin/pip install -r requirements.txt -r manual/requirements-notebooks.txt
.venv/bin/python -c "import numpy, scipy, CoolProp; print('python ok')"
```

(`python3 -m venv` with the system 3.12 fails on the pinned wheels.) Then the chain:

```bash
bash calc/phase2/run_all.sh
```

It ends with `ok, 6 cases` and `… numbers checked, 0 failures`; `.venv/bin/python tools/compare_results.py` then compares every result with the committed one. With `refs/` present the first steps refit the component models, so `results/**/*.json` change in the last digits (about 0.2 to 1 %, [manual.md](manual.md) §2, "About `refs/`"); `git checkout -- results report/phase2` puts the committed files back, and `git status` should be clean afterwards. What each step does is in [manual.md](manual.md) §2.

### 2.3 Notebooks (goal 3)

In VS Code (WSL window): open `manual/notebooks/02_loop_model.ipynb`, "Select Kernel" → "Python Environments" → `.venv`. Without an editor, or to check a notebook end to end:

```bash
.venv/bin/python -m nbconvert --to notebook --execute --output-dir /tmp/nbout manual/notebooks/02_loop_model.ipynb
.venv/bin/python manual/check_notebook_code.py     # the walk-throughs equal the scripts
```

The notebooks overwrite some figures and `results/` files when run; check `git status` before you commit. Notebook 02 redraws the P&ID fig27 only when `xelatex` and `pdftoppm` are installed (§2.4); without them it prints "xelatex not found: keeping the stored …" and keeps the committed figure. Under nbconvert, notebooks 03 and 05 take about 2.5 and 7 min and print nothing while their long cells run. Notebooks 04 and 05 skip their OpenFOAM cells without OpenFOAM (§2.5).

### 2.4 Report PDFs (goal 4)

Typst part notes need only the venv (the `typst` Python package is in `requirements.txt`; no separate install):

```bash
.venv/bin/python tools/build_notes.py report/phase2/total_design/total_design_notes.typ    # one file; no argument = all
```

The final report needs TeX Live and Korean fonts, the same packages as `.devcontainer/Dockerfile`:

```bash
sudo apt install -y texlive-xetex texlive-latex-extra texlive-pictures texlive-science texlive-lang-korean \
    texlive-bibtex-extra biber latexmk fonts-noto-cjk fonts-nanum
cd report/final_report
latexmk -xelatex report.tex            # English, 97 pages
latexmk -xelatex report_ko.tex         # Korean, 91 pages
```

The Korean edition takes NanumMyeongjo (package `fonts-nanum`) as serif Hangul font and Noto Sans CJK KR (`fonts-noto-cjk`) as sans; `pdffonts report_ko.pdf` should list `NanumMyeongjo`. The fonts of Windows (Malgun Gothic, Batang) are not used and need not be copied into WSL. Built PDFs are not tracked (`.gitignore`); open them from the file panel of VS Code, or `explorer.exe report.pdf` from Ubuntu.

### 2.5 CFD cases, optional (goal 5)

The case scripts `source /usr/lib/openfoam/openfoam2406/etc/bashrc`, which is where the ESI OpenFOAM Ubuntu packages put it. Two routes:

```bash
# A. native in Ubuntu (the package name below resolves on 24.04; the full install is large)
curl -s https://dl.openfoam.com/add-debian-repo.sh | sudo bash
sudo apt install -y openfoam2406-default
# then, as in the devcontainer: echo 'source /usr/lib/openfoam/openfoam2406/etc/bashrc' >> ~/.bashrc
NP=4 bash cfd/<topic>/<case>/Allrun

# B. container: Docker Desktop (WSL integration) or podman in Ubuntu; image docker.io/opencfd/openfoam-default:2406
```

The public release has no solver logs or `postProcessing/` in git (release asset `cfd_logs.tar.xz`), and the STL geometry is the asset `cfd_geometry.tar.xz`; memory, a 3-minute check case and root/`OMPI_ALLOW_RUN_AS_ROOT` are in [manual.md](manual.md) §3. Before starting any case read `cfd/dispatch.log` and `cfd/dispatch_pending.txt`, and follow [manual.md](manual.md) §3 (other people's cases must not be stopped or restarted).

## 3 Native Windows (without WSL)

Not supported. `calc/phase2/run_all.sh` is a POSIX shell script that calls `.venv/bin/python` (Windows venvs use `.venv\Scripts\python.exe`), and the report build and OpenFOAM need Linux tools. Individual scripts are plain Python and may run with `py -3.14 -m venv .venv` plus `.venv\Scripts\pip install -r requirements.txt`, but this was not tested and the chain order matters, so use WSL.

## 4 Windows pitfalls

| Pitfall | What happens | Do |
|---|---|---|
| CRLF line endings | Cloned with Git for Windows' default `core.autocrlf=true`, the `.sh` files get `\r`; `sh calc/phase2/run_all.sh` stops at line 5 with `set: Illegal option -` (`bash` says `$'\r': command not found`). Python files with CRLF mostly still work, which hides the problem | Clone inside WSL with `core.autocrlf input` (§2.1). Repair an existing clone: `git config core.autocrlf input && git rm -rq --cached . && git reset -q --hard` (commit or save your changes first), or `sed -i 's/\r$//' <file>` for one file. Since 12-20 the repository's `.gitattributes` keeps `.sh` and `Allrun`/`Allclean` files LF even then; other files can still get CRLF |
| Path length | Windows stops at 260 characters; the longest tracked path is 241 characters (a Korean-named `.xlsx` under `report/team_brief/`) before your own folder prefix is added | Inside WSL the limit does not apply. If you must clone on Windows: `git config --global core.longpaths true` and a short folder such as `C:\src\tp` |
| Symlinks | None are tracked (checked), so none are needed | Nothing to do. (A Windows-side clone without developer mode would otherwise turn symlinks into text files) |
| OneDrive, Desktop, Documents | OneDrive "backs up" these folders, locks files during a build and syncs the 1.7 GB tree and every `.venv` file | Keep the repository in the WSL home. Never put it under `C:\Users\<you>\OneDrive`, `Desktop` or `Documents` |
| Editing from Windows | Notepad and some editors save CRLF or a BOM | Edit through the VS Code WSL window, which keeps the file as Linux text |
| `pdftoppm` / `pdfimages` | Not on Windows by default; `tools/phase2/total_design/make_td_pid_fig.py` needs `pdftoppm` (and `xelatex`), `digitise_concentric200.py` needs `pdfimages` | Both come from `poppler-utils` (§2.1) inside Ubuntu; there is nothing to install on Windows |
| Fonts for the Korean PDF | `latexmk` stops or prints boxes if no Korean font is found | `fonts-nanum` and `fonts-noto-cjk` in Ubuntu (§2.4), not the Windows fonts |
| Disk image growth | `ext4.vhdx` of WSL grows and never shrinks by itself | Keep 15 GB free on `C:`; `wsl --shutdown` then compact the VHDX if the disk gets tight |

## 5 What was tested and what was not

Tested on 2026-12-20 with podman 5 on Fedora, in a clean `docker.io/library/ubuntu:24.04` container (the same userland as WSL2 Ubuntu 24.04), as a non-root user, from a fresh `git clone` of this worktree (commit of this branch), with `core.autocrlf input`:

| Step | Result |
|---|---|
| §2.1 apt packages, clone; §2.2 `uv`, Python 3.14.11, venv, `pip install` of both requirement files, import check | passed |
| `bash calc/phase2/run_all.sh` (with `refs/`, so the fits ran) | passed in 4 min 5 s: `ok, 6 cases`, `197 numbers checked, 0 failures`; 12 `results/` files and 2 figures differ from the committed ones (the refit noise above) |
| Notebook 02 run with `nbconvert --execute` (7 s); `manual/check_notebook_code.py` (all walk-throughs identical) | passed; the other four notebooks and the VS Code kernel selection were not run |
| `tools/build_notes.py` on `total_design_notes.typ` | passed |
| TeX Live and font packages of §2.4; `latexmk -xelatex` of `report.tex` (95 pages, 41 s) and `report_ko.tex` (87 pages, 42 s), NanumMyeongjo embedded | passed |
| CRLF failure of `run_all.sh` and the `sed` repair | reproduced with `sh`; the `git rm --cached` repair line was tried on a scratch repo (CRLF gone, status clean), not on this repository |
| OpenFOAM route A | only the repository setup and that `openfoam2406-default` resolves (`apt-get install -s`); not installed, no case run |

Second test, 2026-12-20, on the team laptop: WSL2 with Fedora (not Ubuntu), so the Ubuntu side ran in a podman `docker.io/library/ubuntu:24.04` container as root, with the working copy mounted instead of cloned. §2.1 apt line without `sudo` (45 s), §2.2 `uv` 0.14.0, Python 3.14.11, venv, `pip install` (30 s), import check: passed (the first `venv` call once failed with `No such file or directory: '.venv/bin/python3.14'`; the same command then worked and the failure did not come back). `sh calc/phase2/run_all.sh` with `refs/`: 4 min 45 s, `220 numbers checked, 0 failures`; in a copy without `refs/` (public release): 2 min 8 s, `compare_results.py` 0 files beyond 1e-6. `manual/check_notebook_code.py`: identical. Notebooks 02 (6 s, "xelatex not found: keeping the stored …") and 03 (121 s), and 05 in the release-like copy with `cfd_logs.tar.xz` restored, under `nbconvert`: passed. Not run: TeX, OpenFOAM.


Not tested (no Windows machine here): `wsl --install`, the VS Code WSL extension and kernel selection, Docker Desktop integration, OneDrive and path-length behaviour, `\\wsl$` access, `explorer.exe` from Ubuntu, VHDX compaction, performance of `/mnt/c`, and the native-Windows remarks of §3 (reasoned from the scripts, not run). Systemd inside WSL is not needed by any step. Not run in the container either: `make_td_pid_fig.py` (needs xelatex and `pdftoppm`, both installed in the tests) and CFD solves.
