"""Rate limits and the daily AI budget. ARCHITECTURE.md explains the numbers.

Counters live in the database, so they hold across servers and restarts. Each one covers
an hour or a UTC day, and is deleted after that.
"""

import hashlib
import ipaddress
import re
import time

from fastapi import HTTPException, Request

from optioken.settings import settings
from optioken.store import database

HOUR = 3600
DAY = 24 * HOUR

PER_VISITOR = {"report": 90, "intake": 12, "lead": 12}  # requests per hour
PER_RECIPIENT = 3  # emails per day
AI_BUDGET = 5_000_000  # millionths of a dollar per day, so $5


def take(name: str, limit: int, seconds: int, amount: int = 1) -> str:
    """Add to a counter and return its key, or "" if that would pass the limit."""
    if amount > limit:
        return ""
    window = int(time.time()) // seconds
    key = f"{name}:{window}"
    rows = database().run(
        """
        insert into counters (key, value, expires_at) values (?, ?, ?)
        on conflict (key) do update set value = counters.value + excluded.value
        where counters.value + excluded.value <= ?
        returning value
        """,
        key,
        amount,
        (window + 1) * seconds,
        limit,
    )
    if not rows:
        return ""
    if rows[0][0] == amount:  # the first of a new window, so clear out the old ones
        database().run("delete from counters where expires_at <= ?", window * seconds)
    return key


def give_back(key: str, amount: int) -> None:
    database().run("update counters set value = value - ? where key = ?", amount, key)


def _disguise(text: str) -> str:
    """Counters need to recognise an IP or email address, not to know it.

    The key is the database address. It contains a password and is not stored in the
    database, so a copy of the table is not enough to find the original.
    """
    key = hashlib.sha256(settings().database.encode()).digest()
    return hashlib.blake2b(text.encode(), key=key, digest_size=16).hexdigest()


def address(request: Request) -> str:
    """The visitor's IP address, or their network's if it is IPv6."""
    found = request.client.host if request.client else ""
    # Each proxy adds the address it was called from to the end of this header. Anything
    # before that comes from the visitor, who can write what they like.
    header = ",".join(request.headers.getlist("x-forwarded-for"))
    hops = [hop.strip() for hop in header.split(",") if hop.strip()]
    proxies = settings().proxies
    if 0 < proxies <= len(hops):
        found = hops[-proxies]
    try:
        ip = ipaddress.ip_address(found)
    except ValueError:
        return found
    if isinstance(ip, ipaddress.IPv6Address):
        if ip.ipv4_mapped:
            return str(ip.ipv4_mapped)
        # One household or server gets a whole /64 block, so count the block.
        return str(ipaddress.ip_network((ip, 64), strict=False))
    return str(ip)


def visit(request: Request, action: str) -> None:
    """Count a request, and refuse it if this visitor made too many this hour."""
    name = f"{action}:{_disguise(address(request))}"
    if not take(name, PER_VISITOR[action], HOUR):
        wait = HOUR - int(time.time()) % HOUR
        raise HTTPException(
            429,
            f"Too many requests from your network. Try again in {wait // 60 + 1} minutes.",
            {"Retry-After": str(wait)},
        )


def may_email(recipient: str) -> bool:
    """Nobody can use our forms to flood someone else's inbox."""
    # Mail to ada+anything@example.com arrives at ada@example.com.
    inbox = re.sub(r"\+.*@", "@", recipient.lower())
    return bool(take(f"mail:{_disguise(inbox)}", PER_RECIPIENT, DAY))
