import { Link } from "react-router-dom";
import { adsApi } from "../api/endpoints";
import { AdCard } from "../components/AdCard";
import { Alert, Flash } from "../components/Alert";
import { useAsync } from "../hooks/useAsync";

export function MyAdsPage() {
  const { data, error, loading } = useAsync(adsApi.mine, []);
  return (
    <div className="container page">
      <Flash />
      <h1>My Ads</h1>
      {error && <Alert type="error">{error}</Alert>}
      {loading && <p className="empty">Loading…</p>}
      {data?.length === 0 && (
        <p className="empty">
          You haven't posted any ads yet. <Link to="/ads/new">Post your first ad</Link>
        </p>
      )}
      <div className="ad-grid">{data?.map((ad) => <AdCard key={ad.id} ad={ad} />)}</div>
    </div>
  );
}
