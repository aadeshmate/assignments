
import httpx

DEFAULT_TIMEOUT = 600.0


def create_authenticated_client(
    remote_service_url: str,
    timeout: float = DEFAULT_TIMEOUT
) -> httpx.AsyncClient:
    """
    Creates an HTTP client for local A2A agent communication.

    Local agents communicate over localhost, so Google Cloud
    identity-token authentication is not required.
    """
    return httpx.AsyncClient(
        follow_redirects=True,
        timeout=timeout,
    )
