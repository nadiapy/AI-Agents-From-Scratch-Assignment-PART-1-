import httpx
from pydantic import BaseModel, Field

from agent.tools.tool import Tool


class CurrencyArgs(BaseModel):
    amount: float = Field(gt=0, description="The amount of money to convert (e.g. 100).")
    from_currency: str = Field(
        description="3-letter ISO currency code to convert from (e.g. 'USD', 'EUR', 'GBP')."
    )
    to_currency: str = Field(
        description="3-letter ISO currency code to convert to (e.g. 'PKR', 'EUR', 'JPY')."
    )


def convert_currency(args: CurrencyArgs) -> str:
    src = args.from_currency.upper().strip()
    dst = args.to_currency.upper().strip()
    try:
        resp = httpx.get(f"https://open.er-api.com/v6/latest/{src}", timeout=10)
        resp.raise_for_status()
        data = resp.json()
        if data.get("result") != "success":
            return f"Unknown source currency: '{src}'."

        rates = data.get("rates", {})
        if dst not in rates:
            return f"Unknown target currency: '{dst}'."

        rate = rates[dst]
        converted = args.amount * rate
        return f"{args.amount:.2f} {src} = {converted:.2f} {dst} (rate: 1 {src} = {rate:.4f} {dst})"
    except httpx.HTTPError as err:
        return f"Failed to fetch exchange rate: {err}"


currency_tool = Tool(
    name="convert_currency",
    description="Convert an amount from one currency to another using live exchange rates.",
    args=CurrencyArgs,
    execute=convert_currency,
)
