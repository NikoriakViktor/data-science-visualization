"""A fictional day from Chapter 5b. All times are local, zero-padded HH:MM."""
from dataclasses import dataclass

# request, community, parcels, delivered, recorded
LOG = (
    ("R1", "mill", 8, "09:10", "09:12"),
    ("R2", "school", 4, "09:45", "10:03"),
    ("R3", "mill", 4, "09:55", "10:14"),
    ("R4", "school", 8, "10:20", "10:22"),
)
DATES = ("2026-11-03", "2026-11-04")
TIMES = ("09:00", "09:45", "10:00", "10:03", "10:14", "11:00")
PLACES = ("all", "mill", "school")
MODES = ("known", "revised")


def labels(language):
    def tr(uk, en):
        return uk if language == "UK" else en

    return dict(
        title=tr("Кому ще телефонувати?", "Who still needs a call?"),
        hint=tr("Хлібний кошик · навчальний журнал · Київський час",
                "Bread Basket · fictional log · Kyiv time"),
        date=tr("Дата", "Date"), time=tr("До котрої години?", "Cutoff"),
        place=tr("Громада", "Community"), all=tr("Усі громади", "All communities"),
        mill=tr("Млин", "Mill"), school=tr("Школа", "School"),
        mode=tr("Що порахувати?", "What should we count?"),
        known=tr("Підтверджено на той час", "Confirmed by then"),
        revised=tr("Доставлено за уточненим журналом", "Delivered, revised log"),
        snapshot=tr("Знімок журналу", "Log snapshot"),
        missing=tr("За цей день журналу немає. Уточніть, чи надійшов файл.",
                   "No log for this day. Check whether the file arrived."),
        parcels=tr("Наборів", "Parcels"), ids=tr("Враховані заявки", "Included requests"),
        call=tr("Передзвонити щодо", "Call about"),
        done=tr("Усі підтвердили", "All confirmed"),
        note=tr("Це уточнений підсумок. Для списку дзвінків виберіть підтвердження на той час.",
                "This is a revised total. Choose confirmations to see the call list at that time."),
    )


@dataclass(frozen=True)
class Report:
    snapshot: str
    parcels: int
    included: tuple
    calls: tuple | None


def report(day, cutoff, place, mode):
    if cutoff not in TIMES or place not in PLACES or mode not in MODES:
        raise ValueError("Invalid filter")
    if day != DATES[0]:
        return None
    local = [r for r in LOG if place == "all" or r[1] == place]
    snapshot = cutoff if mode == "known" else "11:00"
    selected = [r for r in local if r[4] <= snapshot and r[3] <= cutoff]
    ids = tuple(r[0] for r in selected)
    calls = tuple(r[0] for r in local if r[0] not in ids) if mode == "known" else None
    return Report(snapshot, sum(r[2] for r in selected), ids, calls)


def view(language, day, cutoff, place, mode):
    text = labels(language)
    result = report(day, cutoff, place, mode)
    title = f"{text[place]} · {day} · {cutoff} · {text[mode]}"
    if result is None:
        return title, None, text["missing"]
    metrics = [
        (text["parcels"], str(result.parcels)),
        (text["ids"], ", ".join(result.included) or "—"),
        (text["snapshot"], result.snapshot),
    ]
    if result.calls is None:
        return title, metrics, text["note"]
    message = text["call"] + " " + ", ".join(result.calls) if result.calls else text["done"]
    return title, metrics, message
