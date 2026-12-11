import pytest
from fastapi.testclient import TestClient
from opensearchpy import OpenSearch

from app.container import build_container
from app.core.config import Settings
from app.db.opensearch import create_client, ensure_indices
from app.main import create_app
from app.services.embedding import HashEmbedder
from app.services.seed import seed_demo_data


@pytest.fixture(scope="session")
def settings() -> Settings:
    return Settings(
        app_env="test",
        index_prefix="askzo-test",
        embedding_provider="hash",
        anthropic_api_key="",
        seed_demo_data=False,
    )


@pytest.fixture(scope="session")
def os_client(settings: Settings) -> OpenSearch:
    client = create_client(settings)
    if not client.ping():
        pytest.skip("OpenSearch is not reachable (run `docker compose up -d`)")
    return client


@pytest.fixture
def api(settings: Settings, os_client: OpenSearch):
    """A TestClient wired to freshly created, seeded test indices."""
    os_client.indices.delete(index=f"{settings.index_prefix}-*", ignore=[404])
    ensure_indices(os_client, settings)
    embedder = HashEmbedder(settings.embedding_dim)
    container = build_container(settings, os_client, embedder)
    seed_demo_data(container.users, container.ads_repo, embedder)
    with TestClient(create_app(container=container, settings=settings)) as client:
        yield client


def login(api: TestClient, username: str, password: str) -> dict[str, str]:
    response = api.post("/api/v1/auth/login", json={"username": username, "password": password})
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}
