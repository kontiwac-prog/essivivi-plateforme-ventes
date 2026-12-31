from datetime import date, datetime, time, timedelta, timezone

from app.models import Depot


def filtrer_periode(q, date_debut: date | None, date_fin: date | None):
    if date_debut:
        q = q.where(Depot.date_heure >= datetime.combine(date_debut, time.min, timezone.utc))
    if date_fin:
        lendemain = date_fin + timedelta(days=1)
        q = q.where(Depot.date_heure < datetime.combine(lendemain, time.min, timezone.utc))
    return q