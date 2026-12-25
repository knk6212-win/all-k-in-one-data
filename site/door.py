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


def money(sign, v):
    return f"{sign}{v:,.2f}"


def usd(v):
    return money("US$", v)


def span(sign, low, high, digits, least=0):
    """'US$41–50'이나 'US$74.22'. 어림한 값은 넉넉하게, 낮은 쪽은 내리고 높은 쪽은 올린다.

    [least]보다 내려 적지는 않는다. 배송비가 없을 때 총액이 상품값보다 싸 보이지 않게 'US$13.50–15'로 적는다.
    """
    if high - low < 0.005:
        return f"{sign}{high:,.{digits}f}"
    a, b = math.floor(low + 1e-6), math.ceil(high - 1e-6)
    first = f"{least:,.{digits}f}" if a < least - 1e-6 else f"{a:,}"
    return f"{sign}{first}" if first == f"{b:,}" else f"{sign}{first}\u2013{b:,}"


def short(v):
    return str(round(v)) if v == round(v) else str(v)


@dataclass(frozen=True)
class Door:
    """집에 도착할 때까지의 값. 미국 달러이거나, 나라마다 값을 따로 매기는 가게면 그 나라 돈이다."""
    country: Country
    shop: str
    by: str
    sign: str
    goods: float
    delivery: float
    tax_low: float
    tax_high: float
    tax_name: str
    percent: str
    free: float | None
    duty: float | None
    added: bool
    included: bool
    unsure: bool
    over_duty: bool
    korean: bool
    starting: bool
    free_from: float | None
    rate: float
    note: str
    seen: str

    @property
    def low(self):
        return self.goods + self.delivery + self.tax_low

    @property
    def high(self):
        return self.goods + self.delivery + self.tax_high

    @property
    def total(self):
        return ("from " if self.starting else "") + span(self.sign, self.low, self.high, 2, self.goods)

    @property
    def local(self):
        """그 나라 돈으로는 얼마쯤인지. 이미 그 나라 돈이면 빈 글"""
        return "" if self.sign == self.country.sign else span(self.country.sign, self.low * self.rate, self.high * self.rate, 0)

    def money(self, v):
        return money(self.sign, v)

    @property
    def tax_text(self):
        if self.included:
            return "in the price"
        if self.tax_high - self.tax_low < 0.005:
            return self.money(self.tax_high)
        return f"up to {self.money(self.tax_high)}" if self.tax_low == 0 else f"{self.money(self.tax_low)} to {self.money(self.tax_high)}"

    @property
    def tax_note(self):
        """세금을 언제 누구에게 내는지"""
        what = f"{self.percent} {self.tax_name}"
        if self.included:
            return f"The price at {self.shop} already has {self.tax_name} and customs duty in it. There is nothing more to pay when it arrives."
        line = "" if self.duty is None else f"{self.country.sign}{round(self.duty):,}"
        if self.added:
            where = ", depending on your province" if self.country.key == "canada" else ""
            return f"{self.shop} adds {what} when you pay{where}." + (f" Customs duty can be added above {line}." if self.over_duty else "")
        if self.country.key == "uk":
            return (f"{self.shop} leaves tax out of its prices. You may get a bill for {what} when it arrives, and the courier can add "
                    f"a fee of its own." + (f" Customs duty can be added above {line}." if self.over_duty else ""))
        if self.unsure:
            place = ", depending on your province" if self.country.key == "canada" else ""
            return (f"{self.country.title} charges {what}{place}, and the carrier can add a handling fee. We could not see "
                    "whether you pay this tax at the checkout or when the parcel arrives. Customs duty can be added.")
        if self.country.key == "canada":
            if self.tax_high == 0:
                return f"No tax or duty on orders up to {self.country.sign}{round(self.free)}."
            return (f"Canada charges {what} when it arrives, depending on your province, and the carrier can add a handling fee. "
                    + ("No customs duty, as it is made in Korea and bought there for your own use." if self.korean else "Customs duty can be added."))
        if self.over_duty:
            return f"{self.shop} leaves tax out of its prices. Above {line} you pay tax and duty at the border."
        return f"Nothing to pay at the border up to {line}. A shop can add {what} when you pay."


def door(data, items, country):
    """같은 판매처의 상품을 한 번에 살 때 집까지의 값. 값이나 배송비를 모르면 None."""
    d, c = data["door"], country.key
    name = items[0]["shop"]
    shop = d["shops"].get(name)
    if shop is None or any(i["shop"] != name for i in items):
        return None
    own = "local" in shop  # 나라마다 그 나라 돈으로 값과 배송비를 따로 매기는 가게
    prices = [i.get("local", {}).get(c) if own else i.get("price") for i in items]
    if None in prices:
        return None
    goods = sum(prices)
    steps = (shop["local"].get(c) if own else shop.get("steps")) or []
    if steps:
        delivery = next((s[1] for s in reversed(steps) if goods >= s[0]), None)
    else:
        delivery = items[0].get("send", {}).get(c) if len(items) == 1 and not own else None
    if delivery is None:
        return None
    tax, rate = d["taxes"][c], 1 if own else d["rates"][c]
    low, high = tax["percent"]
    base, local = goods + delivery if tax["withDelivery"] else goods, goods * rate
    added, included, unsure = (c in shop.get(name, []) for name in ("adds", "includes", "unsure"))
    # 얼마까지는 세금이 없다는 규칙은 배달 때 세금을 낼 때의 것이다. 값에 세금이 들어 있으면 더 낼 것이 없다
    free = included or not added and not unsure and tax.get("free") is not None and local <= tax["free"]
    return Door(
        country=country, shop=name, by=shop["by"], sign=country.sign if own else "US$", goods=goods, delivery=delivery,
        tax_low=0 if free or unsure or not added and tax.get("free") is None else base * low / 100,
        tax_high=0 if free else base * high / 100,
        tax_name=tax["name"], percent=f"{short(low)}%" if low == high else f"{short(low)}% to {short(high)}%",
        free=tax.get("free"), duty=tax.get("duty"), added=added, included=included, unsure=unsure,
        over_duty=not included and tax.get("duty") is not None and local > tax["duty"],
        korean=all(i["madeIn"] == "Korea" for i in items), starting=any(i.get("from") for i in items),
        free_from=next((s[0] for s in steps if s[1] == 0 and s[0] > goods), None), rate=rate, note=shop.get("notes", {}).get(c) or shop.get("note", ""), seen=shop.get("seen", d.get("seen", "")),
    )


def no_door(data, item, country):
    """총액을 적지 못하는 까닭"""
    shop = data["door"]["shops"].get(item["shop"], {})
    if country.key not in shop.get("only", [country.key]):
        return f"Not sent {country.to}"
    return f"Not checked for {country.to.removeprefix('to ')}"


def price_text(item):
    """상품값. 나라마다 다르면 이 홈페이지가 보여 주는 나라의 값을 모두 적는다: 'CA$110.00 or A$100.00'"""
    if "local" not in item:
        return usd(item["price"])
    return " or ".join(money(c.sign, item["local"][c.key]) for c in COUNTRIES if c.key in item["local"])
