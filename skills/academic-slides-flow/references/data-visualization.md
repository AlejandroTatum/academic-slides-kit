# Choose the comparison first

Inspired by Dataviz Craft. Start with the question the audience should be able to answer by looking. Use the local components; no external library or skill is required.

| Audience question | Use | Make visible |
|---|---|---|
| How big is the result? | `big-number` | One value, its unit and a meaningful benchmark. |
| Which category is larger? | `chart-bars` | 3–7 lengths from zero. Sort by value unless the categories have a natural order. |
| Which case changed most between two observations? | `chart-slope` | The same cases at both ends, on one scale. Label both ends; emphasize the pair behind the claim. |
| How far apart are two alternatives for each case? | `chart-dumbbell` | A common numeric axis, named endpoints and an unambiguous key. The connector is a gap, not a time series. |
| Which task runs at a particular instant under each policy? | `schedule-compare` | One time origin, identical horizontal scale and labeled intervals for both schedules. |
| When did the trend change or cross a threshold? | `chart-line` | Ordered observations spaced by elapsed time. Name the threshold and mark the relevant observation. |
| Does the audience need to look up exact values across several measures? | A small table in the study guide | Units in column headers and aligned numbers. Don't connect unrelated measures. |

Two readings support “Buscar pasó de 90 a 30 ms”. They don't show a steady decline or tell us when two lines crossed. If the path matters, get the intervening measurements.

## Honesty checks before export

- Trace each value to the source and period in `.notes`. Identify simulated data on the slide. Distinguish missing observations from zero.
- Compare like with like: population, denominator, duration and aggregation. A rise from 20 % to 25 % is **5 percentage points** or **25 % relative to the start**. Say which.
- Recalculate the headline and check plotted positions against labels, including the exceptions. Keep scales consistent across comparisons; disclose a cropped range on a line chart. Don't infer causation from a before/after pair.
- Read the static chart without color or narration. Can you identify the cases, units and key difference? Check labels at presentation size and in the PDF. If they collide, narrow the question rather than shrinking type or nudging points.
