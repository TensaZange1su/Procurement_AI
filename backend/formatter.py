def format_anomaly(query, stats):
    print("FORMAT ANOMALY CALLED", stats)

def format_fairness(query, stats):

    if not stats or "error" in stats:
        return {"error": "Недостаточно данных"}

    avg = stats.get("avg_price", 0)
    q1 = stats.get("q1", 0)
    q3 = stats.get("q3", 0)
    total = stats.get("total", 0)

    verdict = "Анализ выполнен"

    return {
        "1_Краткий_вывод": verdict,

        "2_Использованные_данные": {
            "Запрос": query,
            "N_объектов": total
        },

        "3_Сравнение": {
            "Средняя": avg,
            "Q1": q1,
            "Q3": q3
        },

        "4_Метрика": "Avg + Quantiles",

        "5_Ограничения_и_уверенность": "Без учета инфляции и сезонности",

        "6_Top_K": []
    }


# --------------------------------------------------


def format_volume(query, stats):

    if not stats or "error" in stats:
        return {"error": "Недостаточно данных"}

    # поддержка двух форматов (старый и новый)
    if isinstance(stats, dict):
        years_data = stats.get("years_data", [])
        anomalies = stats.get("anomalies", [])
    else:
        years_data = stats
        anomalies = []

    verdict = (
        "Обнаружено нетипичное изменение объема"
        if anomalies
        else "Существенных отклонений объема не выявлено"
    )

    return {
        "1_Краткий_вывод": verdict,

        "2_Использованные_данные": {
            "Запрос": query
        },

        "3_Сравнение": years_data,

        "4_Метрика": "YoY growth > 30%",

        "5_Ограничения_и_уверенность": "Годовая агрегация",

        "6_Top_K": anomalies
    }


# --------------------------------------------------


def format_anomaly(query, stats):

    if not stats or "error" in stats:
        return {"error": "Недостаточно данных"}

    summary = stats.get("summary", {})
    anomalies = stats.get("anomalies", [])

    anomaly_count = summary.get("anomaly_count", len(anomalies))
    total_lots = summary.get("total_lots", 0)

    verdict = (
        "Обнаружены ценовые аномалии"
        if anomaly_count > 0
        else "Ценовые аномалии не обнаружены"
    )

    return {
        "1_Краткий_вывод": verdict,

        "2_Использованные_данные": {
            "Запрос": query,
            "Количество_лотов": total_lots
        },

        "3_Границы_IQR": {
            "Нижняя": summary.get("iqr_lower"),
            "Верхняя": summary.get("iqr_upper")
        },

        "4_Статистика": {
            "Средняя_цена": summary.get("avg_price"),
            "Минимальная": summary.get("min"),
            "Максимальная": summary.get("max")
        },

        "5_Аномалии": anomalies,

        "6_Метод": "IQR + z-score",

        "7_Уверенность": "Средняя"
    }