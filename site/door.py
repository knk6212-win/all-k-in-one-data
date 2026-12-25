"""집까지의 총액. 앱의 door.dart와 같은 셈이다. 한쪽을 고치면 다른 쪽도 고친다."""
import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Country:
    key: str
    title: str
    to: str
    sign: str
    office: str
    guide: str


# 홈페이지에서 총액을 보여 주는 나라. 영국은 준비가 끝나면 UK를 더한다.
CANADA = Country("canada", "Canada", "to Canada", "CA$", "Canada Border Services Agency",
                 "https://www.cbsa-asfc.gc.ca/import/postal-postale/dtytx-drttx-eng.html")
AUSTRALIA = Country("australia", "Australia", "to Australia", "A$", "Australian Border Force",
                    "https://www.abf.gov.au/buying-online/buying-online")
UK = Country("uk", "UK", "to the UK", "£", "GOV.UK", "https://www.gov.uk/goods-sent-from-abroad/tax-and-duty")
COUNTRIES = [CANADA, AUSTRALIA]


def usd(v):
    return f"US${v:.2f}"


def span(sign, low, high, digits, least=0):
    """'US$41–50'이나 'US$74.22'. 어림한 값은 넉넉하게, 낮은 쪽은 내리고 높은 쪽은 올린다.

    [least]보다 내려 적지는 않는다. 배송비가 없을 때 총액이 상품값보다 싸 보이지 않게 'US$13.50–15'로 적는다.
    """
    if high - low < 0.005:
        return f"{sign}{high:.{digits}f}"
    a, b = math.floor(low + 1e-6), math.ceil(high - 1e-6)
    first = f"{least:.{digits}f}" if a < least - 1e-6 else str(a)
    return f"{sign}{first}" if first == str(b) else f"{sign}{first}\u2013{b}"


def short(v):
    return str(round(v)) if v == round(v) else str(v)


@dataclass(frozen=True)
class Door:
    country: Country
    shop: str
    by: str
    goods: float
    delivery: float
    tax_low: float
    tax_high: float
    tax_name: str
    percent: str
    free: float | None
    duty: float | None
    added: bool
    over_duty: bool
    korean: bool
    starting: bool
    free_from: float | None
    rate: float

    @property
    def low(self):
        return self.goods + self.delivery + self.tax_low

    @property
    def high(self):
        return self.goods + self.delivery + self.tax_high

    @property
    def total(self):
        return ("from " if self.starting else "") + span("US$", self.low, self.high, 2, self.goods)

    @property
    def local(self):
        return span(self.country.sign, self.low * self.rate, self.high * self.rate, 0)

    @property
    def tax_text(self):
        if self.tax_high - self.tax_low < 0.005:
            return usd(self.tax_high)
        return f"up to {usd(self.tax_high)}" if self.tax_low == 0 else f"{usd(self.tax_low)} to {usd(self.tax_high)}"

    @property
    def tax_note(self):
        """세금을 언제 누구에게 내는지"""
        what = f"{self.percent} {self.tax_name}"
        line = "" if self.duty is None else f"{self.country.sign}{round(self.duty):,}"
        if self.added:
            return f"{self.shop} adds {what} when you pay." + (f" Customs duty can be added above {line}." if self.over_duty else "")
        if self.country.key == "uk":
            return (f"{self.shop} leaves tax out of its prices. You may get a bill for {what} when it arrives, and the courier can add "
                    f"a fee of its own." + (f" Customs duty can be added above {line}." if self.over_duty else ""))
        if self.country.key == "canada":
            if self.tax_high == 0:
                return f"No tax or duty on orders up to {self.country.sign}{round(self.free)}."
            return (f"Canada charges {what} when it arrives, depending on your province, and the carrier can add a handling fee. "
                    + ("No customs duty, as it is made in Korea and bought there for your own use." if self.korean else "Customs duty can be added."))
        if self.over_duty:
            return f"{self.shop} leaves tax out of its prices. Above {line} you pay tax and duty at the border."
        return f"Nothing to pay at the border up to {line}. A shop can add {what} when you pay."


def door(data, items, country):
    """같은 판매처의 상품을 한 번에 살 때 집까지의 값. 배송비를 모르면 None."""
    d, c = data["door"], country.key
    name = items[0]["shop"]
    shop = d["shops"].get(name)
    if shop is None or any(i["shop"] != name for i in items):
        return None
    goods = sum(i["price"] for i in items)
    steps = shop.get("steps") or []
    if steps:
        delivery = [s for s in steps if goods >= s[0]][-1][1]
    else:
        delivery = items[0].get("send", {}).get(c) if len(items) == 1 else None
    if delivery is None:
        return None
    tax, rate = d["taxes"][c], d["rates"][c]
    low, high = tax["percent"]
    base, local = goods + delivery if tax["withDelivery"] else goods, goods * rate
    free = tax.get("free") is not None and local <= tax["free"]
    added = c in shop.get("adds", [])
    return Door(
        country=country, shop=name, by=shop["by"], goods=goods, delivery=delivery,
        tax_low=0 if free or not added and tax.get("free") is None else base * low / 100,
        tax_high=0 if free else base * high / 100,
        tax_name=tax["name"], percent=f"{short(low)}%" if low == high else f"{short(low)}% to {short(high)}%",
        free=tax.get("free"), duty=tax.get("duty"), added=added,
        over_duty=tax.get("duty") is not None and local > tax["duty"],
        korean=all(i["madeIn"] == "Korea" for i in items), starting=any(i.get("from") for i in items),
        free_from=next((s[0] for s in steps if s[1] == 0 and s[0] > goods), None), rate=rate,
    )
