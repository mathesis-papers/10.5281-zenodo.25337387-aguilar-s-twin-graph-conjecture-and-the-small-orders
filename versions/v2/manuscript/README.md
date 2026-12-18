# Aguilar's twin-graph conjecture and the small orders

Build the note with `tectonic note.tex` (Tectonic 0.17.0) or run `pdflatex note.tex` twice. The bibliography is embedded.

Run `python3 check.py` to check the four examples at orders 3–6 and one constructed graph and binary input per order 7–24. The script checks connectivity and enumerates unordered twin pairs directly. It computes the Laplacian characteristic polynomial using Newton's identities over a prime field. A squarefree monic reduction certifies squarefreeness over the rationals. Full rank of the reduced controllability matrix certifies full rank over the rationals. `checks.txt` gives the finite results. The proof in `note.tex` covers the full order range, and its proof coverage paragraph gives the scope of the linked Lean declarations.

Licensed under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/).
