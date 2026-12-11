import { Link } from "react-router-dom";
import type { Ad } from "../api/types";
import { adImageUrl } from "../utils/adImage";
import { formatPrice, formatShortDate } from "../utils/format";

export function AdCard({ ad }: { ad: Ad }) {
  return (
    <Link to={`/ads/${ad.id}`} className="ad-card">
      <div className="ad-card-img">
        <img src={adImageUrl(ad)} alt={ad.title} loading="lazy" />
        {ad.status === "SOLD" && <span className="badge badge-sold">SOLD</span>}
      </div>
      <div className="ad-card-body">
        <div className="ad-price">{formatPrice(ad.price)}</div>
        <div className="ad-title">{ad.title}</div>
        <div className="ad-meta">
          <span>{ad.city}</span>
          <span>{formatShortDate(ad.created_at)}</span>
        </div>
      </div>
    </Link>
  );
}
