import { describe, it, expect } from "vitest";
import {
  formatCurrency,
  formatPercent,
  formatDate,
  formatTime,
  getScoreColorClass,
  getEVColorClass,
  getRiskColor,
  cn,
} from "@/lib/utils";

describe("Utils", () => {
  describe("cn", () => {
    it("merges classes", () => {
      expect(cn("foo", "bar")).toBe("foo bar");
    });

    it("handles conditionals", () => {
      expect(cn("base", false && "hidden", "visible")).toBe("base visible");
    });
  });

  describe("formatCurrency", () => {
    it("formats BRL", () => {
      expect(formatCurrency(1000)).toContain("1.000");
    });

    it("formats zero", () => {
      expect(formatCurrency(0)).toContain("0,00");
    });
  });

  describe("formatPercent", () => {
    it("formats positive", () => {
      expect(formatPercent(5.5)).toBe("+5.5%");
    });

    it("formats negative", () => {
      expect(formatPercent(-3.2)).toBe("-3.2%");
    });
  });

  describe("formatDate", () => {
    it("formats date", () => {
      const result = formatDate("2026-08-03T15:00:00Z");
      expect(result).toMatch(/\d{2}\/\d{2}\/\d{4}/);
    });
  });

  describe("formatTime", () => {
    it("formats time", () => {
      const result = formatTime("2026-08-03T15:30:00Z");
      expect(result).toMatch(/\d{2}:\d{2}/);
    });
  });

  describe("Score colors", () => {
    it("high score", () => {
      expect(getScoreColorClass(80)).toBe("score-high");
    });

    it("medium score", () => {
      expect(getScoreColorClass(50)).toBe("score-medium");
    });

    it("low score", () => {
      expect(getScoreColorClass(20)).toBe("score-low");
    });
  });

  describe("EV colors", () => {
    it("positive EV", () => {
      expect(getEVColorClass(5)).toBe("ev-positive");
    });

    it("negative EV", () => {
      expect(getEVColorClass(-3)).toBe("ev-negative");
    });
  });

  describe("Risk colors", () => {
    it("low risk", () => {
      expect(getRiskColor("low")).toContain("emerald");
    });

    it("high risk", () => {
      expect(getRiskColor("high")).toContain("orange");
    });
  });
});
