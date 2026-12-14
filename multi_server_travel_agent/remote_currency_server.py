from mcp.server.fastmcp import FastMCP
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse
import requests
import uvicorn

mcp = FastMCP(name='RemoteCurrencyServer',host="127.0.0.1",port=8005)

secret_token = "travel_secret_999"

class AuthenticationMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request:Request, call_next):
        if request.url.path.startswith("/mcp"):
            auth_header = request.headers.get("Authorization","")
            if auth_header != f"Bearer {secret_token}":
                return JSONResponse(
                    {
                        "error":"Unauthorized",
                        "detail":"Missing or invalid bearer token"
                    },
                    status_code=401,
                    headers={
                        "WWW-Authenticate":"Bearer"
                    }
                )
        return await call_next(request)


@mcp.tool()
def get_exchange_rate(base_currency:str,target_currency:str)->str:

    base_currency = base_currency.lower()
    target_currency = target_currency.lower()

    url = f'https://latest.currency-api.pages.dev/v1/currencies/{base_currency}.json'

    response = requests.get(url,timeout=10)
    response.raise_for_status()

    data = response.json()

    exchange_rate = data[base_currency][target_currency]

    return str(exchange_rate)



if __name__ == "__main__":
    app = mcp.streamable_http_app()
    app.add_middleware(AuthenticationMiddleware)
    uvicorn.run(app,host=mcp.settings.host,port=mcp.settings.port)







    