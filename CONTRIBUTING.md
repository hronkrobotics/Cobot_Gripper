# Contributing

For everybody who wants to report, fix or change something. The most useful thing at the moment is a report from your bench: what fitted, what did not, and what you measured.

**Built one, or a part of one? Send a photo.** Open an [issue](https://github.com/hronkrobotics/Cobot_Gripper/issues) and write what fitted, what did not, and what you measured. Questions go there, too.

## Which folder holds what

| You want to change | Folder | Read first |
| --- | --- | --- |
| a printed or metal part, a build step | [mechanical](mechanical/README.md) | [change a dimension](mechanical/README.md#change-a-dimension) |
| the parts list | `bom/catalogue` | [parts and prices](bom/README.md) |
| the board | `electrical/olga_board/design` | [electronics](electrical/README.md) |
| firmware, PC or robot programs | [software](software/README.md) | the page of that folder |
| a calculation or a simulation | [dev/simulation](dev/simulation/README.md) | [results](docs/results/README.md) |
| the website | [dev/site](dev/site/README.md) | the same page |

## Test it

```
pip install -e "software/host[test]"

python software/test.py       # all quick software tests, about two minutes, no hand needed
python dev/tools/check_repo.py    # links, charts and numbers on all pages
```

The software test tells you what it had to skip, and why. Its firmware part needs a C++ compiler such as g++.

## Never edit these by hand

Scripts write these files, and your change would be gone after the next run. Change the source and run the script.

| Generated | Change this | Then run |
| --- | --- | --- |
| `mechanical/link/BUILD.md`, `mechanical/rail/BUILD.md`, `mechanical/iris/BUILD.md` | `steps.json`, `guide_start.md`, `guide_end.md` beside them | `python mechanical/cadkit/build_guide.py link` |
| drawings, print files, CAD files | the part scripts in `mechanical` | [tools, in this order](dev/tools/README.md#the-order) |
| the lists in `bom`, the Excel file | `bom/catalogue` | `python bom/make_bom.py`, then `python bom/make_sheet.py` |
| number tables in firmware, PC and robot programs | the CAD | `python software/update_from_cad.py` |
| the register list | `software/registers/registers.json` | `python software/registers/gen.py` |
| `docs/results` | the calculations | `python dev/tools/results.py` |
| `dev/tests/expected.json`, the test sheets | the CAD or the firmware | `python dev/tests/update_expected.py` |
| numbers between `<!--=` and `<!--/-->` on any page | the CAD | `python dev/tools/text_numbers.py` |

## Open a pull request

1. Fork the repository and make a branch.
2. Change one thing. Say what it is for, and how you tested it.
3. Run the two checks above.
4. Open the pull request. If a part changed, add a picture.

Write short sentences in plain English. Say for each number if it was measured or calculated. Do not add CAD files of other makers. Your change comes under the same [MIT license](LICENSE) as the rest.
