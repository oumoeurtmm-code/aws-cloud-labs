# Portfolio labs | Wave 2

Three independent, offline exercises using fictional data. No cloud credentials, cloud spend, or third-party Python packages.

## Run on Windows

Open PowerShell in the `portfolio-labs/wave-2` folder of your Git checkout:

```powershell
Set-Location '.\azure-cost-timing'
python lab.py
python -m unittest -v

Set-Location '..\entra-baseline-review'
python lab.py
python -m unittest -v

Set-Location '..\prompt-cache-break-even'
python lab.py
python -m unittest -v
```

Use `python`, not `py -3`.

## Review order

| Lab | What to explain | Start here |
|---|---|---|
| Azure cost timing | Why two valid cost views can differ in one month without savings or a billing error. | [Azure lab](azure-cost-timing/README.md) |
| Entra baseline review | Why missing or incomplete evidence is not a passing control. | [Entra lab](entra-baseline-review/README.md) |
| Prompt cache break-even | Why low reuse can make caching cost more even when cache reads are cheaper. | [Cache lab](prompt-cache-break-even/README.md) |

Start with Azure. After each lab, write one sentence about what the result shows and one about what it cannot show. These examples demonstrate analysis, not customer outcomes, compliance, or current rates. No data from an employer or customer belongs in the fixtures.
