import { Link, useSearchParams } from "react-router-dom";
import { adsApi } from "../api/endpoints";
import type { CategoryCode } from "../api/types";
import { AdCard } from "../components/AdCard";
import { Alert, Flash } from "../components/Alert";
import { CategoryBar } from "../components/CategoryBar";
import { OPEN_CHAT_EVENT } from "../components/ChatWidget";
import { useAsync } from "../hooks/useAsync";

export function HomePage() {
  const [params] = useSearchParams();
  const category = (params.get("category") as CategoryCode | null) ?? undefined;
  const { data: categories } = useAsync(adsApi.categories, []);
  const { data, error, loading } = useAsync(() => adsApi.list(category), [category]);
  const heading = categories?.find((c) => c.value === category)?.label ?? "Fresh recommendations";

  return (
    <>
      <CategoryBar categories={categories ?? []} selected={category} />
      <div className="container">
        <Flash />
        <section className="hero">
          <div>
            <h1>Buy &amp; sell anything near you</h1>
            <p>No searching needed &ndash; just tell our assistant what you want and it will find it for you.</p>
          </div>
          <button
            type="button"
            className="btn btn-primary"
            onClick={() => window.dispatchEvent(new Event(OPEN_CHAT_EVENT))}
          >
            Ask the assistant
          </button>
        </section>

        <h2 className="section-title">{heading}</h2>
        {error && <Alert type="error">{error}</Alert>}
        {loading && <p className="empty">Loading…</p>}
        {data && data.items.length === 0 && (
          <p className="empty">
            No ads here yet. <Link to="/ads/new">Post the first one!</Link>
          </p>
        )}
        <div className="ad-grid">{data?.items.map((ad) => <AdCard key={ad.id} ad={ad} />)}</div>
      </div>
    </>
  );
}
