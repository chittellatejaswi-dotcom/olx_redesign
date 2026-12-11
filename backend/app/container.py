from dataclasses import dataclass

from opensearchpy import OpenSearch

from app.core.config import Settings
from app.repositories.ad_images import AdImageRepository
from app.repositories.ads import AdRepository
from app.repositories.payments import PaymentRepository
from app.repositories.users import UserRepository
from app.services.ad_search import AdSearchService
from app.services.ads import AdService
from app.services.auth import AuthService
from app.services.chat import ChatService
from app.services.embedding import Embedder
from app.services.llm import LlmClient
from app.services.payment_gateway import MockPaymentGateway
from app.services.payments import PaymentService


@dataclass(frozen=True)
class Container:
    """Composition root: every collaborator is built once at startup and injected from here."""

    settings: Settings
    client: OpenSearch
    embedder: Embedder
    users: UserRepository
    ads_repo: AdRepository
    auth: AuthService
    ads: AdService
    payments: PaymentService
    chat: ChatService


def build_container(settings: Settings, client: OpenSearch, embedder: Embedder) -> Container:
    users = UserRepository(client, settings)
    ads_repo = AdRepository(client, settings)
    images = AdImageRepository(client, settings)
    payments_repo = PaymentRepository(client, settings)

    auth = AuthService(users, settings)
    search = AdSearchService(ads_repo, embedder, settings)
    return Container(
        settings=settings,
        client=client,
        embedder=embedder,
        users=users,
        ads_repo=ads_repo,
        auth=auth,
        ads=AdService(ads_repo, images, auth, embedder, settings),
        payments=PaymentService(ads_repo, payments_repo, MockPaymentGateway()),
        chat=ChatService(ads_repo, search, LlmClient(settings)),
    )
