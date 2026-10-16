
from datetime import date, timedelta
from statistics import mean


def get_cycle_information(periods, usual_cycle_length=28):
    periods = sorted(periods, key=lambda p: p.start_date)

    if not periods:
        return {
            "cycle_day": None,
            "average_length": usual_cycle_length,
            "next_period": None,
            "phase": "Not enough data"
        }

    latest_start = periods[-1].start_date
    cycle_day = (date.today() - latest_start).days + 1

    lengths = []

    for i in range(1, len(periods)):
        length = (
            periods[i].start_date - periods[i - 1].start_date
        ).days

        if 1 <= length <= 100:
            lengths.append(length)

    if lengths:
        average_length = round(mean(lengths))
    else:
        average_length = usual_cycle_length

    next_period = latest_start + timedelta(days=average_length)

    if cycle_day <= 5:
        phase = "Estimated menstrual phase"
    elif cycle_day <= max(6, average_length - 15):
        phase = "Estimated follicular phase"
    elif cycle_day <= max(6, average_length - 12):
        phase = "Estimated ovulation window"
    else:
        phase = "Estimated luteal phase"

    return {
        "cycle_day": cycle_day,
        "average_length": average_length,
        "next_period": next_period,
        "phase": phase
    }
