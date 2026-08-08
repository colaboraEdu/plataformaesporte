import { describe, it, expect } from "vitest";
import { t, getLocale, setLocale } from "@/lib/i18n";

describe("i18n", () => {
  it("returns pt-BR by default", () => {
    expect(t("app.name")).toBe("BetVision AI");
  });

  it("returns English when locale is en", () => {
    expect(t("nav.dashboard", "en")).toBe("Dashboard");
  });

  it("returns Spanish when locale is es", () => {
    expect(t("nav.login", "es")).toBe("Entrar");
  });

  it("falls back to pt-BR for missing keys", () => {
    expect(t("app.tagline", "en")).toBe("Sports Intelligence");
  });

  it("returns key itself for unknown keys", () => {
    expect(t("nonexistent.key")).toBe("nonexistent.key");
  });
});
