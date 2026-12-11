from datetime import UTC, datetime
from decimal import Decimal
from unittest.mock import Mock

import pytest

from app.core.config import Settings
from app.db.opensearch import ensure_indices
from app.domain import Category, PaymentMethod
from app.schemas.payment import PaymentRequest
from app.services.ads import detect_image_type
from app.services.embedding import HashEmbedder
from app.services.payment_gateway import MockPaymentGateway
from app.services.payment_validation import passes_luhn, validate_payment
from app.services.query_parser import parse_price_range, parse_query

NOW = datetime(2026, 1, 15, tzinfo=UTC)


@pytest.mark.parametrize("indices_exist", [True, False])
def test_ensure_indices_waits_for_primary_shards(indices_exist):
    client = Mock()
    client.indices.exists.return_value = indices_exist
    client.cluster.health.return_value = {"timed_out": False}
    settings = Settings(app_env="test", index_prefix="askzo-test")

    ensure_indices(client, settings)

    assert client.indices.create.call_count == (0 if indices_exist else 4)
    client.cluster.health.assert_called_once_with(
        index="askzo-test-users,askzo-test-ads,askzo-test-ad-images,askzo-test-payments",
        params={"wait_for_status": "yellow", "timeout": "60s"},
        request_timeout=65,
    )


def test_ensure_indices_reports_unavailable_shards():
    client = Mock()
    client.cluster.health.return_value = {"timed_out": True}

    with pytest.raises(RuntimeError, match="primary shards are not ready"):
        ensure_indices(client, Settings(app_env="test"))


def card(**overrides) -> PaymentRequest:
    data = {
        "method": PaymentMethod.CARD,
        "card_holder": "Test User",
        "card_number": "4111 1111 1111 1111",
        "expiry": "12/30",
        "cvv": "123",
    }
    return PaymentRequest(**{**data, **overrides})


class TestPaymentValidation:
    def test_valid_card_passes(self):
        assert validate_payment(card(), NOW) == []

    def test_bad_luhn_is_rejected(self):
        assert "Enter a valid card number." in validate_payment(card(card_number="4111111111111112"), NOW)

    def test_expired_card_is_rejected(self):
        assert "The card has expired." in validate_payment(card(expiry="01/25"), NOW)

    def test_bad_expiry_format_and_cvv(self):
        errors = validate_payment(card(expiry="13/30", cvv="12"), NOW)
        assert "Enter expiry as MM/YY." in errors
        assert "Enter a valid CVV." in errors

    @pytest.mark.parametrize("upi,valid", [("name@okbank", True), ("fail@upi", True), ("nope", False)])
    def test_upi(self, upi, valid):
        errors = validate_payment(PaymentRequest(method=PaymentMethod.UPI, upi_id=upi), NOW)
        assert (errors == []) is valid

    def test_luhn(self):
        assert passes_luhn("4111111111111111")
        assert not passes_luhn("4111111111111112")


class TestMockGateway:
    gateway = MockPaymentGateway()

    def test_card_is_masked_and_approved(self):
        response = self.gateway.charge(card(), Decimal(100))
        assert response.approved
        assert response.masked_instrument == "VISA **** 1111"
        assert response.transaction_id.startswith("TXN")

    def test_declined_card_and_upi(self):
        assert not self.gateway.charge(card(card_number="4000 0000 0000 0002"), Decimal(1)).approved
        upi = PaymentRequest(method=PaymentMethod.UPI, upi_id="fail@upi")
        assert not self.gateway.charge(upi, Decimal(1)).approved


class TestQueryParser:
    @pytest.mark.parametrize(
        "text,expected",
        [
            ("phones under 30k", (None, Decimal(30000))),
            ("cars under 8 lakh", (None, Decimal(800000))),
            ("above 5,000", (Decimal(5000), None)),
            ("between 10k and 20k", (Decimal(10000), Decimal(20000))),
            ("between 20k and 10k", (Decimal(10000), Decimal(20000))),
            ("hello", (None, None)),
        ],
    )
    def test_price_range(self, text, expected):
        assert parse_price_range(text) == expected

    def test_category_city_keywords(self):
        parsed = parse_query("show me iphone phones in Delhi under 50k", ["Delhi", "Mumbai"])
        assert parsed.category == Category.MOBILES
        assert parsed.city == "Delhi"
        assert parsed.max_price == Decimal(50000)
        assert parsed.keywords == ["iphone"]


def test_image_type_detection():
    assert detect_image_type(b"\xff\xd8\xff\xe0abc") == "image/jpeg"
    assert detect_image_type(b"\x89PNG\r\n\x1a\nxxxx") == "image/png"
    assert detect_image_type(b"GIF89a....") == "image/gif"
    assert detect_image_type(b"RIFF1234WEBPxxxx") == "image/webp"
    assert detect_image_type(b"<script>alert(1)</script>") is None


def test_hash_embedder_is_deterministic_and_normalised():
    embedder = HashEmbedder(64)
    a, b = embedder.embed("iphone 13"), embedder.embed("iphone 13")
    assert a == b
    assert sum(v * v for v in a) == pytest.approx(1.0)
    similar = sum(x * y for x, y in zip(a, embedder.embed("iphone 12"), strict=True))
    unrelated = sum(x * y for x, y in zip(a, embedder.embed("wooden sofa"), strict=True))
    assert similar > unrelated
