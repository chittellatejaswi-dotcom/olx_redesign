import { describe, expect, it } from "vitest";
import { adImageUrl } from "./adImage";

describe("listing images", () => {
  it("uses a local sample photo for an existing demo listing without an upload", () => {
    expect(adImageUrl({ title: "Wooden 3-Seater Sofa", image_url: null })).toBe("/demo/sofa.jpg");
  });

  it("keeps uploaded photos ahead of sample photos", () => {
    expect(adImageUrl({ title: "Wooden 3-Seater Sofa", image_url: "/api/v1/ads/example/image" }))
      .toContain("/api/v1/ads/example/image");
  });

  it("keeps the placeholder for other listings without a photo", () => {
    expect(adImageUrl({ title: "My own listing", image_url: null })).toBe("/placeholder.svg");
  });
});