import re
from dataclasses import dataclass
from decimal import Decimal

from app.domain import Category

_CUR = r"(?:rs\.?|inr|\u20b9)?\s*"
_NUM = r"(\d[\d,]*(?:\.\d+)?)(?:\s*(lakhs|lakh|lacs|lac|thousand|k|l)\b)?"

_BETWEEN = re.compile(rf"between\s*{_CUR}{_NUM}\s*(?:and|to|-)\s*{_CUR}{_NUM}")
_MAX_PRICE = re.compile(
    rf"(?:under|below|less than|upto|up to|within|max(?:imum)?|cheaper than|budget(?: of| is)?)\s*{_CUR}{_NUM}"
)
_MIN_PRICE = re.compile(
    rf"(?:above|over|more than|greater than|min(?:imum)?|at least)\s*{_CUR}{_NUM}"
)

_CATEGORY_WORDS: dict[Category, frozenset[str]] = {
    Category.MOBILES: frozenset({"mobile", "phone", "smartphone", "cellphone"}),
    Category.CARS: frozenset({"car", "sedan", "suv", "hatchback", "vehicle"}),
    Category.BIKES: frozenset(
        {"bike", "motorcycle", "motorbike", "scooter", "scooty", "bicycle", "cycle"}
    ),
    Category.ELECTRONICS: frozenset(
        {"electronic", "electronics", "laptop", "computer", "tv", "television", "camera",
         "headphone", "fridge", "refrigerator", "appliance", "ac"}
    ),
    Category.FURNITURE: frozenset(
        {"furniture", "sofa", "table", "chair", "bed", "wardrobe", "cupboard"}
    ),
    Category.FASHION: frozenset(
        {"fashion", "clothes", "clothing", "shoe", "dress", "jacket", "shirt", "watch"}
    ),
    Category.PROPERTIES: frozenset(
        {"property", "properties", "flat", "apartment", "house", "rent", "rental", "plot", "bhk", "home"}
    ),
    Category.BOOKS_SPORTS: frozenset(
        {"book", "sport", "sports", "cricket", "football", "guitar", "gym", "hobby", "hobbies", "fitness"}
    ),
}

_STOPWORDS = frozenset(
    """a an the i im me my we you your want wanna need looking look for show find get give see buy
    purchase any some with in at of to and or is are there please pls can could would under below
    above over less more than upto up within between rs inr price cheap cheaper good best ads ad
    listing listings items item available sale something what which have has do does how near
    around from max maximum min minimum thousand lakh lakhs lac lacs budget on it this that these
    those about like new used second hand old all least greater got sell selling am be by so just
    also only anything""".split()
)


@dataclass(frozen=True)
class ParsedQuery:
    category: Category | None
    min_price: Decimal | None
    max_price: Decimal | None
    city: str | None
    keywords: list[str]

    @property
    def has_filters(self) -> bool:
        return any((self.category, self.min_price, self.max_price, self.city))


def parse_query(text: str, known_cities: list[str]) -> ParsedQuery:
    lower = text.lower()
    tokens = [t for t in re.split(r"[^a-z0-9]+", lower) if t]
    city = _detect_city(lower, known_cities)
    city_words = set(city.lower().split()) if city else set()

    min_price, max_price = parse_price_range(lower)
    keywords = list(
        dict.fromkeys(
            t
            for t in tokens
            if len(t) >= 2
            and not re.search(r"\d", t)
            and t not in _STOPWORDS
            and t not in city_words
            and category_of(t) is None
        )
    )
    return ParsedQuery(_detect_category(tokens), min_price, max_price, city, keywords)


def parse_price_range(lower: str) -> tuple[Decimal | None, Decimal | None]:
    between = _BETWEEN.search(lower)
    if between:
        low = _amount(between.group(1), between.group(2))
        high = _amount(between.group(3), between.group(4))
        return (low, high) if low <= high else (high, low)

    maximum = _MAX_PRICE.search(lower)
    minimum = _MIN_PRICE.search(lower)
    return (
        _amount(minimum.group(1), minimum.group(2)) if minimum else None,
        _amount(maximum.group(1), maximum.group(2)) if maximum else None,
    )


def category_of(token: str) -> Category | None:
    singular = token[:-1] if len(token) > 3 and token.endswith("s") else token
    for category, words in _CATEGORY_WORDS.items():
        if token in words or singular in words:
            return category
    return None


def _detect_category(tokens: list[str]) -> Category | None:
    return next((c for c in map(category_of, tokens) if c is not None), None)


def _detect_city(lower: str, known_cities: list[str]) -> str | None:
    return next(
        (c for c in known_cities if re.search(rf"\b{re.escape(c.lower())}\b", lower)), None
    )


def _amount(number: str, unit: str | None) -> Decimal:
    value = Decimal(number.replace(",", ""))
    if unit is None:
        return value
    return value * (1_000 if unit in ("k", "thousand") else 100_000)
