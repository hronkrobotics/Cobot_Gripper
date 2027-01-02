# Paper and data book

| File | What it is |
| --- | --- |
| [OLGA_report.pdf](OLGA_report.pdf) | A paper about the three hands, a draft in the format of the journal HardwareX. It has not been submitted and not been reviewed. Section 7.1 lists every simulation with the folder of its program and its data |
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

1. **Build a hand and measure it.** The journal prints hardware that exists. Section 7.8 has the tests with their limits, [the test plan](../../dev/tests/README.md) has the sheets.
2. **Show one scientific use** on the real hardware. Section 7.9 has a plan for it.
3. **Archive the repository** at Zenodo, OSF or Mendeley Data and enter the DOI in the table on page 2.
4. **Fill in** affiliation, email address, roles, competing interests (the sponsored filament belongs there) and thanks.
5. **Declare the use of AI**, in the methods for design, code and analysis, and at the end for the text. The publisher asks for the name of each tool, its purpose and how its output was checked.
6. **Search once more** for open grippers with a stroke of about 140 mm. The paper says that none was found.

The layout follows the [HardwareX template](https://doi.org/10.5281/zenodo.5078227) by Todd Duncombe, CC BY 4.0.
