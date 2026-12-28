# Paper and data book

| File | What it is |
| --- | --- |
| [OLGA_report.pdf](OLGA_report.pdf) | A paper about both hands, a draft in the format of the journal HardwareX. It has not been submitted and not been reviewed |
| [OLGA_data_book.pdf](OLGA_data_book.pdf) | Every calculation with its settings, data and command |
| `OLGA_report.tex`, `OLGA_data_book.tex` | The text of both |
| `numbers.tex`, `fig/report_numbers.tex`, `fig/paper_numbers.tex` | The numbers in the text, written by script |
| `fig/report_figures.py` | Charts of the paper |
| `fig/paper_tables.py` | Parts list and test plan of the paper, from `bom` and `dev/tests/expected.json` |

```
python docs/report/fig/report_figures.py
python docs/report/fig/paper_tables.py
python dev/tools/report.py
```

## Before the paper can be submitted

Red brackets in the PDF mark these places.

1. **Build a hand and measure it.** The journal prints hardware that exists. Section 7.4 has the tests with their limits, [the test plan](../../dev/tests/README.md) has the sheets.
2. **Show one scientific use** on the real hardware. Section 7.5 has a plan for it.
3. **Do the last picking run** with the final parts. It is still missing in the simulation.
4. **Archive the repository** at Zenodo, OSF or Mendeley Data and enter the DOI in the table on page 2.
5. **Fill in** affiliation, email address, roles, competing interests (the sponsored filament belongs there) and thanks.
6. **Declare the use of AI**, in the methods for design, code and analysis, and at the end for the text. The publisher asks for the name of each tool, its purpose and how its output was checked.
7. **Search once more** for open grippers with a stroke of about 140 mm. The paper says that none was found.

The layout follows the [HardwareX template](https://doi.org/10.5281/zenodo.5078227) by Todd Duncombe, CC BY 4.0.
