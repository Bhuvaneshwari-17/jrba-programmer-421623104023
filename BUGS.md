# Bugs fixed in billing.py

| # | Function | What goes wrong | Cause in the code | Fix | How I found it |
|---|---|---|---|---|---|
| 1 | round_up_kg | 2.3 kg gives 2 instead of 3 | `int()` cuts the decimal part (rounds down) | Used `math.ceil()` | The starter test `test_round_up_kg_rounds_up` failed with `assert 2 == 3` |
| 2 | chargeable_weight | Light but large box (2 kg, 40x30x20 cm) is billed 2 kg, not 5 | `min()` picked the lower weight | Changed `min` to `max` | My test for the Check-yourself values failed (got 2, expected 5) |
| 3 | parse_amount | `"Rs 1,250"` raises ValueError (a traceback) | The comma was never removed before `int()` | Added `.replace(",", "")` | My test raised `ValueError: invalid literal for int()` |
| 4 | discount_percent | Exactly Rs 5,000 gets 0% and Rs 20,000 gets 5% | Used `>` but the rules say "from" the amount, so it must be `>=` | Changed `>` to `>=` | My test on the boundary values 4999, 5000, 19999, 20000 failed |
| 5 | add_line | A second invoice keeps the lines of the first | The default `lines=[]` is created once and shared by every call | Default is `None`; a new list is made inside the function | My test called `add_line` twice and got 2 lines on the second call |
| 6 | invoice_total | The first line is missing from the subtotal, so totals are too low | `range(1, len(lines))` skips index 0 | Looped over `for line in lines` | My test with two lines expected subtotal 5500 but got 2500 |
