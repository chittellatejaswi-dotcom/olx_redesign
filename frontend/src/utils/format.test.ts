import { describe, expect, it } from "vitest";
import { formatCardNumber, formatExpiry, formatPrice } from "./format";

describe("format utils", () => {
  it("formats prices in the Indian numbering system", () => {
    expect(formatPrice("1234567")).toBe("₹ 12,34,567");
  });

  it("groups card digits and strips non-digits", () => {
    expect(formatCardNumber("4111-1111 11111111")).toBe("4111 1111 1111 1111");
  });

  it("inserts the expiry slash", () => {
    expect(formatExpiry("1230")).toBe("12/30");
    expect(formatExpiry("12")).toBe("12");
  });
});
