
import httpx

from google.adk.agents.remote_a2a_agent import DEFAULT_TIMEOUT


def create_authenticated_client(
    remote_service_url: str,
    timeout: float = DEFAULT_TIMEOUT,
) -> httpx.AsyncClient:
    """
    Creates an unauthenticated HTTP client for local A2A communication.
    Google Cloud identity authentication is not required for localhost.
    """
    return httpx.AsyncClient(
        follow_redirects=True,
        timeout=timeout,
    )
