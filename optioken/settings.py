"""Configuration from environment variables. ENVIRONMENT_SETUP.md explains each one.

People paste these values by hand. Spaces and line breaks around a value are cut off, and
a value that cannot be right counts as missing. The app then runs without that feature and
says why in its log, which names the setting and never shows its value.
"""

import os
import re
from typing import NamedTuple

_LABEL = r"[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?"
# One address and nothing else: what browsers accept in an email field, with a dot in the
# domain. A looser rule would let "Win a prize <ada@example.com>" through.
EMAIL = rf"[a-zA-Z0-9.!#$%&'*+/=?^_`{{|}}~-]+@{_LABEL}(?:\.{_LABEL})+"

# Every character that can be seen, except quotes.
_KEY = r"[!#-&(-~]+"

# One @, no spaces, and every % starts a code such as %40. A password with other special
# characters would be torn apart, and the error would quote a piece of it.
_POSTGRES = (
    r"postgres(?:ql)?://(?:(?:[^\s@/%]|%[\da-fA-F]{2})*@)?(?:[^\s@%]|%[\da-fA-F]{2})+"
)


class Settings(NamedTuple):
    origin: str  # our public address, used in emails and link previews
    database: str  # a postgresql:// address or a SQLite file. Empty if it is unusable
    openai_key: str
    resend_key: str
    from_email: str
    leads_email: str  # where we tell Meterline about new leads
    cron_secret: str
    proxies: int  # how many proxies stand between a visitor and this app
    problems: tuple[str, ...]  # what is wrong with the settings, for the log

    @property
    def ai_on(self) -> bool:
        return bool(self.openai_key)

    @property
    def email_on(self) -> bool:
        return bool(self.resend_key and self.from_email)

    @property
    def alerts_on(self) -> bool:
        return self.email_on and bool(self.cron_secret)


def settings() -> Settings:
    problems: list[str] = []

    def env(name: str, pattern: str = ".*", meaning: str = "") -> str:
        value = os.environ.get(name, "").strip()
        if value and not re.fullmatch(pattern, value):
            problems.append(f"{name} is ignored, because it is not {meaning}.")
            return ""
        return value

    # Vercel sets these two itself.
    host, on_vercel = env("VERCEL_PROJECT_PRODUCTION_URL"), env("VERCEL")

    database = env("DATABASE_URL") or env("POSTGRES_URL")
    if database and not re.fullmatch(_POSTGRES, database):
        problems.append(
            "DATABASE_URL cannot be used. It has to look like postgresql://user:password"
            "@host/name, with special characters in the password written as codes, such "
            "as %40 for @."
        )
        database = ""  # and not a file, because nobody would notice until it is gone
    elif not database:
        database = env("DATABASE") or "optioken.db"
        if on_vercel:
            problems.append("DATABASE_URL is missing, and Vercel does not keep files.")

    one_word = "one word without spaces or quotes"
    origin = env("ORIGIN", r"https?://[^\s/]+/*", "an address like https://example.com")
    resend_key = env("RESEND_KEY", _KEY, one_word)
    from_email = env(
        "FROM_EMAIL",
        rf"{EMAIL}|[^<>\r\n]+<{EMAIL}>",
        "an address like reports@example.com or Optioken <reports@example.com>",
    )
    leads_email = env("LEADS_EMAIL", EMAIL, "one email address")
    cron_secret = env("CRON_SECRET", _KEY, one_word)
    if resend_key and not from_email:
        problems.append("Email stays off, because FROM_EMAIL is missing.")
    if resend_key and from_email and not leads_email:
        problems.append("Nobody hears about new leads, because LEADS_EMAIL is missing.")
    if resend_key and from_email and not cron_secret:
        problems.append("Price alerts stay off, because CRON_SECRET is missing.")

    return Settings(
        origin=(
            origin or (f"https://{host}" if host else "http://localhost:8000")
        ).rstrip("/"),
        database=database,
        openai_key=env("OPENAI_API_KEY", _KEY, one_word),
        resend_key=resend_key,
        from_email=from_email,
        leads_email=leads_email,
        cron_secret=cron_secret,
        proxies=int(
            env("TRUSTED_PROXIES", r"\d{1,2}", "a whole number")
            or (1 if on_vercel else 0)
        ),
        problems=tuple(problems),
    )
