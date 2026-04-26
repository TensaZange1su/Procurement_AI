import os
from clickhouse_driver import Client
import statistics

ch = Client(
    host=os.getenv("CLICKHOUSE_HOST", "clickhouse"),
    port=int(os.getenv("CLICKHOUSE_PORT", "9000")),
    user=os.getenv("CLICKHOUSE_USER", "app"),
    database=os.getenv("CLICKHOUSE_DB", "procurement"),
)


# ---------- FAIR PRICE ----------
def fair_price_analysis(enstru_code, region=None, year=None):

    query = """
        SELECT
            avg(unit_price),
            quantile(0.25)(unit_price),
            quantile(0.75)(unit_price),
            count()
        FROM procurement.fact_lots
        WHERE enstru_code = %(enstru)s
    """

    params = {"enstru": enstru_code}

    if region:
        query += " AND region = %(region)s"
        params["region"] = region

    if year:
        query += " AND year = %(year)s"
        params["year"] = year

    result = ch.execute(query, params)

    if not result or result[0][3] == 0:
        return {"error": "Нет данных"}

    avg_price, q1, q3, total = result[0]

    return {
        "avg_price": float(avg_price),
        "q1": float(q1),
        "q3": float(q3),
        "total": int(total)
    }


# ---------- VOLUME ----------
def volume_analysis(enstru_code):

    query = """
    SELECT
        year,
        sum(quantity)
    FROM fact_lots
    WHERE enstru_code = %(enstru)s
    GROUP BY year
    ORDER BY year
    """

    result = ch.execute(query, {"enstru": enstru_code})

    if not result:
        return {"error": "Нет данных"}

    return [
        {"year": y, "volume": float(v)}
        for y, v in result
    ]


# ---------- ANOMALY ----------
def price_anomaly_analysis(enstru_code, region):

    query = """
    SELECT lot_id, unit_price
    FROM fact_lots
    WHERE enstru_code = %(enstru)s
      AND region = %(region)s
    """

    result = ch.execute({
        "enstru": enstru_code,
        "region": region
    })

    if not result or len(result) < 10:
        return {"error": "Недостаточно данных"}

    prices = [r[1] for r in result]

    import numpy as np

    avg_price = float(np.mean(prices))
    std = float(np.std(prices))

    q1 = float(np.percentile(prices, 25))
    q3 = float(np.percentile(prices, 75))
    iqr = q3 - q1

    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr

    anomalies = []

    for lot_id, price in result:
        z = (price - avg_price) / std if std > 0 else 0

        if price < lower or price > upper or abs(z) > 3:
            anomalies.append({
                "lot_id": lot_id,
                "price": float(price),
                "z_score": float(z)
            })

    return {
        "summary": {
            "total_lots": len(result),
            "anomaly_count": len(anomalies),
            "iqr_lower": float(lower),
            "iqr_upper": float(upper),
            "avg_price": avg_price,
            "min": float(min(prices)),
            "max": float(max(prices))
        },
        "anomalies": anomalies[:20]
    }