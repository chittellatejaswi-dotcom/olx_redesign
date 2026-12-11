import { json, request } from "./client";
import type {
  Ad,
  AdDraft,
  AdPage,
  Category,
  CategoryCode,
  ChatReply,
  LoginResult,
  Orders,
  Payment,
  PaymentRequest,
  User,
} from "./types";

export const authApi = {
  login: (username: string, password: string) =>
    request<LoginResult>("/auth/login", { method: "POST", body: json({ username, password }) }),
  me: () => request<User>("/auth/me"),
};

export const adsApi = {
  categories: () => request<Category[]>("/categories"),
  list: (category?: CategoryCode, page = 0, size = 24) => {
    const params = new URLSearchParams({ page: String(page), size: String(size) });
    if (category) params.set("category", category);
    return request<AdPage>(`/ads?${params}`);
  },
  get: (id: string) => request<Ad>(`/ads/${id}`),
  mine: () => request<Ad[]>("/me/ads"),
  create: (draft: AdDraft, image: File | null) => {
    const form = new FormData();
    Object.entries(draft).forEach(([key, value]) => form.append(key, value));
    if (image) form.append("image", image);
    return request<Ad>("/ads", { method: "POST", body: form });
  },
  remove: (id: string) => request<void>(`/ads/${id}`, { method: "DELETE" }),
};

export const paymentsApi = {
  purchase: (adId: string, payment: PaymentRequest) =>
    request<Payment>(`/ads/${adId}/purchase`, { method: "POST", body: json(payment) }),
  get: (transactionId: string) => request<Payment>(`/payments/${transactionId}`),
  orders: () => request<Orders>("/me/orders"),
};

export const chatApi = {
  ask: (message: string) => request<ChatReply>("/chat", { method: "POST", body: json({ message }) }),
};
