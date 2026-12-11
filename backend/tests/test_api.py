from tests.conftest import login

PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 32
CARD = {
    "method": "CARD",
    "card_holder": "Test User",
    "card_number": "4111 1111 1111 1111",
    "expiry": "12/40",
    "cvv": "123",
}
AD_FORM = {
    "title": "Test Bicycle for sale",
    "description": "Barely used, selling because I am moving.",
    "category": "BIKES",
    "price": "5000",
    "city": "Pune",
}


def first_ad_id(api, **params) -> str:
    return api.get("/api/v1/ads", params=params).json()["items"][0]["id"]


class TestAuth:
    def test_login_and_me(self, api):
        headers = login(api, "alice", "alice123")
        assert api.get("/api/v1/auth/me", headers=headers).json()["username"] == "alice"

    def test_bad_credentials(self, api):
        response = api.post("/api/v1/auth/login", json={"username": "alice", "password": "nope"})
        assert response.status_code == 401

    def test_protected_endpoint_requires_token(self, api):
        assert api.get("/api/v1/me/ads").status_code == 401
        assert api.get("/api/v1/me/ads", headers={"Authorization": "Bearer junk"}).status_code == 401


class TestAds:
    def test_public_listing_and_category_filter(self, api):
        page = api.get("/api/v1/ads").json()
        assert page["total"] == 10
        bikes = api.get("/api/v1/ads", params={"category": "BIKES"}).json()
        assert {a["category"] for a in bikes["items"]} == {"BIKES"}

    def test_create_with_image_and_delete(self, api):
        headers = login(api, "bob", "bob123")
        created = api.post(
            "/api/v1/ads", data=AD_FORM, files={"image": ("a.png", PNG, "image/png")}, headers=headers
        )
        assert created.status_code == 201, created.text
        ad = created.json()
        assert ad["image_url"]
        image = api.get(ad["image_url"])
        assert image.headers["content-type"] == "image/png"

        assert api.delete(f"/api/v1/ads/{ad['id']}", headers=login(api, "alice", "alice123")).status_code == 403
        assert api.delete(f"/api/v1/ads/{ad['id']}", headers=headers).status_code == 204
        assert api.get(f"/api/v1/ads/{ad['id']}").status_code == 404

    def test_rejects_non_image_upload_and_invalid_form(self, api):
        headers = login(api, "bob", "bob123")
        bad_image = api.post(
            "/api/v1/ads", data=AD_FORM, files={"image": ("a.png", b"<html>", "image/png")}, headers=headers
        )
        assert bad_image.status_code == 400
        assert api.post("/api/v1/ads", data={**AD_FORM, "title": "x"}, headers=headers).status_code == 422


class TestPurchase:
    def test_buy_marks_sold_and_records_orders(self, api):
        ad_id = first_ad_id(api, category="BIKES")
        buyer = login(api, "alice", "alice123")
        response = api.post(f"/api/v1/ads/{ad_id}/purchase", json=CARD, headers=buyer)
        assert response.status_code == 200, response.text
        payment = response.json()
        assert payment["status"] == "SUCCESS"
        assert payment["masked_instrument"] == "VISA **** 1111"
        assert "card_number" not in payment

        assert api.get(f"/api/v1/ads/{ad_id}").json()["status"] == "SOLD"
        orders = api.get("/api/v1/me/orders", headers=buyer).json()
        assert [p["transaction_id"] for p in orders["purchases"]] == [payment["transaction_id"]]

        seller = login(api, "charlie", "charlie123")
        assert len(api.get("/api/v1/me/orders", headers=seller).json()["sales"]) == 1
        stranger = login(api, "bob", "bob123")
        assert api.get(f"/api/v1/payments/{payment['transaction_id']}", headers=stranger).status_code == 403

    def test_cannot_buy_twice_or_own_ad(self, api):
        ad_id = first_ad_id(api, category="BIKES")
        alice = login(api, "alice", "alice123")
        assert api.post(f"/api/v1/ads/{ad_id}/purchase", json=CARD, headers=alice).status_code == 200
        bob = login(api, "bob", "bob123")
        assert api.post(f"/api/v1/ads/{ad_id}/purchase", json=CARD, headers=bob).status_code == 409

        own = first_ad_id(api, category="FASHION")
        assert api.post(f"/api/v1/ads/{own}/purchase", json=CARD, headers=bob).status_code == 400

    def test_declined_card_leaves_ad_active(self, api):
        ad_id = first_ad_id(api, category="BIKES")
        declined = {**CARD, "card_number": "4000 0000 0000 0002"}
        response = api.post(
            f"/api/v1/ads/{ad_id}/purchase", json=declined, headers=login(api, "alice", "alice123")
        )
        assert response.json()["status"] == "FAILED"
        assert api.get(f"/api/v1/ads/{ad_id}").json()["status"] == "ACTIVE"

    def test_invalid_payment_details(self, api):
        ad_id = first_ad_id(api, category="BIKES")
        response = api.post(
            f"/api/v1/ads/{ad_id}/purchase",
            json={**CARD, "cvv": "1"},
            headers=login(api, "alice", "alice123"),
        )
        assert response.status_code == 400


class TestChat:
    def ask(self, api, message):
        response = api.post("/api/v1/chat", json={"message": message})
        assert response.status_code == 200
        return response.json()

    def test_filters_by_category_city_and_price(self, api):
        reply = self.ask(api, "bikes in Delhi under 10k")
        assert [a["title"] for a in reply["ads"]] == ["Hero Sprint 21-Speed Bicycle"]

    def test_semantic_keyword_search(self, api):
        reply = self.ask(api, "iphone")
        assert reply["ads"][0]["title"].startswith("iPhone 13")

    def test_static_intents(self, api):
        assert "+ SELL" in self.ask(api, "how do I sell?")["reply"]
        assert self.ask(api, "hello")["ads"] == []

    def test_sold_ads_are_not_suggested(self, api):
        ad_id = first_ad_id(api, category="BIKES")
        api.post(
            f"/api/v1/ads/{ad_id}/purchase", json=CARD, headers=login(api, "alice", "alice123")
        )
        titles = [a["title"] for a in self.ask(api, "show bikes")["ads"]]
        assert len(titles) == 1
