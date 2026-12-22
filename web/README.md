# Run JFET Analyzer Web (static)

This web version is a single static HTML file (no Flask/server needed).

## Open locally
1. Open `index.html` (repo root) in a browser (double-click), or
2. Serve the folder and open the URL:

```powershell
cd C:\Users\B6821982\Documents\GitHub\jfet-analyzer
py -3 -m http.server 8000
```

Then open: http://localhost:8000/

## What it does
- Calculates JFET transfer curve using Shockley equation (`VP <= VGS <= 0`)
- Plots `ID (mA)` vs `VGS (V)`
- Solves self-bias Q-point (`IDQ, VGSQ, VDSQ`)
- Shows warning when saturation condition fails (`VDS < VGS - VP`)
