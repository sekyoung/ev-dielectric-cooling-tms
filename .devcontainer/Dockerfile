# OpenFOAM v2406 (the version every cfd/*/Allrun sources) + Python 3.14 (requirements.txt) + TeX Live for the reports.
FROM docker.io/opencfd/openfoam-default:2406

RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
        git curl ca-certificates build-essential poppler-utils \
        texlive-xetex texlive-latex-extra texlive-pictures texlive-science texlive-lang-korean texlive-bibtex-extra biber latexmk \
        fonts-noto-cjk fonts-nanum \
    && rm -rf /var/lib/apt/lists/*

# Python 3.14 from uv (Ubuntu 24.04 ships 3.12; the pinned wheels need >=3.13).
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv
ENV UV_PYTHON_INSTALL_DIR=/opt/python
RUN uv python install 3.14 && ln -s "$(uv python find 3.14)" /usr/local/bin/python3.14

# OpenFOAM in every interactive shell (Allrun scripts source it themselves).
RUN echo 'source /usr/lib/openfoam/openfoam2406/etc/bashrc' >> /etc/bash.bashrc
