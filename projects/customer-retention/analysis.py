"""Estimate 90-day lapse risk and limited-horizon customer value."""
from pathlib import Path
import sqlite3

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'outputs'
KEYS = ['age_band', 'frequency_band', 'value_band']
MARGIN = 0.30


def snapshots(daily):
    dates = pd.to_datetime(daily.day, format='%Y-%m-%d')
    if (len(daily) != 19090 or daily.net_pence.sum() != 828666332
            or daily.orders.sum() != 18402 or daily.customer.nunique() != 4362
            or daily.isna().any().any() or daily.duplicated(['day', 'customer']).any()
            or dates.min() != pd.Timestamp('2010-12-01') or dates.max() != pd.Timestamp('2011-12-09')):
        raise ValueError("Daily totals or scope changed. Check the UCI extract.")
    db = sqlite3.connect(':memory:')
    try:
        daily.to_sql('daily', db, index=False)
        panel = pd.read_sql_query((ROOT / 'snapshots.sql').read_text(encoding='utf-8'), db)
    finally:
        db.close()
    return tuple(panel[panel.stage.eq(s)].copy() for s in ['fit', 'validate', 'test'])


def predict(train, future, strength):
    """Shrink sparse cell means to the pooled mean, with a fallback for new cells."""
    result = future.copy()
    for target, estimate in [('lapse', 'risk'), ('next_gbp', 'sales_estimate')]:
        if strength == 'pooled':
            result[estimate] = train[target].mean()
        elif strength == 'run_rate':
            result[estimate] = train.lapse.mean() if target == 'lapse' else result.prior_gbp * 0.9
        else:
            stats = train.groupby(KEYS)[target].agg(['sum', 'size'])
            stats[estimate] = (stats['sum'] + strength * train[target].mean()) / (stats['size'] + strength)
            result = result.join(stats[estimate], on=KEYS)
            result[estimate] = result[estimate].fillna(train[target].mean())
    return result


def evaluate(scored):
    delta = scored.sales_estimate - scored.next_gbp
    return dict(brier=((scored.risk - scored.lapse) ** 2).mean(),
                rmse_gbp=np.sqrt((delta ** 2).mean()), mae_gbp=delta.abs().mean(),
                predicted_lapse=scored.risk.mean(), actual_lapse=scored.lapse.mean(),
                expected_sales=scored.sales_estimate.mean(), actual_sales=scored.next_gbp.mean())


def select(train, validation):
    comparison = {s: evaluate(predict(train, validation, s)) for s in ['pooled', 'run_rate', 5, 25, 100]}
    options = pd.DataFrame.from_dict(comparison, orient='index').rename_axis('model')
    return options, options.brier.idxmin(), options.rmse_gbp.idxmin()


def interval(values):
    """Resample customers in one scored cohort, holding predictions fixed."""
    rng = np.random.default_rng(852)
    draws = rng.choice(np.array(values), (2000, len(values)), replace=True)
    return np.quantile(draws.mean(axis=1), [0.025, 0.975])


def economics(n, cost=1.5, basket=100, margin=MARGIN, lift=0):
    if n < 0 or basket <= 0 or not 0 < margin <= 1 or cost < 0:
        raise ValueError("Invalid commercial assumptions")
    return dict(break_even=cost / (basket * margin), incremental_gbp=n * (lift * basket * margin - cost))


def run():
    OUT.mkdir(exist_ok=True)
    fit, val, test = snapshots(pd.read_csv(ROOT / 'data/daily.csv'))
    comparison, risk_mode, value_mode = select(fit, val)
    train = pd.concat([fit, val], ignore_index=True)
    scored = predict(train, test, risk_mode)
    scored['sales_estimate'] = predict(train, test, value_mode).sales_estimate
    scored['clv_90d'] = MARGIN * scored.sales_estimate
    scored['pilot'] = (scored.risk >= .50) & (scored.prior_gbp >= 250)
    metrics = pd.DataFrame.from_dict({
        'pooled': evaluate(predict(train, test, 'pooled')),
        'run_rate': evaluate(predict(train, test, 'run_rate')),
        'selected': evaluate(scored)
    }, orient='index').rename_axis('model')
    summary = []
    for label, group in [('All eligible', scored), ('Pilot candidates', scored[scored.pilot])]:
        low, high = interval(group.lapse)
        vl, vh = interval(group.next_gbp * MARGIN)
        summary.append(dict(cohort=label, n=len(group), risk=group.risk.mean(),
                            observed=group.lapse.mean(), lower=low, upper=high,
                            clv=group.clv_90d.mean(), observed_margin=MARGIN*group.next_gbp.mean(),
                            margin_lower=vl, margin_upper=vh))
    cohorts = pd.DataFrame(summary).set_index('cohort')
    segments = scored.groupby(KEYS).agg(n=('customer', 'size'), predicted=('risk', 'mean'),
        observed=('lapse', 'mean'), clv=('clv_90d', 'mean'), realised_proxy=('next_gbp', 'mean'))
    segments['realised_proxy'] *= MARGIN
    n = int(scored.pilot.sum())
    scenarios = pd.DataFrame([
        dict(cost_gbp=cost, basket_gbp=basket, margin=MARGIN, assumed_lift=lift,
             **economics(n, cost, basket, MARGIN, lift))
        for cost in [.50, 1.50, 3] for basket in [50, 100, 150] for lift in [0, .025, .05, .10]
    ])
    for name, frame in [('validation', comparison), ('test', metrics), ('cohorts', cohorts),
                        ('segments', segments), ('economics', scenarios)]:
        frame.to_csv(OUT / (name+'.csv'), index=name != 'economics', float_format='%.6f')
    print('Cohorts', len(fit), len(val), len(test))
    print('Selected lapse and value rules', risk_mode, value_mode)
    print(comparison.to_string(), metrics.to_string(), cohorts.to_string(), sep='\n')
    return scored


if __name__ == '__main__':
    run()
