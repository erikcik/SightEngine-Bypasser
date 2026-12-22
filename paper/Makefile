PAPER = main
RUNS = ../results/open-organika-sdxl-detector-20261222-postfix ../results/open-universalfakedetect-20261222-postfix
IMAGES = $(foreach run,$(RUNS),$(run)/fragility.png $(run)/contact_sheet.png) \
         $(wildcard ../results/vendor-sightengine-20261222-postfix/shots/*.png)
INPUTS = data/matrix.tex data/sweep.tex data/samples.tex data/sigma_sweep.dat \
         ../configs/light.yaml ../configs/standard.yaml ../configs/aggressive.yaml

.PHONY: all clean distclean

all: $(PAPER).pdf

# Primary path on this machine: tectonic (MacTeX/pdflatex absent).
# Falls back to latexmk, then to a manual pdflatex+bibtex cycle, if available.
$(PAPER).pdf: $(PAPER).tex refs.bib iclr2026_conference.sty iclr2026_conference.bst $(IMAGES) $(INPUTS)
	@if command -v tectonic >/dev/null 2>&1; then \
		echo ">> building with tectonic"; \
		tectonic --keep-logs --keep-intermediates $(PAPER).tex; \
	elif command -v latexmk >/dev/null 2>&1; then \
		echo ">> building with latexmk"; \
		latexmk -pdf -bibtex -interaction=nonstopmode $(PAPER).tex; \
	else \
		echo ">> building with pdflatex + bibtex"; \
		pdflatex -interaction=nonstopmode $(PAPER).tex; \
		bibtex $(PAPER); \
		pdflatex -interaction=nonstopmode $(PAPER).tex; \
		pdflatex -interaction=nonstopmode $(PAPER).tex; \
	fi
	@echo ">> done: $(PAPER).pdf"

clean:
	rm -f $(PAPER).aux $(PAPER).bbl $(PAPER).blg $(PAPER).log $(PAPER).out \
	      $(PAPER).fls $(PAPER).fdb_latexmk $(PAPER).synctex.gz \
	      $(PAPER).toc $(PAPER).brf

distclean: clean
	rm -f $(PAPER).pdf
