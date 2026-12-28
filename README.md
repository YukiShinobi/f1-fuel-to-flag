# Fuel to the finish

How much fuel must the driver save on the remaining green laps?

Repeat the same starting fuel and target reserve across the forecast. Set can_save to 0 for a fixed burn such as a neutralised lap. Allocate the shortfall proportionally across flexible laps. Feasibility here only tests arithmetic against zero burn. Practical fuel saving is more constrained.

## Try it

Use Python 3.10 or later. All calculations run locally with the standard library.

```sh
python fuel_to_flag.py
python fuel_to_flag.py example.csv
python -m unittest -v
```

Copy [example.csv](example.csv) to try another scenario. Pass its path as the first argument.
The parser accepts UTF-8 CSV, ignores extra named columns and rejects duplicate headers,
missing measurements and non-finite numbers. Input errors go to stderr with exit code 2.

## Input

| Column | Accepted values |
| --- | --- |
| `lap` | integer starting at 1 |
| `fuel_kg` | zero or more |
| `reserve_kg` | zero or more |
| `burn_kg` | zero or more |
| `can_save` | 0 or 1 |

## Example result

```json
{
  "forecast_finish_kg": -0.4,
  "saving_needed_kg": 1.2,
  "flexible_burn_reduction_pct": 15.7895,
  "within_budget_after_saving": true
}
```

The example uses synthetic data. This independent F1 engineering exercise makes no claim about an actual team or race.

## Reproduce the result

The forecast ends at −0.4 kg without savings, so reaching the target reserve requires 1.2 kg saved, or about 15.79% of flexible burn. That percentage is conditional on the supplied idealised burn and flexibility, not a real driver instruction.

Local verification (28 December 2026): `python -m unittest -v` and the sample CSV command above; **5 tests passed** using Python 3.12. The bundled synthetic CSV also ran successfully.
