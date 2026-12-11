export type CategoryCode =
  | "MOBILES"
  | "CARS"
  | "BIKES"
  | "ELECTRONICS"
  | "FURNITURE"
  | "FASHION"
  | "PROPERTIES"
  | "BOOKS_SPORTS"
  | "OTHERS";

export interface Category {
  value: CategoryCode;
  label: string;
}

export interface Ad {
  id: string;
  title: string;
  description: string;
  category: CategoryCode;
  category_label: string;
  price: string;
  city: string;
  status: "ACTIVE" | "SOLD";
  seller_username: string;
  seller_name: string;
  image_url: string | null;
  created_at: string;
}

export interface AdPage {
  items: Ad[];
  total: number;
  page: number;
  size: number;
}

export interface AdDraft {
  title: string;
  description: string;
  category: CategoryCode | "";
  price: string;
  city: string;
}

export interface User {
  username: string;
  full_name: string;
  city: string | null;
}

export interface LoginResult {
  access_token: string;
  user: User;
}

export type PaymentMethod = "CARD" | "UPI";

export interface PaymentRequest {
  method: PaymentMethod;
  card_holder?: string;
  card_number?: string;
  expiry?: string;
  cvv?: string;
  upi_id?: string;
}

export interface Payment {
  transaction_id: string;
  ad_id: string;
  ad_title: string;
  buyer_username: string;
  seller_username: string;
  amount: string;
  method: PaymentMethod;
  masked_instrument: string;
  status: "SUCCESS" | "FAILED";
  failure_reason: string | null;
  created_at: string;
}

export interface Orders {
  purchases: Payment[];
  sales: Payment[];
}

export interface AdSuggestion {
  id: string;
  title: string;
  price: string;
  price_label: string;
  city: string;
}

export interface ChatReply {
  reply: string;
  ads: AdSuggestion[];
}
