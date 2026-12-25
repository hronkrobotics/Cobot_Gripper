## How the calculation works

> **Status: calculated.** Nothing is built and nothing is measured yet. The figures are only as good as the limits that go in.

A gap in the hand depends on many sizes: a pocket, a bearing, a screw plate, the height of a printed wall. Each one is a little off. This calculation adds these errors up. The tool is [stack.py](stack.py), the limits come from [process.json](process.json).

**1. Write down the chain.** Start on one side of the gap and go from part to part to the other side. Every size on the way goes into the list, with the direction in which it moves the gap (its gain): plus 1 makes the gap larger, minus 1 makes it smaller. For the arms and the cam a small function calculates the position instead, because there the sizes do not simply add.

**2. Give every size its limits.** An error is the real size minus the drawn size. The limits fit the way the part is made: printed flat or standing, milled, laser cut or bought. Every limit has a source, or it is marked "our estimate". Three curves say how the errors are spread between the limits:

| Curve | Used for | Meaning |
|---|---|---|
| normal | most sizes | Most parts lie near the middle. The limits stand 3 standard deviations away unless the table says otherwise, so about 3 of 1000 parts lie outside. |
| uniform | play, whole layers, temperature | Every value between the limits comes equally often. |
| skewed | for example printed holes | The usual error is not in the middle: holes come out too small more often than too large. |

**3. Errors that belong together stay together.** One print shrinks as a whole, so all its lengths get shorter at the same time. Such errors share one key and count as one error. Too much plastic makes a wall thicker and a hole smaller at the same time: that is one error too, once with plus and once with minus.

**4. Four answers.**

| Answer | What it says |
|---|---|
| As drawn | All sizes exact. |
| Worst case | Every size at its worst limit at once. Very rare, but nothing inside the limits can be worse. For mechanisms it is searched by computer, not proved. |
| Root sum square | The usual spread, plus and minus 3 standard deviations. Good for simple chains. |
| Monte Carlo | The computer builds 200,000 hands with random errors and counts how many are outside the need. The range holds 99.7 % of them. |

**5. What it means for us.** These borders are our own choice:

| Verdict | Meaning |
|---|---|
| fits, also at the worst case | Nothing to do. |
| fits in practice | At most 0.3 % outside. |
| tight | Up to 5 % outside. Test on the bench, or change a size. |
| does not fit | More than 5 % outside. Change a size, the way of making it, or make it adjustable. |

**6. Where to act.** The "share of the spread" shows which size causes how much of the scatter. A better tolerance helps only on the size at the top of that list.

**Special rules for printed parts**

- Heights are made of whole layers. With 0.2 mm layers a drawn 5.75 becomes 5.8. This error is known before printing, so the real height goes in as the drawn size.
- Printed holes come out too small, small ones more than large ones.
- Printed faces under a screw have ridges. They get flatter with time, the pack gets thinner and the screw loses some force. How much is our estimate.
- Plastic grows more than steel when it gets warm. No figure for printed PET-CF was found, so we use printed PETG with glass fiber as a stand-in.

**What it leaves out:** bending under load, wear, moisture and creep, unless a line in the list says so. Errors of parts that nobody checked, such as a wrong drill, are not in it either.

**Check:** `python test_stack.py` compares the tool with cases worked out by hand, among them three parts in a row, a common shrinkage and a four-bar linkage. All must pass.
