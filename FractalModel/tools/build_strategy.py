#!/usr/bin/env python3
"""Generate the strategy version of AIM Fractal Model from the indicator (one source of truth).

    python FractalModel/tools/build_strategy.py

Rules applied to pine/AIM_Fractal_Model.pine:
  · the indicator() declaration becomes a strategy() declaration;
  · lines written as "<indent>//S <code>" become "<indent><code>" (orders: entry, exits, closes);
  · lines ending in "//I" are indicator-only and are dropped (e.g. the fixed account size);
  · alertcondition() calls are dropped (strategies use alert() only).
Run it after every change to the indicator and commit both files.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / 'pine'
SRC = ROOT / 'AIM_Fractal_Model.pine'
OUT = ROOT / 'AIM_Fractal_Model_Strategy.pine'

DECL = ('strategy("AIM Fractal Model · Strategy", shorttitle = "AIM FM S", overlay = true, max_lines_count = 500, '
        'max_labels_count = 500, max_boxes_count = 500, max_bars_back = 2000, pyramiding = 4, '
        'process_orders_on_close = true, initial_capital = 50000, default_qty_type = strategy.fixed, '
        'default_qty_value = 1, commission_type = strategy.commission.cash_per_contract, commission_value = 0, slippage = 0)')

HEADER = ('// GENERATED FILE — do not edit. Edit AIM_Fractal_Model.pine and run tools/build_strategy.py.\n'
          '// Orders: market entry on the close of the signal bar; a partial exit at the first target and a runner,\n'
          '// both with the stop; the stop is moved when a new HTF wick is confirmed; optional time and bias exits.\n'
          '// Size: the risk % of current equity over the stop distance (Strategy properties set capital and costs).\n')


def build(text):
    out, decl_done = [], False
    for line in text.split('\n'):
        if not decl_done and line.startswith('indicator('):
            out.append(DECL)
            decl_done = True
            continue
        m = re.match(r'^(\s*)//S (.*)$', line)
        if m:
            out.append(m.group(1) + m.group(2))
            continue
        if line.rstrip().endswith('//I') or line.lstrip().startswith('alertcondition('):
            continue
        out.append(line)
    if not decl_done:
        raise SystemExit('indicator() declaration not found')
    body = '\n'.join(out)
    return body.replace('//@version=6', HEADER + '//@version=6', 1)


if __name__ == '__main__':
    OUT.write_text(build(SRC.read_text(encoding='utf-8')), encoding='utf-8')
    print('wrote', OUT)
