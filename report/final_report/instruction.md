# The purpose of this folder
- This folder dedicate to final_report of thermodynamical projects
- The final report paper, for brief overview and 'strucuture' of document, should be write in overview.md, while report should be written fully in tex file So on markdown, also write which python or folder used to create figure/data 
  - organize overview.md everytime I write new things to read better.(so,comprehensive)
- All the code you used, openfoam setting etc should be written in appendix for reproducibility. but to reduce compile, create on seperate file. we will merge them on final revision stat.
- The report structure should follow standard engineering paper format.
- TBD indicate this section should be written later.
- commit everytime
# Writing rules for the full report (user, 2026-12-03, D105)
- **Scope:** the whole project in one `report.tex`: brief Phase 1 (inverter cooler selection) + Phase 2 (integrated AC-110 loop).
  Section order follows `report/phase2/total_design/total_design_notes.typ`: Abstract (replaces Purpose) → Terminology → Basis and
  limits → Architecture (loop first, then one subsection per part, each opening with the Phase 2 summary) → Heat loads → Loop model →
  Δp and pumps → Fast charge → 150 kW → Power chain → Error budget → Cold start → Materials/reliability → Cost (blank, open item) →
  Separate-loop comparison → Conclusions. Appendices: separate loop, flow paths, inverter selection, inverter CFD, battery design and
  CFD, component models, history and reproducibility.
- **Persona:** a master's student writing for a thesis defence; readers are professors. Formal, precise, first person plural ("we").
  Every number has a unit, a source (paper `\cite{}`, datasheet, or script/result file in `\code{}`) and, for properties, the T/p.
  State assumptions as assumptions. Say what is computed, what is assumed and what is open; never overclaim.
- **Main text vs appendix:** main text = what a professor needs to follow and judge the design (equations, worked example, key tables,
  decisions with reasons). Long tables, derivations, case lists, trial logs, and anything a reader needs only to reproduce → appendix,
  with a `\cref` from the main text.
- **Reproducibility in appendices:** CFD and model appendices give everything needed to rerun in another environment: geometry and
  domain, mesh (cell counts, refinement, y+/cells per gap), every boundary condition per patch and field, material properties with T,
  solver, schemes, convergence criteria, data reduction, validation against which data within which error bound, and the script/case
  paths that generate them.
- **Source levels:** only Typst-checked content (`report/phase*/**/*.typ`) and result JSONs go into TeX. Do not invent numbers; copy them
  from the Typst/JSON and keep the D#/B# labels only where they help (define every label in Terminology).
- **TeX conventions:** one file per section in `sections/`; `\section` + `\label{sec:...}`; tables with booktabs; figures by file name
  (graphicspath in `report.tex`); `\code{}` for paths; siunitx is loaded; citations `\cite{key}` with keys from `refs.bib`.
  New references: put them in your own `sections/<file>.bib` (BibTeX, check `refs.bib` and the other `sections/*.bib` for an existing key first); the coordinator merges them.
- **Workers** edit only the section files assigned to them, do not commit (the coordinator commits), and compile with
  `latexmk -xelatex -interaction=nonstopmode -outdir=/tmp/rep_<worker> report.tex` (own outdir: several workers compile at once) to check their part. Own bib file: `sections/w<N>.bib`.
