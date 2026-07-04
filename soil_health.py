def calculate_soil_health(ph, nitrogen, phosphorus, potassium):

    score = 100

    if ph < 5.5 or ph > 8.0:
        score -= 20

    if nitrogen < 40:
        score -= 20

    if phosphorus < 30:
        score -= 20

    if potassium < 30:
        score -= 20

    if score >= 80:
        status = "Excellent"

    elif score >= 60:
        status = "Good"

    elif score >= 40:
        status = "Average"

    else:
        status = "Poor"

    return score, status