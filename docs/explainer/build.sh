#!/bin/sh
# Builds the explainer in the pinned TeX image: first the paper's figures without captions, then the document.
set -e
cd "$(dirname "$0")/../.."
IMG=texlive/texlive@sha256:2895fb163c63e5e0276a543b1ca89884cce86cb004b1c5e6b061f5c82709bd73
docker run --rm --user "$(id -u):$(id -g)" -e HOME=/tmp -v "$PWD:/workspace" -w /workspace/docs/explainer "$IMG" sh -c '
set -e
for f in interface timing region windows staircase mycodo clock share solver runtime scaling; do
  [ fig/$f.pdf -nt "../../Paper Files/figures/fig-$f.tex" ] && continue
  pdflatex -interaction=nonstopmode -halt-on-error -output-directory=fig -jobname=$f "\def\F{$f}\input{figure.tex}" >fig/$f.out || { tail -30 fig/$f.out; exit 1; }
done
latexmk -pdf -interaction=nonstopmode -halt-on-error explainer.tex >build.out 2>&1 || { grep -A8 "^!" build.out; exit 1; }
rm -f fig/*.aux fig/*.log fig/*.out'
pdfinfo docs/explainer/explainer.pdf | grep Pages
grep -E "Overfull|undefined" docs/explainer/explainer.log || true
