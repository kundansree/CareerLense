import asyncio
import time
from collections import OrderedDict, deque

from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


# Security configuration

REQUEST_LIMITS = {
    "/analyze": 11 * 1024 * 1024,
    "/report": 2 * 1024 * 1024
}

RATE_LIMIT = 12
RATE_WINDOW = 60
MAX_TRACKED_CLIENTS = 2048
UPLOAD_TIMEOUT = 30


class SecurityMiddleware:

    def __init__(self, app):
        self.app = app
        self.clients = OrderedDict()
        self.active_requests = 0

    async def reject(self, scope, receive, send,
                     status, message, headers=None):

        response = JSONResponse(
            status_code=status,
            content={"detail": message},
            headers={
                "Cache-Control": "no-store",
                **(headers or {})
            }
        )

        await response(scope, receive, send)

    async def __call__(self, scope, receive, send):

        if (
            scope["type"] != "http"
            or scope["method"] != "POST"
            or scope["path"] not in REQUEST_LIMITS
        ):
            await self.app(scope, receive, send)
            return

        limit = REQUEST_LIMITS[scope["path"]]

        # Check declared request size

        headers = dict(scope["headers"])
        content_length = headers.get(b"content-length")

        if content_length is not None:

            try:
                size = int(content_length)

                if size < 0:
                    raise ValueError

            except ValueError:
                await self.reject(
                    scope, receive, send, 400,
                    "Invalid request size."
                )
                return

            if size > limit:
                await self.reject(
                    scope, receive, send, 413,
                    "Request is too large."
                )
                return

        # Rate limiting

        client = scope.get("client")
        client_ip = client[0] if client else "unknown"

        now = time.monotonic()

        if client_ip not in self.clients:

            if len(self.clients) >= MAX_TRACKED_CLIENTS:
                self.clients.popitem(last=False)

            self.clients[client_ip] = deque()

        history = self.clients[client_ip]
        self.clients.move_to_end(client_ip)

        while history and now - history[0] >= RATE_WINDOW:
            history.popleft()

        if len(history) >= RATE_LIMIT:
            await self.reject(
                scope, receive, send, 429,
                "Too many requests. Please try again shortly.",
                {"Retry-After": "60"}
            )
            return

        history.append(now)

        # Limit simultaneous requests

        if self.active_requests >= 2:
            await self.reject(
                scope, receive, send, 503,
                "CareerLens is busy. Please try again shortly."
            )
            return

        self.active_requests += 1

        try:

            # Read and limit the actual request body

            body = bytearray()
            deadline = time.monotonic() + UPLOAD_TIMEOUT

            while True:

                remaining = deadline - time.monotonic()

                if remaining <= 0:
                    raise asyncio.TimeoutError

                message = await asyncio.wait_for(
                    receive(),
                    timeout=remaining
                )

                if message["type"] == "http.disconnect":
                    return

                chunk = message.get("body", b"")

                if len(body) + len(chunk) > limit:
                    await self.reject(
                        scope, receive, send, 413,
                        "Request is too large."
                    )
                    return

                body.extend(chunk)

                if not message.get("more_body", False):
                    break

            delivered = False

            async def replay_body():

                nonlocal delivered

                if not delivered:
                    delivered = True
                    return {
                        "type": "http.request",
                        "body": bytes(body),
                        "more_body": False
                    }

                return await receive()

            await self.app(scope, replay_body, send)

        except asyncio.TimeoutError:

            await self.reject(
                scope, receive, send, 408,
                "Upload timed out. Please try again."
            )

        finally:
            self.active_requests -= 1


# Privacy-safe validation errors

async def safe_validation_error(request, exc):

    return JSONResponse(
        status_code=422,
        content={
            "detail": (
                "Invalid request. Please check your "
                "uploaded file and input fields."
            )
        },
        headers={"Cache-Control": "no-store"}
    )


def configure_security(app):

    app.add_middleware(SecurityMiddleware)

    app.add_exception_handler(
        RequestValidationError,
        safe_validation_error
    )