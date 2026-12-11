import re

_GREETING = re.compile(r"^(hi+|hello|hey|namaste|good (morning|afternoon|evening))( there| bot| team)?[\s!.,]*$")
_THANKS = re.compile(r"\b(thanks|thank you|thx|ty)\b")
_SELL = re.compile(r"\b(sell|selling|post (an |my )?ad|post ads?|list (my|an) item)\b")
_ORDERS = re.compile(r"\b(my orders?|my purchases?|order history|what did i buy|my sales|sold items?)\b")
_PAYMENT = re.compile(r"\b(pay|paying|payment|payments|upi|card|refund|checkout)\b")
_SAFETY = re.compile(r"\b(safe|safety|scam|fraud|trust|secure)\b")
_ACCOUNT = re.compile(r"\b(login|log in|sign in|password|account|register|sign up|logout)\b")
_HOW_TO_BUY = re.compile(r"\bhow\b.*\b(buy|purchase)\b")
_LATEST = re.compile(
    r"\b(latest|recent|newest|new ads|all ads|all listings|everything|what'?s (new|available))\b"
)

GREETING_REPLY = (
    "Hi! I'm the Askzo assistant. Tell me what you're looking for, e.g. \"phones under 30k\", "
    "\"bikes in Delhi\" or \"show latest ads\". I can also explain how to sell or pay."
)
HOW_TO_BUY_REPLY = (
    "To buy: open any listing, click \"Buy Now\" (you'll be asked to log in), then pay by card or "
    "UPI. Tell me what you want, e.g. \"cars under 8 lakh\", and I'll find listings for you."
)

_STATIC_REPLIES = (
    (_SELL, "To sell: log in, click the \"+ SELL\" button at the top, fill in title, category, price, "
            "city, description and (optionally) a photo, then click \"Post Ad\". Your ad goes live "
            "instantly and you can manage it under \"My Ads\". When a buyer pays, the ad is marked "
            "SOLD and appears in \"My Orders\" > Sales."),
    (_ORDERS, "You can see everything you've bought and sold under \"My Orders\" (top menu, after "
              "logging in). Each entry has a payment receipt with the transaction ID."),
    (_PAYMENT, "Payments are handled securely at checkout: open a listing, click \"Buy Now\" and pay "
               "by card or UPI. We never store your full card number or CVV. After a successful "
               "payment the item is reserved for you, the ad is marked SOLD and you get a receipt "
               "under \"My Orders\". Never share OTPs or passwords in chat."),
    (_SAFETY, "Safety tips: always pay through Askzo checkout (never advance-pay outside the site), "
              "inspect the item when collecting it, meet in public places, and never share OTPs, "
              "CVV or passwords with anyone."),
    (_ACCOUNT, "Use the \"Login\" link at the top right. Demo accounts: alice / alice123, "
               "bob / bob123, charlie / charlie123."),
)


def static_reply(lower: str) -> str | None:
    """Canned answer for greetings and how-to questions, or None if this is a listing search."""
    if _GREETING.match(lower):
        return GREETING_REPLY
    if _THANKS.search(lower) and len(lower.split()) <= 5:
        return "You're welcome! Anything else I can help you find?"
    for pattern, reply in _STATIC_REPLIES:
        if pattern.search(lower):
            return reply
    return None


def is_latest_request(lower: str) -> bool:
    return bool(_LATEST.search(lower))


def is_how_to_buy(lower: str) -> bool:
    return bool(_HOW_TO_BUY.search(lower))
