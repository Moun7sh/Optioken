"""Configuration from environment variables. README.md lists them all."""

import os
from typing import NamedTuple


class Settings(NamedTuple):
    origin: str  # our public address, used in emails and link previews
    database: str  # a postgres:// address, or the path of a SQLite file
    openai_key: str
    resend_key: str
    from_email: str
    leads_email: str  # where requests for a call are forwarded to
    cron_secret: str
    proxies: int  # how many proxies stand between a visitor and this app

    @property
    def email_on(self) -> bool:
        return bool(self.resend_key and self.from_email)

    @property
    def alerts_on(self) -> bool:
        return self.email_on and bool(self.cron_secret)


def settings() -> Settings:
    env = os.environ.get
    # Vercel sets these two itself.
    host, on_vercel = env("VERCEL_PROJECT_PRODUCTION_URL"), env("VERCEL")
    fallback = f"https://{host}" if host else "http://localhost:8000"
    return Settings(
        origin=(env("ORIGIN") or fallback).rstrip("/"),
        database=env("DATABASE_URL")
        or env("POSTGRES_URL")
        or env("DATABASE")
        or "optioken.db",
        openai_key=env("OPENAI_API_KEY", ""),
        resend_key=env("RESEND_KEY", ""),
        from_email=env("FROM_EMAIL", ""),
        leads_email=env("LEADS_EMAIL", ""),
        cron_secret=env("CRON_SECRET", ""),
        proxies=int(env("TRUSTED_PROXIES") or (1 if on_vercel else 0)),
    )
