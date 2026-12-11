import { Link, useNavigate, useParams } from "react-router-dom";
import { useState } from "react";
import { ApiError } from "../api/client";
import { adsApi } from "../api/endpoints";
import { Alert, Flash } from "../components/Alert";
import { useAuth } from "../context/AuthContext";
import { useAsync } from "../hooks/useAsync";
import { adImageUrl } from "../utils/adImage";
import { formatDateTime, formatPrice } from "../utils/format";

export function AdDetailPage() {
  const { id = "" } = useParams();
  const { user } = useAuth();
  const navigate = useNavigate();
  const { data: ad, error, loading } = useAsync(() => adsApi.get(id), [id]);
  const [actionError, setActionError] = useState<string | null>(null);

  if (loading) return <p className="empty container">Loading…</p>;
  if (error || !ad) return <div className="container page"><Alert type="error">{error ?? "Ad not found"}</Alert></div>;

  const isOwner = user?.username === ad.seller_username;
  const canBuy = ad.status === "ACTIVE" && !isOwner;

  async function remove() {
    if (!window.confirm("Delete this ad?")) return;
    try {
      await adsApi.remove(id);
      navigate("/my/ads", { state: { flash: { type: "success", text: "Ad deleted." } } });
    } catch (e) {
      setActionError(e instanceof ApiError ? e.message : "Could not delete the ad.");
    }
  }

  return (
    <div className="container page">
      <Flash />
      {actionError && <Alert type="error">{actionError}</Alert>}
      <div className="detail-grid">
        <section className="card detail-main">
          <img className="detail-img" src={adImageUrl(ad)} alt={ad.title} />
          <h3>Description</h3>
          <p className="pre-line">{ad.description}</p>
        </section>
        <aside className="detail-side">
          <div className="card">
            <div className="detail-price">{formatPrice(ad.price)}</div>
            <h1 className="detail-title">{ad.title}</h1>
            <p className="muted small">
              {ad.city} &middot; {formatDateTime(ad.created_at)}
            </p>
            {ad.status === "SOLD" && <span className="badge badge-sold">SOLD</span>}
            {canBuy &&
              (user ? (
                <Link to={`/checkout/${ad.id}`} className="btn btn-primary btn-block">
                  Buy Now
                </Link>
              ) : (
                <Link to="/login" state={{ from: `/checkout/${ad.id}` }} className="btn btn-primary btn-block">
                  Log in to buy
                </Link>
              ))}
            {isOwner && ad.status === "ACTIVE" && (
              <button type="button" className="btn btn-danger btn-block" onClick={() => void remove()}>
                Delete ad
              </button>
            )}
          </div>
          <div className="card">
            <h3>Seller</h3>
            <p>{ad.seller_name}</p>
            <p className="muted small">Category: {ad.category_label}</p>
          </div>
        </aside>
      </div>
    </div>
  );
}
