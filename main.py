"""Strategy Honesty Checker — AI in Finance hackathon starter.

Question: does a simple MA5/MA20 crossover rule actually help, or does it
just look good in one cherry-picked chart?

Method (stdlib only, fully reproducible):
- Synthetic data only. Two regimes, 250 trading days each:
  * trend   : geometric random walk with positive drift
  * ranging : mean-reverting (Ornstein-Uhlenbeck style) around 100
- Rule: hold when MA5 > MA20, stay in cash otherwise.
  Position is lagged one day (no look-ahead). Each switch costs 0.1%.
- Baseline: buy-and-hold over the same period.
- Evaluation: 200 seeds per regime, report medians — not the best seed.

This is an educational tool. It does not promise returns and is not
personalized investment advice.
"""
import json
import math
import random
import statistics

DAYS = 250
SEEDS = 200
COST = 0.001  # 0.1% per position switch


def simulate_trend(rng):
    prices = [100.0]
    for _ in range(DAYS - 1):
        prices.append(prices[-1] * math.exp(rng.gauss(0.0016, 0.009)))
    return prices


def simulate_ranging(rng):
    prices = [100.0]
    for _ in range(DAYS - 1):
        prices.append(prices[-1] + 0.07 * (100 - prices[-1]) + rng.gauss(0, 1.5))
    return prices


def moving_average(prices, window):
    out = [None] * len(prices)
    total = 0.0
    for i, p in enumerate(prices):
        total += p
        if i >= window:
            total -= prices[i - window]
        if i >= window - 1:
            out[i] = total / window
    return out


def max_drawdown(equity):
    peak = equity[0]
    worst = 0.0
    for v in equity:
        peak = max(peak, v)
        worst = min(worst, v / peak - 1)
    return worst


def backtest(prices):
    ma5 = moving_average(prices, 5)
    ma20 = moving_average(prices, 20)
    # signal known at close of day i, position applied from day i+1
    position = [0.0] * len(prices)
    for i in range(len(prices) - 1):
        if ma20[i] is not None and ma5[i] > ma20[i]:
            position[i + 1] = 1.0
    equity = [1.0]
    trades = 0
    for i in range(1, len(prices)):
        switch = abs(position[i] - position[i - 1])
        trades += int(switch > 0)
        daily = position[i] * (prices[i] / prices[i - 1] - 1) - switch * COST
        equity.append(equity[-1] * (1 + daily))
    buy_hold = [p / prices[0] for p in prices]
    return {
        "strategy_return": equity[-1] - 1,
        "buy_hold_return": buy_hold[-1] - 1,
        "strategy_mdd": max_drawdown(equity),
        "buy_hold_mdd": max_drawdown(buy_hold),
        "trades": trades,
    }


def evaluate(simulate):
    rows = [backtest(simulate(random.Random(seed))) for seed in range(SEEDS)]
    med = lambda key: statistics.median(r[key] for r in rows)
    return {
        "seeds": SEEDS,
        "median_strategy_return": med("strategy_return"),
        "median_buy_hold_return": med("buy_hold_return"),
        "median_strategy_mdd": med("strategy_mdd"),
        "median_buy_hold_mdd": med("buy_hold_mdd"),
        "median_trades": med("trades"),
        "strategy_beats_baseline_share": sum(
            r["strategy_return"] > r["buy_hold_return"] for r in rows
        ) / SEEDS,
    }


def main():
    results = {
        "trend": evaluate(simulate_trend),
        "ranging": evaluate(simulate_ranging),
        "assumptions": {
            "days": DAYS,
            "cost_per_switch": COST,
            "rule": "hold when MA5 > MA20, cash otherwise, 1-day lag",
            "data": "synthetic, seeded, reproducible",
        },
    }
    for name, r in results.items():
        if name == "assumptions":
            continue
        print(f"[{name}] {r['seeds']} seeds, {DAYS} days")
        print(f"  median return   strategy {r['median_strategy_return']:+.1%}  vs buy-hold {r['median_buy_hold_return']:+.1%}")
        print(f"  median max DD   strategy {r['median_strategy_mdd']:.1%}  vs buy-hold {r['median_buy_hold_mdd']:.1%}")
        print(f"  median trades   {r['median_trades']:.0f}  (cost {COST:.1%} each switch)")
        print(f"  strategy beat baseline in {r['strategy_beats_baseline_share']:.0%} of seeds")
    print("\nSynthetic data, educational only — not investment advice.")
    with open("results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)


if __name__ == "__main__":
    main()
