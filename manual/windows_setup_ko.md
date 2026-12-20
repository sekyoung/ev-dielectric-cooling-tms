# Windows PC 환경 구성

Windows를 쓰는 팀원용 안내서이다. 이 프로젝트는 Linux 프로젝트(셸 스크립트, OpenFOAM, TeX Live)이므로 지원하는 방법은 **WSL2 + Ubuntu 24.04**(Windows 안에서 도는 실제 Linux) 하나이다. 1단계와 편집기를 빼면 모든 작업은 Ubuntu 안에서 한다. 환경이 무엇으로 이루어지고 왜 그런지는 [manual_ko.md](manual_ko.md) §1(devcontainer)에 있고, 이 문서는 Windows PC를 같은 상태로 만드는 방법만 다룬다. 영어판: [windows_setup.md](windows_setup.md).

**목표별 필요 사항**

| 목표 | 필요한 것 | 시간 / 용량 |
|---|---|---|
| 1 clone | WSL2, git | 저장소 약 1 GB, `.git` 약 0.7 GB |
| 2 계산 체인(`run_all.sh`) | Python 3.14 venv | `refs/` 없이(공개판) 약 2.5분, 있으면 약 5분 |
| 3 노트북 | 같은 venv, VS Code(노트북 02는 TeX Live가 있어야 fig27을 다시 그림, 목표 4) | 01, 02, 04는 수 초, 03은 약 2.5분, 05는 약 7분 |
| 4 보고서 PDF | TeX Live + 한글 글꼴(Typst 노트는 venv만) | 설치 후 보고서당 41초, TeX 설치 약 1.5 GB |
| 5 CFD(선택) | OpenFOAM v2406 | 큼, 케이스를 돌릴 때만 |

목표 1–4에는 여유 디스크 15 GB, RAM 8 GB 정도를 잡는다.

## 1 Windows 쪽(한 번만)

1. Windows 10 22H2 또는 Windows 11. 관리자 PowerShell에서 `wsl --install -d Ubuntu-24.04`를 실행하고 재부팅한 뒤, Ubuntu가 처음 뜰 때 Linux 사용자 이름과 비밀번호를 만든다. (`wsl --version`이 WSL 2를 보여야 하고, BIOS에서 가상화가 켜져 있어야 한다.)
2. VS Code와 확장 **WSL**(`ms-vscode-remote.remote-wsl`)을 설치한다. 이후 Ubuntu 셸에서 `code .`를 치면 Ubuntu에 연결된 VS Code로 폴더가 열린다. `.devcontainer/devcontainer.json`의 확장(Python, Jupyter, Typst용 tinymist, LaTeX Workshop, PDF 뷰어)은 그 WSL 창에 설치한다("Install in WSL: Ubuntu-24.04").
3. 선택, 컨테이너로 CFD를 돌릴 때: Docker Desktop을 설치하고 Ubuntu-24.04에 "WSL integration"을 켠다.

## 2 Ubuntu 쪽

시작 메뉴에서 "Ubuntu 24.04"를 연다. **작업은 Linux 홈(`~`, 즉 `\\wsl$\Ubuntu-24.04\home\<사용자>`)에서 하고 `/mnt/c/...` 아래에서 하지 않는다.** WSL에서 Windows 드라이브는 느리고(파일이 많은 빌드가 몇 배 오래 걸린다), Linux 파일 권한이 없으며, 거기에 clone한 `.sh` 파일은 CRLF 줄바꿈이 될 수 있다.

### 2.1 패키지, git, clone (목표 1)

```bash
sudo apt update && sudo apt install -y git curl ca-certificates build-essential poppler-utils python3-venv
git config --global core.autocrlf input        # clone 전에 먼저: CRLF를 쓰지 않게 함, §4 참조
git config --global user.name  "이름"
git config --global user.email "you@example.com"
git clone <저장소 URL> ~/thermoproject          # 팀 원격 저장소(이 저장소의 origin) 주소
cd ~/thermoproject
```

root로 쓰는 컨테이너(`sudo`가 설치되지 않은 맨 `ubuntu:24.04` 이미지 등)에서는 이 쪽의 모든 명령에서 `sudo`를 뺀다. `poppler-utils`는 `pdftoppm`과 `pdfimages`를 제공한다(§4). clone 인증은 원격 저장소가 요구하는 방식(SSH 키 또는 토큰)을 따르며, Windows가 아니라 Ubuntu에서 설정한다.

### 2.2 Python 3.14와 venv (목표 2)

Ubuntu 24.04의 기본 Python은 3.12인데 `requirements.txt`는 3.14를 요구한다. Dockerfile과 같은 방법으로 `uv`에서 3.14를 받는다.

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"             # 설치 프로그램이 새 셸용으로 ~/.bashrc에도 추가함
uv python install 3.14
$(uv python find 3.14) -m venv .venv
.venv/bin/pip install -r requirements.txt -r manual/requirements-notebooks.txt
.venv/bin/python -c "import numpy, scipy, CoolProp; print('python ok')"
```

(시스템 Python 3.12로 `python3 -m venv`를 하면 고정된 wheel 설치에서 실패한다.) 이어서 계산 체인을 돌린다.

```bash
bash calc/phase2/run_all.sh
```

끝에 `ok, 6 cases`와 `… numbers checked, 0 failures`가 나온다. 그 뒤 `.venv/bin/python tools/compare_results.py`가 모든 결과를 커밋된 결과와 비교한다. `refs/`가 있으면 앞 단계가 부품 모델을 다시 맞추므로 `results/**/*.json`이 끝자리에서 달라진다(약 0.2~1 %, [manual_ko.md](manual_ko.md) §2 "`refs/`에 대하여"). `git checkout -- results report/phase2`로 커밋된 파일을 되돌리면 `git status`가 깨끗해야 한다. 각 단계가 하는 일은 [manual_ko.md](manual_ko.md) §2에 있다.

### 2.3 노트북 (목표 3)

VS Code(WSL 창)에서 `manual/notebooks/02_loop_model_ko.ipynb`를 열고 "Select Kernel" → "Python Environments" → `.venv`를 고른다. 편집기 없이, 또는 노트북을 처음부터 끝까지 확인하려면:

```bash
.venv/bin/python -m nbconvert --to notebook --execute --output-dir /tmp/nbout manual/notebooks/02_loop_model_ko.ipynb
.venv/bin/python manual/check_notebook_code.py     # 노트북의 스크립트 따라하기가 스크립트와 같은지 확인
```

노트북을 실행하면 일부 그림과 `results/` 파일을 덮어쓰므로 커밋 전에 `git status`를 확인한다. 노트북 02는 `xelatex`와 `pdftoppm`이 설치되어 있을 때만 P&ID fig27을 다시 그린다(§2.4). 없으면 "xelatex not found: keeping the stored …"를 출력하고 커밋된 그림을 그대로 둔다. nbconvert로 실행하면 노트북 03과 05는 약 2.5분과 7분 걸리며, 오래 걸리는 셀이 도는 동안 아무것도 출력하지 않는다. OpenFOAM이 없으면 노트북 04, 05의 OpenFOAM 셀은 건너뛴다(§2.5).

### 2.4 보고서 PDF (목표 4)

Typst 부품 노트는 venv만 있으면 된다(`typst` Python 패키지가 `requirements.txt`에 있으므로 따로 설치하지 않는다).

```bash
.venv/bin/python tools/build_notes.py report/phase2/total_design/total_design_notes.typ    # 파일 하나, 인자가 없으면 전부
```

최종 보고서는 TeX Live와 한글 글꼴이 필요하며, 패키지는 `.devcontainer/Dockerfile`과 같다.

```bash
sudo apt install -y texlive-xetex texlive-latex-extra texlive-pictures texlive-science texlive-lang-korean \
    texlive-bibtex-extra biber latexmk fonts-noto-cjk fonts-nanum
cd report/final_report
latexmk -xelatex report.tex            # 영어판, 97쪽
latexmk -xelatex report_ko.tex         # 한국어판, 91쪽
```

한국어판은 명조체에 NanumMyeongjo(`fonts-nanum` 패키지), 고딕체에 Noto Sans CJK KR(`fonts-noto-cjk`)을 쓴다. `pdffonts report_ko.pdf`에 `NanumMyeongjo`가 보여야 한다. Windows 글꼴(맑은 고딕, 바탕)은 쓰지 않으며 WSL로 복사할 필요가 없다. 빌드한 PDF는 추적하지 않는다(`.gitignore`). VS Code 파일 패널에서 열거나 Ubuntu에서 `explorer.exe report.pdf`로 연다.

### 2.5 CFD 케이스, 선택 (목표 5)

케이스 스크립트는 `source /usr/lib/openfoam/openfoam2406/etc/bashrc`를 부르며, 이는 ESI OpenFOAM의 Ubuntu 패키지가 설치하는 위치이다. 방법은 두 가지이다.

```bash
# A. Ubuntu에 직접 설치(아래 패키지 이름은 24.04에서 확인됨, 전체 설치는 큼)
curl -s https://dl.openfoam.com/add-debian-repo.sh | sudo bash
sudo apt install -y openfoam2406-default
# 이후 devcontainer와 같게: echo 'source /usr/lib/openfoam/openfoam2406/etc/bashrc' >> ~/.bashrc
NP=4 bash cfd/<주제>/<케이스>/Allrun

# B. 컨테이너: Docker Desktop(WSL integration) 또는 Ubuntu 안의 podman, 이미지 docker.io/opencfd/openfoam-default:2406
```

공개판에는 솔버 로그와 `postProcessing/`이 git에 없고(릴리스 첨부 파일 `cfd_logs.tar.xz`), STL 형상은 첨부 파일 `cfd_geometry.tar.xz`에 있다. 메모리, 3분짜리 점검 케이스, root와 `OMPI_ALLOW_RUN_AS_ROOT`는 [manual_ko.md](manual_ko.md) §3에 있다. 케이스를 시작하기 전에 `cfd/dispatch.log`와 `cfd/dispatch_pending.txt`를 읽고 [manual_ko.md](manual_ko.md) §3을 따른다(다른 사람의 케이스를 멈추거나 다시 시작하면 안 된다).

## 3 Windows 네이티브(WSL 없이)

지원하지 않는다. `calc/phase2/run_all.sh`는 `.venv/bin/python`을 부르는 POSIX 셸 스크립트이고(Windows의 venv는 `.venv\Scripts\python.exe`), 보고서 빌드와 OpenFOAM은 Linux 도구가 필요하다. 개별 스크립트는 순수 Python이라 `py -3.14 -m venv .venv`와 `.venv\Scripts\pip install -r requirements.txt`로 돌아갈 수도 있으나 시험하지 않았고 체인의 실행 순서가 중요하므로 WSL을 쓴다.

## 4 Windows에서 흔한 문제

| 문제 | 증상 | 대처 |
|---|---|---|
| CRLF 줄바꿈 | Git for Windows 기본값 `core.autocrlf=true`로 clone하면 `.sh` 파일에 `\r`이 들어가 `sh calc/phase2/run_all.sh`가 5행에서 `set: Illegal option -`로 멈춘다(`bash`는 `$'\r': command not found`). CRLF인 Python 파일은 대개 그대로 돌아가서 문제가 가려진다 | WSL 안에서 `core.autocrlf input`으로 clone한다(§2.1). 이미 clone했다면 `git config core.autocrlf input && git rm -rq --cached . && git reset -q --hard`(먼저 변경 사항을 커밋하거나 저장), 파일 하나는 `sed -i 's/\r$//' <파일>`. 12-20부터 저장소의 `.gitattributes`가 `.sh`와 `Allrun`/`Allclean` 파일을 그래도 LF로 유지한다. 다른 파일은 여전히 CRLF가 될 수 있다 |
| 경로 길이 | Windows는 260자에서 막힌다. 추적되는 가장 긴 경로는 241자(`report/team_brief/` 아래 한글 이름의 `.xlsx`)이고 여기에 내 폴더 경로가 더해진다 | WSL 안에서는 해당 없음. Windows에 꼭 clone해야 하면 `git config --global core.longpaths true`와 `C:\src\tp` 같은 짧은 폴더를 쓴다 |
| 심볼릭 링크 | 추적되는 것이 없음(확인함), 필요 없음 | 할 일 없음. (개발자 모드가 꺼진 Windows clone은 심볼릭 링크를 텍스트 파일로 바꾼다) |
| OneDrive, 바탕 화면, 문서 | OneDrive가 이 폴더를 "백업"하면서 빌드 중 파일을 잠그고 1.7 GB 트리와 `.venv`의 모든 파일을 동기화한다 | 저장소는 WSL 홈에 둔다. `C:\Users\<이름>\OneDrive`, `바탕 화면`, `문서` 아래에는 두지 않는다 |
| Windows에서 편집 | 메모장 등은 CRLF나 BOM으로 저장하기도 한다 | VS Code WSL 창으로 편집한다(파일이 Linux 텍스트로 유지됨) |
| `pdftoppm` / `pdfimages` | Windows에는 기본으로 없다. `tools/phase2/total_design/make_td_pid_fig.py`는 `pdftoppm`(과 `xelatex`)이, `digitise_concentric200.py`는 `pdfimages`가 필요하다 | 둘 다 Ubuntu의 `poppler-utils`(§2.1)에서 온다. Windows에 설치할 것은 없다 |
| 한국어 PDF 글꼴 | 한글 글꼴을 못 찾으면 `latexmk`가 멈추거나 네모가 찍힌다 | Windows 글꼴이 아니라 Ubuntu의 `fonts-nanum`, `fonts-noto-cjk`(§2.4) |
| 디스크 이미지 증가 | WSL의 `ext4.vhdx`는 커지기만 하고 스스로 줄지 않는다 | `C:`에 15 GB를 비워 둔다. 부족하면 `wsl --shutdown` 후 VHDX를 압축한다 |

## 5 시험한 것과 시험하지 못한 것

2026-12-20에 Fedora의 podman 5로, 깨끗한 `docker.io/library/ubuntu:24.04` 컨테이너(WSL2 Ubuntu 24.04와 같은 userland)에서 root가 아닌 사용자로, 이 worktree를 새로 `git clone`(이 브랜치의 커밋)하고 `core.autocrlf input`을 둔 상태로 시험했다.

| 단계 | 결과 |
|---|---|
| §2.1 apt 패키지와 clone, §2.2 `uv`, Python 3.14.11, venv, 두 requirements 파일의 `pip install`, import 확인 | 통과 |
| `bash calc/phase2/run_all.sh`(`refs/`가 있어 맞춤 단계도 실행) | 4분 5초에 통과: `ok, 6 cases`, `197 numbers checked, 0 failures`. `results/` 파일 12개와 그림 2개가 커밋본과 다름(위의 재맞춤 오차) |
| 노트북 02(영어판 `02_loop_model.ipynb`)를 `nbconvert --execute`로 실행(7초; 한국어판 파일은 실행하지 않음), `manual/check_notebook_code.py`(모든 스크립트 따라하기가 동일) | 통과. 나머지 노트북 네 개와 VS Code의 커널 선택은 실행하지 않음 |
| `total_design_notes.typ`에 대한 `tools/build_notes.py` | 통과 |
| §2.4의 TeX Live와 글꼴 패키지, `report.tex`(95쪽, 41초)와 `report_ko.tex`(87쪽, 42초)의 `latexmk -xelatex`, NanumMyeongjo 임베드 | 통과 |
| `run_all.sh`의 CRLF 실패와 `sed` 복구 | `sh`로 재현함. `git rm --cached` 복구 줄은 임시 저장소에서 시험(CRLF 사라짐, status 깨끗), 이 저장소에서는 실행하지 않음 |
| OpenFOAM 방법 A | 저장소 등록과 `openfoam2406-default`가 확인되는지(`apt-get install -s`)까지만. 설치하지 않았고 케이스도 돌리지 않음 |

두 번째 시험, 2026-12-20, 팀 노트북: WSL2 배포판이 Ubuntu가 아니라 Fedora여서 Ubuntu 쪽은 podman `docker.io/library/ubuntu:24.04` 컨테이너에서 root로 돌렸고, clone 대신 작업 사본을 마운트했다. §2.1 apt 줄을 `sudo` 없이(45초), §2.2 `uv` 0.14.0, Python 3.14.11, venv, `pip install`(30초), import 확인: 통과(첫 `venv` 호출이 한 번 `No such file or directory: '.venv/bin/python3.14'`로 실패했으나 같은 명령을 다시 실행하자 되었고 그 뒤로 재현되지 않았다). `refs/`가 있는 `sh calc/phase2/run_all.sh`: 4분 45초, `220 numbers checked, 0 failures`. `refs/`가 없는 사본(공개판)에서는 2분 8초, `compare_results.py`에서 1e-6을 넘는 파일 0개. `manual/check_notebook_code.py`: 동일. `nbconvert`로 노트북 02(6초, "xelatex not found: keeping the stored …"), 03(121초), 그리고 `cfd_logs.tar.xz`를 복원한 공개판 같은 사본에서 05: 통과. 실행하지 않은 것: TeX, OpenFOAM.


시험하지 못한 것(여기에는 Windows 기기가 없음): `wsl --install`, VS Code WSL 확장과 커널 선택, Docker Desktop 연동, OneDrive와 경로 길이 동작, `\\wsl$` 접근, Ubuntu에서의 `explorer.exe`, VHDX 압축, `/mnt/c`의 성능, §3의 Windows 네이티브 관련 내용(스크립트를 보고 추론했을 뿐 실행하지 않음). WSL의 systemd는 어느 단계에도 필요하지 않다. 컨테이너에서도 돌리지 않은 것: `make_td_pid_fig.py`(xelatex와 `pdftoppm`이 필요하고 시험 환경에는 둘 다 설치됨)와 CFD 계산.
