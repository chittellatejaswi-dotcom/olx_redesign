# Askzo – OLX-style Marketplace

*Don't search. Just ask.*

A classifieds marketplace split into two apps:

| App | Stack | Folder |
|-----|-------|--------|
| Backend | Python 3.12, FastAPI, JWT auth | [backend/](backend) |
| Frontend | React 19, TypeScript, Vite (SPA) | [frontend/](frontend) |
| Data store | OpenSearch 2.x (Docker) – documents **and** k-NN vectors | [docker-compose.yml](docker-compose.yml) |

## Architecture
```
React SPA  --/api/v1-->  FastAPI  -->  OpenSearch
(5173)                   (8000)        (9200)
                           |-- users / ads / ad-images / payments indices
                           |-- ads.embedding : knn_vector (384-d, HNSW, cosine)
                           '-- optional Anthropic API (answers over retrieved listings)
```
- **No SQL database.** Users, ads, images and payments are OpenSearch indices (`askzo-*`). Ads are
  embedded with a local sentence model (`BAAI/bge-small-en-v1.5` via fastembed) and stored as vectors.
- **Chatbot = RAG.** The site has no search bar. A message is parsed (category / city / price) and
  retrieved with hybrid search (BM25 + k-NN, fused with reciprocal rank fusion). Claude answers over
  the retrieved listings when `ANTHROPIC_API_KEY` is set; otherwise a built-in assistant responds.
- **Concurrency.** An ad is marked SOLD with OpenSearch optimistic locking (`if_seq_no`), so it cannot
  be sold twice.
- **Security.** bcrypt passwords, JWT bearer auth, strict index mappings, magic-byte image checks,
  card number/CVV never stored or returned (only a masked instrument).

## Run locally
Prerequisites: Docker, Python 3.12+, Node 20+.

```powershell
# 1. OpenSearch (data persists in the opensearch-data volume)
docker compose up -d

# 2. Backend  (http://localhost:8000, docs at /docs)
cd backend
python -m venv .venv
.\.venv\Scripts\pip install -r requirements-dev.txt
copy .env.example .env          # optional
.\.venv\Scripts\uvicorn app.main:app --reload

# 3. Frontend (http://localhost:5173, proxies /api to :8000)
cd frontend
npm install
npm run dev
```
The first backend start downloads the embedding model (~70 MB) into `backend/.cache`, creates the
indices and seeds demo data. Set `EMBEDDING_PROVIDER=hash` to skip the download (lower quality).

### Demo users
| Username | Password   |
|----------|------------|
| alice    | alice123   |
| bob      | bob123     |
| charlie  | charlie123 |

### Sandbox payments
- Success: card `4111 1111 1111 1111` (future expiry, any 3-digit CVV) or any valid UPI ID.
- Decline: card `4000 0000 0000 0002` or UPI `fail@upi`.

To reset all data: `docker compose down -v`.

## Test
```powershell
cd backend;  .\.venv\Scripts\pytest          # needs OpenSearch running (uses askzo-test-* indices)
cd frontend; npm test; npm run build
```
Backend lint: `.\.venv\Scripts\ruff check .`

## API (prefix `/api/v1`)
`POST /auth/login` · `GET /auth/me` · `GET /categories` · `GET|POST /ads` · `GET|DELETE /ads/{id}` ·
`GET /ads/{id}/image` · `POST /ads/{id}/purchase` · `GET /payments/{txn}` · `GET /me/ads` ·
`GET /me/orders` · `POST /chat`
