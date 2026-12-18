# Examples

`good.png` and `bad.png` are synthetic pictures built by `tests/patterns.py`. They are not covers for sale.

- `good.png` puts strokes in the safe zone, on a fine checker that the blur is supposed to ignore. `check` exits 0.
- `bad.png` puts the same kind of strokes in the top crop band. `check` exits 1.

```bash
python -m hongbao_cover check examples/good.png
python -m hongbao_cover check examples/bad.png
```
