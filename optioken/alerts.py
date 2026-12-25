"""Tells people when prices drop for their stack. Runs once a day.

Prices change when catalogue.py does. This job prices every watched report again, and
writes to people whose best setup became noticeably cheaper than what we last told them.
"""

import json
import logging

from pydantic import ValidationError

from optioken.engine import WORTH_IT
from optioken.mail import send_alert
from optioken.report import build_report
from optioken.store import save_report, set_alert_cost, watchers
from optioken.workload import Work

log = logging.getLogger(__name__)


def send_alerts() -> int:
    """Returns how many people we wrote to."""
    sent = 0
    for watcher in watchers():
        try:
            work = Work.model_validate(json.loads(watcher.data)["work"])
        except ValidationError:
            log.warning("Report %s can no longer be priced", watcher.report_id)
            continue
        report = build_report(work)
        if report.cost > watcher.cost * WORTH_IT or watcher.cost - report.cost < 1:
            continue
        report_id = save_report(
            report.model_dump_json(),
            f"alert:{watcher.token}",
            watcher.report_id,
            from_alert=True,
        )
        if send_alert(
            watcher.email, watcher.token, report_id, watcher.cost, report.cost
        ):
            set_alert_cost(watcher.token, report.cost)
            sent += 1
    return sent


if __name__ == "__main__":
    print(f"Sent {send_alerts()} price alerts.")
