import { assetUrl } from "../api/client";
import type { Ad } from "../api/types";

const DEMO_IMAGES: Record<string, string> = {
  "iPhone 13 128GB - Midnight": "iphone.jpg",
  "Honda City 2018 VX Petrol": "car.jpg",
  "Wooden 3-Seater Sofa": "sofa.jpg",
  "Royal Enfield Classic 350 (2020)": "motorcycle.jpg",
  "Dell Inspiron 15 Laptop i5 11th Gen": "laptop.jpg",
  "Samsung Galaxy S21 FE 5G": "samsung.jpg",
  "Hero Sprint 21-Speed Bicycle": "bicycle.jpg",
  "Cricket Kit - Full Set": "cricket.jpg",
  "Levi's Denim Jacket (Size M)": "jacket.jpg",
  "2BHK Flat for Rent - Koramangala": "apartment.jpg",
};

export function adImageUrl(ad: Pick<Ad, "title" | "image_url">): string {
  if (ad.image_url) return assetUrl(ad.image_url);
  const demoImage = DEMO_IMAGES[ad.title];
  return demoImage ? `/demo/${demoImage}` : assetUrl(null);
}