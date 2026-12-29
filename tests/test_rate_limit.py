import asyncio
from http.client import HTTPException
from unittest.mock import Mock

import pytest

from discord_webhook.async_webhook import AsyncDiscordWebhook
from discord_webhook.webhook import DiscordWebhook


@pytest.mark.parametrize("webhook_class", [DiscordWebhook, AsyncDiscordWebhook])
@pytest.mark.parametrize("content", [b"", b"<html>Too many requests</html>", b"{}"])
def test_invalid_rate_limit_response(webhook_class, content):
    webhook = webhook_class("testurl")
    response = Mock(status_code=429, content=content, headers={"Via": "proxy"})
    request = Mock()

    with pytest.raises(HTTPException, match="429"):
        if webhook_class is AsyncDiscordWebhook:
            asyncio.run(webhook.handle_rate_limit(response, request))
        else:
            webhook.handle_rate_limit(response, request)
    request.assert_not_called()


def test_rate_limit_delay():
    response = Mock(content=b'{"retry_after": 1}', headers={"Via": "proxy"})
    assert DiscordWebhook._rate_limit_delay(response) == pytest.approx(1.15)
    response.headers.clear()
    with pytest.raises(HTTPException):
        DiscordWebhook._rate_limit_delay(response)
