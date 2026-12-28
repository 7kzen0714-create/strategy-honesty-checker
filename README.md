# Strategy Honesty Checker

**Does a moving-average crossover rule actually help — or does it just look
good in one cherry-picked chart?**

A small, reproducible tool that tests the classic MA5/MA20 crossover rule
against a buy-and-hold baseline across 200 synthetic market paths per regime,
and reports the median outcome instead of the best-looking one.

## Run it

```bash
python3 main.py
```

Python 3, standard library only. No dependencies, no API keys, no network.
Output is printed to the terminal and saved to `results.json`.
Every run produces identical numbers (fixed seeds).

## Problem and intended users

Beginners learning technical analysis often see a single backtest chart where
a rule "works" and conclude it will keep working. This project shows why one
chart is not evidence: the same rule is run on hundreds of paths, in two
different market regimes, with trading costs and a fair baseline.

## Method

- **Data:** synthetic only, generated in code with fixed seeds.
  - *Trend regime:* geometric random walk, daily drift +0.16%, volatility 0.9%.
  - *Ranging regime:* mean-reverting process around 100.
  - 250 trading days per path, 200 paths per regime.
- **Rule:** hold when MA5 > MA20, stay in cash otherwise. The signal uses
  today's close and the position applies from tomorrow (no look-ahead).
- **Costs:** 0.1% charged on every position switch.
- **Baseline:** buy-and-hold over the identical period and path.

## Evaluation results (median of 200 seeds)

| Regime | Strategy return | Buy-hold return | Strategy max drawdown | Buy-hold max drawdown | Median trades | Beat baseline |
|---|---|---|---|---|---|---|
| Trend | +29.1% | +50.2% | -6.9% | -6.9% | 13 | 2% of seeds |
| Ranging | -16.0% | +0.1% | -21.7% | -15.8% | 18 | 4% of seeds |

Reading: in a rising market the rule earns less than simply holding, because
it sits in cash during part of the rise and pays switching costs. In a
ranging market it repeatedly buys after small rises and sells after small
falls ("whipsaw"), losing money while buy-and-hold is roughly flat.

## Limitations and risks

- Synthetic data is not a real market: no gaps, no liquidity limits, no
  taxes, no slippage beyond the flat 0.1% cost, cash earns 0%.
- Only two stylised regimes and one parameter pair (5/20) are tested;
  other parameters or regimes could behave differently — which is itself
  the overfitting risk this project warns about.
- Past or simulated performance does not predict future returns.
- This is an educational tool. It does not promise returns and does not
  provide personalized investment advice. Verify any strategy on data it
  was not tuned on before trusting it.

## Attribution

- Data: generated synthetically in `main.py`; no external dataset.
- Libraries: Python standard library only.
- Built with AI assistance (Muse) for code scaffolding and evaluation
  design; problem choice, interpretation and final submission by the author.
  <!-- 7: 提交前把这一句改成你自己的说法，并确认符合比赛规则 -->

## What to personalise before submitting

- [ ] 项目名 / 一句话介绍改成你的
- [ ] 补一段你自己的话：为什么选双均线、你原本以为结果会怎样
- [ ] 决定要不要加一个简单界面或图表（可选，视频/demo 非必需）
- [ ] 建公开 GitHub 仓库，推送本文件夹，链接填进 Devpost 草稿
