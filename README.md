# Inputs and scripts for the Egypt Nile Food census (samcorcos/legatum#479)

- `nile{200,175,150}-{main,heldout}.small.json.gz`: one compact file per arm, derived from the runner's `--out-dir` JSON by `extract.py`. Per game: seed, end turn, outcome, and per seat the faction, whether it won, and the city, population and capture fields the learning quotes. No recordings.
- `extract.py <runner json> <out.small.json>`: makes a compact file from a runner report.
- `analyze.py`: reads the six `*.small.json` files in the working directory and writes `summary.json` (win rates, Wilson intervals, paired bootstrap changes against 200%, ratios, Egyptian seat means).
- `charts.py`: draws the two charts and the GIF from the same files.
- `SHA256SUMS`: checksums of every file above.

Recompute: `sha256sum -c SHA256SUMS && gunzip -k *.gz && python3 analyze.py` (standard library only; the bootstrap seed is fixed, so `summary.json` reproduces exactly).
