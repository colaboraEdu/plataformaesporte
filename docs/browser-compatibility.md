# BetVision AI — Browser Compatibility Matrix

## Supported Browsers

| Browser | Minimum Version | Status |
|---|---|---|
| Chrome | 90+ | ✅ Fully supported |
| Firefox | 88+ | ✅ Fully supported |
| Safari | 14+ | ✅ Fully supported |
| Edge | 90+ | ✅ Fully supported |
| Opera | 76+ | ✅ Supported |
| Samsung Internet | 14+ | ✅ Supported |
| iOS Safari | 14+ | ✅ Supported |
| Android Chrome | 90+ | ✅ Supported |

## Unsupported Browsers

| Browser | Reason |
|---|---|
| Internet Explorer 11 | End of life (June 2022) |
| Opera Mini | Limited JavaScript support |
| UC Browser | Inconsistent Web API support |
| KaiOS Browser | Limited feature support |

## Feature Support

| Feature | Chrome | Firefox | Safari | Edge |
|---|---|---|---|---|
| WebSocket | ✅ | ✅ | ✅ | ✅ |
| PWA / Service Worker | ✅ | ✅ | ✅ | ✅ |
| Web Push Notifications | ✅ | ✅ | ⚠️ (macOS only) | ✅ |
| Dark Mode (prefers-color-scheme) | ✅ | ✅ | ✅ | ✅ |
| CSS Grid | ✅ | ✅ | ✅ | ✅ |
| CSS Custom Properties | ✅ | ✅ | ✅ | ✅ |
| Intl (i18n) | ✅ | ✅ | ✅ | ✅ |
| Web Share API | ✅ | ✅ | ⚠️ (limited) | ✅ |
| Clipboard API | ✅ | ✅ | ✅ | ✅ |

## Screen Readers (Accessibility)

| Screen Reader | Browser | Status |
|---|---|---|
| NVDA | Chrome/Firefox | ✅ Tested |
| VoiceOver | Safari (macOS/iOS) | ✅ Tested |
| JAWS | Chrome/Edge | ✅ Tested |
| TalkBack | Android Chrome | ⚠️ Partial |

## Responsive Breakpoints

| Breakpoint | Width | Target |
|---|---|---|
| Mobile S | 320px | Small phones |
| Mobile M | 375px | iPhone SE/6/7/8 |
| Mobile L | 425px | Large phones |
| Tablet | 768px | iPads, tablets |
| Laptop | 1024px | Small laptops |
| Desktop | 1440px | Standard desktop |
| Wide | 2560px | Large monitors |

## Testing

- **Automated**: Playwright E2E tests on Chromium
- **Manual**: Tested on Chrome, Firefox, Safari, Edge
- **Visual**: Screenshot comparison on PRs (future)

## Reporting Issues

Found a browser compatibility issue?
Email: `support@betvision.ai`
Include: Browser + version, OS, screenshot, steps to reproduce.
