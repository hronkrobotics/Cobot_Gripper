"""The pages in docs/results. Start it with: python dev/tools/results.py

core.py     campaigns, the state of a result, the record block, pages, overview, check mode
style.py    colors, card, dots, bars, lines: every chart is made with these
website.py  the charts of the project page, dev/site/data/results.json. Written at the end of every run
made_with.json   which data belongs to which parts. Written by the program, see below
Every page is one module, named in GROUPS. A module holds TITLE, INTRO and CAMPAIGNS, a list of core.Campaign.

The state of a result
    final         the data was made with the parts of today
    older parts   a part has changed since then. The numbers are shown with a mark
    earlier parts and program    picking runs of 25 December, from before the last change of the hands and of the picking program
    short trial   a small sample
    not run yet   there is no result file, or the run has not ended
A part file counts as changed when its code changes. Comments do not count. New data (another content of the file) counts as made with the parts of today
when the file is newer than the parts. When that is wrong, say so with --older. When a change of a part does not matter for a result, say so with --accept.

How a record looks: question, state, what it means for a builder, charts, how far to trust it, tables, and folded at the end settings, data and commands.
A record without a result has only its state, what will be tried and the command. All records together, with every table, are also the data book:
dev/tools/report.py writes docs/report/ from the same campaigns.
    command   a text, or a list with one command for each line
    also      [(key of another record, file)]: raw data that belongs to that record and is used here, too
    guide()   link to a step of a build guide. minus() and signed() write a true minus sign
A card is 440 wide. card() and names() print a warning when a text is too long for a phone: make it shorter then.
"""
GROUPS = ('strength', 'design_experiments', 'grip_and_motion', 'play_and_tolerances', 'picking', 'round_parts', 'fingers', 'control_and_electronics')
