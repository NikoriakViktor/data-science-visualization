"""CSV з браузера → чеки. Помилка пояснює, що виправити."""
import base64
import csv
import io

from pipeline import Order, orders_from_rows


def parse_upload(contents: str) -> list[Order]:
    """contents — рядок dcc.Upload: «data:text/csv;base64,…»."""
    text = base64.b64decode(contents.split(",", 1)[1]).decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text))
    missing = [name for name in Order._fields if name not in (reader.fieldnames or [])]
    if missing:
        raise ValueError("бракує стовпців: " + ", ".join(missing))
    orders = []
    for number, row in enumerate(reader, start=2):     # рядок 1 — заголовок
        try:
            orders += orders_from_rows([row])
        except (TypeError, ValueError):
            raise ValueError(f"рядок {number}: не вдалося прочитати числа") from None
        if orders[-1].total_bill <= 0 or orders[-1].size <= 0:
            raise ValueError(f"рядок {number}: сума й кількість гостей мають бути більшими за нуль")
    if not orders:
        raise ValueError("у файлі немає жодного чека")
    return orders
