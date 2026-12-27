"""Optioken's web server. It only holds routes: the work happens in optioken/."""

import json
import logging
import secrets
from typing import Annotated, Any, get_args

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import HTMLResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.middleware.base import RequestResponseEndpoint
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from optioken import store
from optioken.alerts import send_alerts
from optioken.card import home_card, report_card
from optioken.catalogue import MODELS
from optioken.chart import bars
from optioken.intake import Draft, IntakeError, read
from optioken.limits import may_email, visit
from optioken.mail import forward_call, send_report
from optioken.pages import CONTENT_POLICY, EMBED_POLICY, render
from optioken.report import BIG_SAVING, build_report, headline, verdict
from optioken.settings import settings
from optioken.tiers import REQUIREMENTS, TASKS
from optioken.workload import EXAMPLE, MAX_LINES, SAMPLE, Work

log = logging.getLogger("optioken")
for problem in settings().problems:
    log.warning(problem)

MAX_BODY = 16_000  # bytes. Eight workloads need about 2,000.
PAGE = ["GET", "HEAD"]
# Pages hold nothing personal and a saved report never changes, so a CDN may keep them.
CACHE = {"Cache-Control": "public, max-age=0, s-maxage=86400"}
HEADERS = {
    "Cache-Control": "no-cache",  # for everything that does not set its own
    "Content-Security-Policy": CONTENT_POLICY,
    "Cross-Origin-Opener-Policy": "same-origin",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Strict-Transport-Security": "max-age=31536000",
    "X-Content-Type-Options": "nosniff",
}


class BodyLimit:
    """Stops reading a request once it is longer than any honest one."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        size = 0

        async def limited() -> Message:
            nonlocal size
            message = await receive()
            size += len(message.get("body", b""))
            if size > MAX_BODY:
                raise HTTPException(413, "That is more text than we accept.")
            return message

        await self.app(scope, limited, send)


app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
app.mount("/static", StaticFiles(directory="static"))
app.add_middleware(BodyLimit)


@app.middleware("http")
async def protect(request: Request, call_next: RequestResponseEndpoint) -> Response:
    try:
        response = await call_next(request)
    except Exception:
        log.exception("%s %s failed", request.method, request.url.path)
        response = _failure(request, 500, "This one is on us. Please try again.")
    for name, value in HEADERS.items():
        response.headers.setdefault(name, value)
    return response


# Errors. People get a page, and our own scripts get a sentence to show.

TITLES = {404: "We cannot find that page", 429: "Too many requests"}


def _failure(
    request: Request, status: int, text: str, headers: dict[str, str] | None = None
) -> Response:
    if "text/html" not in request.headers.get("accept", ""):
        return JSONResponse({"detail": text}, status, headers)
    title = TITLES.get(status, "Something went wrong")
    return HTMLResponse(
        render("message.html", title=title, text=text, unlisted=True), status, headers
    )


@app.exception_handler(StarletteHTTPException)
def refused(request: Request, error: StarletteHTTPException) -> Response:
    text = error.detail
    if text == "Not Found":  # a path without a route
        text = "Check the address, or start a new report."
    return _failure(request, error.status_code, text, dict(error.headers or {}))


@app.exception_handler(RequestValidationError)
def invalid(request: Request, error: RequestValidationError) -> Response:
    """Turn the first problem into a sentence, such as
    "Workload 2: requests should be greater than or equal to 0"."""
    first = error.errors()[0]
    place = [part for part in first["loc"] if part != "body"]
    text = first["msg"].removeprefix("Value error, ")
    if place and isinstance(place[-1], str):
        text = text.replace("Input", place[-1], 1)
    if place[:1] == ["lines"] and len(place) > 1:
        text = f"Workload {place[1] + 1}: {text}"
    return _failure(request, 422, text)


@app.exception_handler(store.StoreError)
def offline(request: Request, error: store.StoreError) -> Response:
    log.error("%s %s", error, error.__cause__)
    return _failure(
        request, 503, "Our database is not answering. Please try again in a minute."
    )


@app.exception_handler(IntakeError)
def unread(request: Request, error: IntakeError) -> Response:
    return _failure(request, error.status, str(error))


# Pages.


@app.api_route("/", methods=PAGE)
def home() -> HTMLResponse:
    catalogue = {
        "models": [
            {
                "id": model.id,
                "name": model.name,
                "provider": model.provider,
                "input": model.input,
                "output": model.output,
                "status": model.status,
            }
            for model in MODELS.values()
        ],
        "tasks": TASKS,
        "requirements": REQUIREMENTS,
        "sample": SAMPLE.model_dump(),
        "most": MAX_LINES,
    }
    page = render(
        "home.html",
        title="What could your AI stack save?",
        description=f"Price your LLM workloads on {len(MODELS)} models and see which "
        "cheaper setup still meets your quality bar.",
        path="/",
        image="/image",
        catalogue=catalogue,
        ai_on=settings().ai_on,
    )
    return HTMLResponse(page, headers=CACHE)


def _find(report_id: str) -> dict[str, Any]:
    if report_id == "example":
        return build_report(EXAMPLE).model_dump()
    data = store.load_report(report_id)
    if data is None:
        raise HTTPException(404, "There is no report at this address. Check the link.")
    found: dict[str, Any] = json.loads(data)
    return found


@app.api_route("/r/{report_id}", methods=PAGE)
def show(report_id: str) -> HTMLResponse:
    report = _find(report_id)
    title, description = headline(report)
    page = render(
        "report.html",
        title=title,
        description=description,
        path=f"/r/{report_id}",
        image=f"/image/{report_id}",
        unlisted=report_id != "example",
        id=report_id,
        example=report_id == "example",
        report=report,
        verdict=verdict(report),
        talk=report["save"] > BIG_SAVING,
        bars=bars(report),
        bands=get_args(store.SpendBand),
        email_on=settings().email_on,
        alerts_on=settings().alerts_on,
    )
    return HTMLResponse(page, headers=CACHE)


@app.api_route("/embed/{report_id}", methods=PAGE)
def embed(report_id: str) -> HTMLResponse:
    """The short version that static/embed.js puts into a blog post."""
    report = _find(report_id)
    title, _ = headline(report)
    page = render("embed.html", title=title, report=report, id=report_id)
    return HTMLResponse(page, headers=CACHE | {"Content-Security-Policy": EMBED_POLICY})


@app.api_route("/image", methods=PAGE)
def home_image() -> Response:
    return Response(home_card(), media_type="image/png", headers=CACHE)


@app.api_route("/image/{report_id}", methods=PAGE)
def report_image(report_id: str) -> Response:
    card = report_card(_find(report_id))
    return Response(card, media_type="image/png", headers=CACHE)


# What the calculator and the report page send.


class Submission(Work):
    # Changes with every edit, so sending the same form twice makes one report.
    draft: str = Field(default="", max_length=40)
    parent: str = Field(default="", max_length=40)  # the report that led here


@app.post("/reports")
def create(submission: Submission, request: Request) -> dict[str, str]:
    visit(request, "report")
    work = Work(lines=submission.lines, providers=submission.providers)
    report_id = store.save_report(
        build_report(work).model_dump_json(), submission.draft, submission.parent
    )
    return {"id": report_id, "url": f"/r/{report_id}"}


class Description(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    text: str = Field(min_length=5, max_length=1800)


@app.post("/parse")
def parse(description: Description, request: Request) -> dict[str, list[Draft]]:
    visit(request, "intake")
    return {"lines": read(description.text)}


@app.post("/lead/{report_id}")
def contact(report_id: str, lead: store.Lead, request: Request) -> dict[str, str]:
    visit(request, "lead")
    if lead.website:
        return {"message": "Thank you."}  # a bot filled in the hidden field
    if report_id == "example":
        raise HTTPException(404, "Make your own report first.")
    report = _find(report_id)
    # Saved before anything is sent, so a failing email never loses a lead.
    token, emailed = store.save_lead(report_id, lead, report["cost"])
    if lead.call:
        forward_call(lead, token, report_id, report["save"])
    if not emailed and may_email(lead.email):
        emailed = send_report(lead.email, token, report_id, report)
        if emailed:
            store.mark_emailed(token)
    # The same answer whether or not we knew this address, so nobody can find out.
    parts = []
    if lead.call:
        parts.append("Meterline has your request.")
    if lead.alerts:
        parts.append(
            "We will write when prices drop for this stack."
            if settings().alerts_on
            else "We saved your price alert, but alerts are switched off at the moment."
        )
    parts.append(
        "The report is on its way to your inbox."
        if emailed
        else "We could not email the report, so copy its link to keep it."
    )
    return {"message": " ".join(parts)}


@app.get("/forget/{token}")
def ask_to_forget(token: str) -> HTMLResponse:
    # Mail scanners open every link, so opening this one must not delete anything.
    page = render(
        "message.html",
        title="Delete your details?",
        text="We delete your email address, company, role and spend for this report, "
        "and stop its price alerts. The report stays, because it holds none of these.",
        action="Delete my details",
        unlisted=True,
    )
    return HTMLResponse(page)


@app.post("/forget/{token}")
def forget(token: str) -> HTMLResponse:
    store.delete_lead(token)
    page = render(
        "message.html",
        title="Your details are deleted",
        text="We no longer have them, and you get no more email about this report.",
        unlisted=True,
    )
    return HTMLResponse(page)


# For machines.


@app.get("/tasks/price-alerts")
def price_alerts(authorization: Annotated[str, Header()] = "") -> dict[str, int]:
    """Called once a day by the scheduler in vercel.json."""
    secret = settings().cron_secret
    expected = f"Bearer {secret}"
    if not secret or not secrets.compare_digest(
        authorization.encode(), expected.encode()
    ):
        raise HTTPException(401, "Wrong or missing secret.")
    return {"sent": send_alerts()}


@app.get("/health")
def health() -> dict[str, object]:
    store.database().run("select 1")
    config = settings()
    return {
        "status": "ok",
        "ai": config.ai_on,
        "email": config.email_on,
    }
