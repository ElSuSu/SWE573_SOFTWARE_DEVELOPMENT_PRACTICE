import httpx
import pytest

from backend.auth import _send_reset_email


@pytest.mark.parametrize("status", [202, 403])
def test_https_reset_delivery(monkeypatch, status):
    monkeypatch.setenv("INDIGENOUSCRAFT_RESEND_API_KEY", "test-key")
    monkeypatch.setenv("INDIGENOUSCRAFT_SMTP_FROM", "sender@example.org")
    recipient = "recipient@example.org"
    link = "https://example.org/?reset=test-token"
    requests = []

    def post(url, *, headers, json, timeout):
        requests.append(url)
        assert headers["Authorization"] == "Bearer test-key"
        assert json["to"] == [recipient]
        assert json["from"] == "sender@example.org"
        assert link in json["text"]
        return httpx.Response(status, request=httpx.Request("POST", url))

    monkeypatch.setattr(httpx, "post", post)
    if status == 403:
        with pytest.raises(httpx.HTTPStatusError):
            _send_reset_email(recipient, link)
    else:
        _send_reset_email(recipient, link)
    assert requests == ["https://api.resend.com/emails"]
