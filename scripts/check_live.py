"""Checks a deployed copy of the app from the outside.

    python -m scripts.check_live https://optioken.vercel.app

Run it after a change to the hosting or its settings. It leaves one example report there,
and running it again does not add another.
"""

import re
import sys

import httpx2

from optioken.pages import CONTENT_POLICY
from optioken.report import build_report, headline
from optioken.workload import EXAMPLE

# The hosting packs these files with the app, but nobody should be able to read them.
HIDDEN = ["/app.py", "/.env", "/requirements.txt", "/optioken/settings.py"]


def main(address: str) -> int:
    results: list[bool] = []

    def check(name: str, works: bool) -> None:
        results.append(works)
        print("ok  " if works else "FAIL", name)

    with httpx2.Client(base_url=address, timeout=30) as web:
        health = web.get("/health")
        check("The database answers", health.status_code == 200)
        if health.status_code == 200:
            state = health.json()
            print("     AI helper:", "on" if state["ai"] else "off, it has no key")
            print("     Email:", "on" if state["email"] else "off, it has no key")

        made = web.post("/reports", json=EXAMPLE.model_dump() | {"draft": "check_live"})
        check("It saves a report", made.status_code == 200)
        if made.status_code == 200:
            page = web.get(made.json()["url"])
            title, _ = headline(build_report(EXAMPLE).model_dump())
            check("The report has the numbers that this code finds", title in page.text)
            check("Search engines leave it out", 'content="noindex"' in page.text)
            policy = page.headers.get("content-security-policy")
            check("Only our own scripts can run on it", policy == CONTENT_POLICY)
            image = re.search(r'property="og:image" content="([^"]+)"', page.text)
            check(
                "Its link preview is a picture on this site",
                image is not None
                and image[1].startswith(address)
                and web.get(image[1]).content.startswith(b"\x89PNG"),
            )

        hidden = all(web.get(path).status_code == 404 for path in HIDDEN)
        check("Our source files and settings are hidden", hidden)
        alerts = web.get("/tasks/price-alerts")
        check("Strangers cannot send the price alerts", alerts.status_code == 401)

    print(f"{sum(results)} of {len(results)} passed")
    return 0 if all(results) else 1


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python -m scripts.check_live ADDRESS")
    sys.exit(main(sys.argv[1].rstrip("/")))
