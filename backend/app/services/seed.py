import logging
import uuid
from decimal import Decimal

from app.core.security import hash_password
from app.domain import Ad, Category, User
from app.repositories.ads import AdRepository
from app.repositories.users import UserRepository
from app.services.embedding import Embedder

logger = logging.getLogger(__name__)

_USERS = [
    ("alice", "alice123", "Alice Sharma", "alice@example.com", "+91 98200 11111", "Mumbai"),
    ("bob", "bob123", "Bob Kumar", "bob@example.com", "+91 98450 22222", "Bengaluru"),
    ("charlie", "charlie123", "Charlie Singh", "charlie@example.com", "+91 98110 33333", "Delhi"),
]

# (title, description, category, price, city, seller)
_ADS = [
    ("iPhone 13 128GB - Midnight", "Excellent condition, 88% battery health, bill and box available. No scratches.",
     Category.MOBILES, "42000", "Mumbai", "alice"),
    ("Honda City 2018 VX Petrol", "Single owner, 45,000 km driven, all services at authorised centre, insurance valid.",
     Category.CARS, "725000", "Mumbai", "alice"),
    ("Wooden 3-Seater Sofa", "Solid sheesham wood sofa with cushions. 2 years old, moving out sale.",
     Category.FURNITURE, "12500", "Mumbai", "alice"),
    ("Royal Enfield Classic 350 (2020)", "Well maintained, 18,000 km, new tyres, all papers clear.",
     Category.BIKES, "135000", "Delhi", "charlie"),
    ("Dell Inspiron 15 Laptop i5 11th Gen", "16GB RAM, 512GB SSD, Windows 11, with charger. Ideal for students.",
     Category.ELECTRONICS, "38000", "Delhi", "charlie"),
    ("Samsung Galaxy S21 FE 5G", "8GB/128GB, Graphite colour, minor wear on frame, works perfectly.",
     Category.MOBILES, "24000", "Delhi", "charlie"),
    ("Hero Sprint 21-Speed Bicycle", "Gear cycle in good condition, recently serviced.",
     Category.BIKES, "6500", "Delhi", "charlie"),
    ("Cricket Kit - Full Set", "English willow bat, pads, gloves, helmet and kit bag. Used for one season.",
     Category.BOOKS_SPORTS, "3500", "Delhi", "charlie"),
    ("Levi's Denim Jacket (Size M)", "Original Levi's trucker jacket, worn a few times.",
     Category.FASHION, "1800", "Bengaluru", "bob"),
    ("2BHK Flat for Rent - Koramangala", "Semi-furnished 2BHK, 1100 sq ft, covered parking. Monthly rent.",
     Category.PROPERTIES, "32000", "Bengaluru", "bob"),
]


def seed_demo_data(users: UserRepository, ads: AdRepository, embedder: Embedder) -> None:
    """Create the demo users and sample ads. Idempotent: existing data is never overwritten."""
    by_username: dict[str, User] = {}
    for username, password, full_name, email, phone, city in _USERS:
        user = users.get(username)
        if user is None:
            user = User(
                username=username,
                password_hash=hash_password(password),
                full_name=full_name,
                email=email,
                phone=phone,
                city=city,
            )
            users.create(user)
        by_username[username] = user

    if ads.count() > 0:
        return

    for title, description, category, price, city, seller in _ADS:
        ad = Ad(
            id=uuid.uuid4().hex,
            title=title,
            description=description,
            category=category,
            price=Decimal(price),
            city=city,
            seller_username=seller,
            seller_name=by_username[seller].full_name,
        )
        ads.save(ad, embedder.embed(ad.embedding_text()))
    logger.info("Seeded %d demo ads", len(_ADS))
