import { useState, type ChangeEvent, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { ApiError } from "../api/client";
import { adsApi } from "../api/endpoints";
import type { AdDraft } from "../api/types";
import { Alert } from "../components/Alert";
import { useAsync } from "../hooks/useAsync";

const MAX_IMAGE_BYTES = 2 * 1024 * 1024;
const EMPTY_DRAFT: AdDraft = { title: "", description: "", category: "", price: "", city: "" };

export function PostAdPage() {
  const navigate = useNavigate();
  const { data: categories } = useAsync(adsApi.categories, []);
  const [draft, setDraft] = useState<AdDraft>(EMPTY_DRAFT);
  const [image, setImage] = useState<File | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const update = (field: keyof AdDraft) => (e: ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) =>
    setDraft((d) => ({ ...d, [field]: e.target.value }));

  function onImage(e: ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0] ?? null;
    if (file && file.size > MAX_IMAGE_BYTES) {
      setError("Image must be 2 MB or smaller.");
      e.target.value = "";
      return;
    }
    setError(null);
    setImage(file);
  }

  async function onSubmit(event: FormEvent) {
    event.preventDefault();
    setSubmitting(true);
    setError(null);
    try {
      const ad = await adsApi.create(draft, image);
      navigate(`/ads/${ad.id}`, { state: { flash: { type: "success", text: "Your ad is live!" } } });
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Could not post the ad.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="container page narrow">
      <section className="card">
        <h1>Post your ad</h1>
        {error && <Alert type="error">{error}</Alert>}
        <form className="form" onSubmit={onSubmit}>
          <label>
            Title
            <input value={draft.title} onChange={update("title")} minLength={5} maxLength={100} required />
          </label>
          <label>
            Category
            <select value={draft.category} onChange={update("category")} required>
              <option value="">Choose a category</option>
              {categories?.map((c) => (
                <option key={c.value} value={c.value}>
                  {c.label}
                </option>
              ))}
            </select>
          </label>
          <div className="row">
            <label>
              Price (₹)
              <input type="number" min={1} max={100000000} step="0.01" value={draft.price} onChange={update("price")} required />
            </label>
            <label>
              City
              <input value={draft.city} onChange={update("city")} maxLength={60} required />
            </label>
          </div>
          <label>
            Description
            <textarea rows={5} value={draft.description} onChange={update("description")} minLength={10} maxLength={2000} required />
          </label>
          <label>
            Photo (JPEG, PNG, GIF or WEBP, max 2 MB)
            <input type="file" accept="image/jpeg,image/png,image/gif,image/webp" onChange={onImage} />
          </label>
          <button type="submit" className="btn btn-primary" disabled={submitting}>
            {submitting ? "Posting…" : "Post Ad"}
          </button>
        </form>
      </section>
    </div>
  );
}
