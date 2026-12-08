from datetime import date, timedelta


def lundi_de_la_semaine(d_ref=None):
    d = d_ref or date.today()
    return d - timedelta(days=d.weekday())
