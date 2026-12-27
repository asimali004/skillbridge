<p align="center"><img src="docs/banner.svg" alt="SkillBridge — Your next role, mapped" width="100%"></p>

# SkillBridge

**Find the skill gaps between two careers, and discover occupations that share your current role's requirements.** A local-first, open-source research and learning tool: 910 measured U.S. occupations, 68 skill and knowledge dimensions, deterministic directional comparisons, and no paid services.

## Start exploring

Open [docs/index.html](docs/index.html) from the downloaded repository in your browser, or run:

```bash
python3 -m http.server 8000 --directory docs
# Then open http://localhost:8000
```

The browser explorer runs entirely offline, supports keyboard navigation, filters occupational titles, displays gaps and reverse comparisons, ranks adjacent careers, and exports gap CSVs. It never transmits selections.

## CLI

Python 3.10+; no runtime dependencies. From the repository root:

```bash
python3 -m skillbridge list data
python3 -m skillbridge compare 15-1252.00 15-2051.00 --top 5
python3 -m skillbridge rank 15-1252.00 --search engineer --limit 10
python3 -m skillbridge compare 15-1252.00 15-2051.00 --format json
python3 -m skillbridge compare 15-1252.00 15-2051.00 --format csv > gaps.csv
```

Search terms must resolve to one occupational title, or use exact O*NET-SOC codes. Installation is optional: `pip install .` enables the `skillbridge` command.

## A real career transition

| Transition | Directional fit | Weighted coverage |
|---|---:|---:|
| Software Developers → Data Scientists | 91.6% | 94.9% |
| Data Scientists → Software Developers | 88.5% | 90.9% |

The same pair scores differently in reverse. Data scientists' mathematics knowledge level (5.00 vs software developers' 3.25) and mathematics skill level (5.68 vs 4.55) are separate features; the reverse direction flags technology design, customer service, and telecommunications. Use the gap list to prioritize study, then consult actual job descriptions and educational requirements.

## Method

For target feature `j`, `w_j = importance_target / 5`; target and source levels are on O*NET's 0–7 scale. Define target burden `B = Σ w_j × level_target` across nonzero known target requirements. On features with valid importance and level in both roles, compute covered burden `C` and deficit `D = Σ w_j × max(0, level_target − level_source)`.

- **Directional fit:** `100 × (1 − D/C)` when coverage is at least 80%.
- **Weighted coverage:** `100 × C/B`.
- **Gap priority:** `w_j × max(0, level_target − level_source)`. Larger priorities deserve more attention, not necessarily more study hours.
- Ratings marked Recommend Suppress or Not Relevant are unavailable; missing source ratings are never silently set to zero. Unknown target requirements are omitted from the known burden.
- Scores are descriptive estimates of occupational requirements, **not measured individual skills, probabilities of success, hiring readiness, or guarantees**. Educational requirements, licenses, local job markets, wages, and actual job descriptions must be evaluated separately. The U.S. occupational averages may not represent other countries.

## Data and reproducibility

The packaged source is the O*NET 31.1 database, compacted into a feature matrix with occupation code/title and valid IM/LV ratings. No individual records or private information are included. The four official CSV URLs, row counts and raw SHA-256 hashes are embedded in `skillbridge/data/onet.json`. The website data is an identical serialization.

```bash
mkdir -p raw
python3 scripts/build_data.py raw
python3 -m unittest discover -s tests -v
```

The rebuild fetches only missing files from pinned published O*NET release URLs. It asserts expected dimensions and validates scale ranges and duplicate measurement keys. Node is needed only for Python/JS parity testing; the browser and Python CLI require no additional dependencies.

For complementary large-scale occupational comparisons, see the public [Career GPS dataset](https://www.kaggle.com/datasets/syedasimalishah/career-gps-occupational-skill-transfer-and-gaps); it has its own methodology and is not required by SkillBridge.

## Contribute

Issues, improvements, accessibility fixes, learning resources and documentation are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md). Original suggestions and reproducible test cases are especially useful.

## License and attribution

Code and original documentation: MIT. Adapted O*NET data: CC BY 4.0; see [DATA_LICENSE.md](DATA_LICENSE.md). SkillBridge is independent and not endorsed by USDOL/ETA.
