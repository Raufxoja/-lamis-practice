import json
from collections import Counter
from datetime import date
from decimal import Decimal
from pathlib import Path
from urllib.request import Request, urlopen

FEED_URL = "https://lamis.badboyidrisov.workers.dev/practice/feed/9f22a2a6c6ec5ec2ecae8667d289938f/today.json"
ALPHABET = {letter: i for i, letter in enumerate("абвгдеёжзийклмнопрстуфхцчшщъыьэюя")}


def alphabetical_key(category):
    return tuple(ALPHABET.get(letter, ord(letter) + len(ALPHABET)) for letter in category)


def summarize(feed):
    day = date.fromisoformat(feed["date"]).isoformat()
    unique = {}
    for request in feed["requests"]:
        unique.setdefault(request["id"], request)

    completed = 0
    categories = Counter()
    expenses = Decimal(0)
    for request in unique.values():
        status = request["status"].strip().casefold()
        completed += status == "выполнена"
        if status == "отменена":
            continue
        categories[request["category"].strip().casefold()] += 1
        if request["cost"] is not None:
            expenses += Decimal(str(request["cost"]))

    category = min(
        categories,
        key=lambda name: (-categories[name], alphabetical_key(name)),
        default="",
    )
    category_name = category.capitalize() if category else "Нет заявок"
    report = (
        f"Дата: {day}\n"
        f"Всего заявок: {len(unique)}\n"
        f"Выполнено: {completed}\n"
        f"Самая частая категория: {category_name}\n"
        f"Сумма расходов: {int(expenses)} сум\n"
    )
    return day, report


def main():
    request = Request(
        FEED_URL,
        headers={
            "Accept": "application/json",
            "User-Agent": "lamis-practice-autopilot/1.0",
        },
    )
    with urlopen(request, timeout=30) as response:
        feed = json.load(response, parse_float=Decimal)
    day, report = summarize(feed)
    reports = Path("07-autopilot/reports")
    reports.mkdir(parents=True, exist_ok=True)
    (reports / f"{day}.md").write_text(report, encoding="utf-8")


if __name__ == "__main__":
    main()
