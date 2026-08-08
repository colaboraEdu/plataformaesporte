# Voluntary Product Accessibility Template (VPAT)

**Product**: BetVision AI v1.0.0
**Date**: August 2026
**Standard**: WCAG 2.1 Level AA

## Summary

| Criteria | Conformance | Remarks |
|---|---|---|
| WCAG 2.1 Level A | Partially Supports | See details below |
| WCAG 2.1 Level AA | Partially Supports | See details below |

## WCAG 2.1 Report

### 1. Perceivable

| Success Criterion | Level | Status |
|---|---|---|
| 1.1.1 Non-text Content | A | ✅ Supports — All icons have aria-labels, charts have text alternatives |
| 1.2.1 Audio-only/Video-only | A | ✅ Not applicable — No audio/video content |
| 1.3.1 Info and Relationships | A | ✅ Supports — Semantic HTML, proper heading hierarchy |
| 1.3.2 Meaningful Sequence | A | ✅ Supports — DOM order matches visual order |
| 1.4.1 Use of Color | A | ✅ Supports — EV uses +/- symbols, risk uses text labels |
| 1.4.3 Contrast (Minimum) | AA | ✅ Supports — 4.5:1 ratio for normal text, 3:1 for large text |
| 1.4.4 Resize Text | AA | ✅ Supports — Responsive up to 200% zoom |
| 1.4.5 Images of Text | AA | ✅ Supports — Text used instead of images |
| 1.4.10 Reflow | AA | ✅ Supports — Works at 320px width |
| 1.4.11 Non-text Contrast | AA | ✅ Supports — UI components have 3:1 minimum contrast |

### 2. Operable

| Success Criterion | Level | Status |
|---|---|---|
| 2.1.1 Keyboard | A | ✅ Supports — All interactive elements focusable |
| 2.1.2 No Keyboard Trap | A | ✅ Supports — Focus can always be moved |
| 2.2.1 Timing Adjustable | A | ✅ Not applicable — No time limits |
| 2.3.1 Three Flashes | A | ✅ Supports — No flashing content |
| 2.4.1 Bypass Blocks | A | ✅ Supports — Skip-to-content link |
| 2.4.3 Focus Order | A | ✅ Supports — Logical tab order |
| 2.4.4 Link Purpose | A | ✅ Supports — Descriptive link text |
| 2.4.6 Headings and Labels | AA | ✅ Supports — Descriptive headings |
| 2.4.7 Focus Visible | AA | ✅ Supports — Visible focus indicators |
| 2.5.3 Label in Name | A | ⚠️ Partial — Some ARIA labels need review |

### 3. Understandable

| Success Criterion | Level | Status |
|---|---|---|
| 3.1.1 Language of Page | A | ✅ Supports — `lang="pt-BR"` set |
| 3.2.1 On Focus | A | ✅ Supports — No focus-triggered context changes |
| 3.2.3 Consistent Navigation | AA | ✅ Supports — Sidebar consistent across pages |
| 3.3.1 Error Identification | A | ✅ Supports — Form errors shown with text |
| 3.3.2 Labels or Instructions | A | ✅ Supports — All inputs have labels |
| 3.3.4 Error Prevention | AA | ✅ Supports — Confirmation for destructive actions |

### 4. Robust

| Success Criterion | Level | Status |
|---|---|---|
| 4.1.1 Parsing | A | ✅ Supports — Valid HTML |
| 4.1.2 Name, Role, Value | A | ⚠️ Partial — Some custom components need ARIA improvement |
| 4.1.3 Status Messages | AA | ✅ Supports — Toast notifications use aria-live |

## Known Issues

1. **Charts**: Recharts components lack full keyboard navigation — target Q1 2027
2. **Command Palette**: Custom component needs ARIA role refinement
3. **Color-only indicators**: Some score badges rely partially on color — supplementing with text labels

## Testing Methodology

- Automated: axe-core, Lighthouse Accessibility
- Manual: Keyboard navigation, screen reader (NVDA, VoiceOver)
- Color contrast: WebAIM Contrast Checker

## Contact

Accessibility issues: `accessibility@betvision.ai`
Response time: 5 business days
