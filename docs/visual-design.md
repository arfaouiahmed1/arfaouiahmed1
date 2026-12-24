# Profile graphics

The README uses animated ASCII SVGs only. Each has a wide layout and a `-narrow` one for screens up to 600 px.

| Scene | Shows | What the motion is for |
| :--- | :--- | :--- |
| `hero` | portrait and profile | terminal typing |
| `galaxy` | projects | the spiral rotates behind fixed labels |
| `pipelines` | stages of four projects | direction of data |
| `calibration` | PitWall coverage and width | the before/after change |
| `career` | education and internships | reads from oldest to newest |

Rebuild with `python scripts/build_scenes.py`. Text is in that script; `scripts/portrait.py` converts `scripts/portrait-source.jpg`. Nothing refreshes automatically.

Colours: one background, two greys, green as the accent, blue as the secondary. Motion stops under `prefers-reduced-motion`. An image in a README cannot carry a pause button, so the loops are a deliberate choice by the owner.
