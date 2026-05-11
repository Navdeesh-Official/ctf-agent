import pytest
from backend.tools.core import do_web_fetch

@pytest.mark.asyncio
async def test_do_web_fetch_ssl_mocked(mocker):
    mock_client = mocker.patch("backend.tools.core.httpx.AsyncClient")

    # Need an async context manager mock
    mock_client_instance = mock_client.return_value
    mock_client_instance.__aenter__.return_value = mock_client_instance

    mock_response = mocker.Mock()
    mock_response.status_code = 200
    mock_response.reason_phrase = "OK"
    mock_response.text = "Hello World"

    # The client.request method is an async function in httpx.AsyncClient
    mock_request = mocker.AsyncMock(return_value=mock_response)
    mock_client_instance.request = mock_request

    result = await do_web_fetch("https://example.com")

    # verify=True should be in the arguments passed to httpx.AsyncClient
    mock_client.assert_called_once_with(verify=True, timeout=30.0)
    assert "Hello World" in result
