# 03 — Design System

## 1. Brand Read of the Logo
White line-art sports car with **red accent strokes** (grille, roofline, underline) and a **serif** "SINHA MOTORS" wordmark, on transparent background.
→ The site must be **dark, premium, red-accented**: think performance-brand showroom, not a classifieds portal.
The white logo requires dark backgrounds. Red is the single accent colour — use it sparingly so it stays powerful.

## 2. Color Tokens
Define as CSS variables + Tailwind theme colors.

| Token | Hex | Use |
|---|---|---|
| `--ink-950` | `#07070A` | Page background (hero, footer) |
| `--ink-900` | `#0D0D11` | Primary dark surface |
| `--ink-800` | `#15151B` | Cards on dark |
| `--ink-700` | `#1F1F27` | Borders / dividers on dark |
| `--ink-500` | `#5B5C66` | Muted text on light |
| `--silver-300` | `#B8BAC2` | Secondary text on dark |
| `--silver-100` | `#E9EAEE` | Light borders |
| `--paper` | `#F6F6F8` | Light section background |
| `--white` | `#FFFFFF` | Text on dark, cards on light |
| `--red-600` | `#E10F1A` | **Primary accent** (CTA, active, badges) — sampled to match logo red |
| `--red-700` | `#B90C15` | Hover / pressed |
| `--red-500` | `#F23B44` | Highlights on dark |
| `--red-100` | `#FDE7E8` | Tinted backgrounds on light |
| `--wa-green` | `#25D366` | **WhatsApp buttons only** |
| `--success` / `--warning` | `#16A34A` / `#F59E0B` | Status |

Rules: alternate **dark ↔ light** sections for rhythm (dark hero → light featured grid → dark why-us → light testimonials → dark CTA/footer). Red text on dark must be ≥ `--red-500`. Check contrast ≥ 4.5:1.
Before final, sample the exact red from `assets/logo.png` and adjust `--red-600` if it differs noticeably.

## 3. Typography (self-hosted `woff2`, `font-display: swap`, preloaded)
- **Headings: `Playfair Display`** (600/700) — echoes the logo's serif wordmark; conveys heritage and trust. Use for H1–H3, big numbers.
- **Body & UI: `Manrope`** (400/500/600/700) — clean, modern, highly legible; excellent numerals for prices/specs.
- Optional micro-labels: Manrope 600, uppercase, letter-spacing `0.14em`, 12 px (eyebrows, badges).
- Fallbacks: `Georgia, serif` / `system-ui, sans-serif`. Subset to Latin; variable fonts where available.
- Scale (fluid `clamp`): H1 `clamp(2.4rem, 5vw+1rem, 4.5rem)`, H2 `clamp(1.8rem, 3vw+1rem, 3rem)`, H3 1.5rem, body 1rem/1.65, small 0.875rem.

## 4. Layout & Spacing
- Container max 1280 px (`px-5` mobile, `px-8` desktop). 12-col grid. 8-pt spacing scale.
- Section vertical padding: `py-16` mobile / `py-24` desktop.
- Radius: 14 px cards, 999 px pills/buttons, 20 px media. Soft shadows on light; 1 px `ink-700` borders on dark.
- Breakpoints: 390 / 640 / 768 / 1024 / 1280 / 1536.

## 5. Components
- **Button**: Primary (red, white text), Secondary (outline white/ink), WhatsApp (green), Ghost. Height 48 px, min tap 44 px. Hover: slight lift + arrow nudge.
- **Header**: transparent → `ink-950/85` + backdrop-blur after 40 px scroll; hides on scroll-down, shows on scroll-up. Mobile: full-screen slide-in menu.
- **Hero**: full-viewport (`100svh`), dark gradient overlay (bottom→top) for text legibility, eyebrow + H1 + sub + 2 CTAs, slide progress bars, slow Ken-Burns scale 1→1.06 (disabled under reduced motion). Quick Search floats over the hero bottom edge.
- **Car Card**: 4:3 media with slideshow, red status badge top-left, image counter top-right, price in Playfair, spec row with 16 px line icons, hover: card lifts 4 px, arrows fade in.
- **Section header**: eyebrow (red, uppercase) + H2 + optional "View all →".
- **Spec table**: two-column zebra, icons optional.
- **Brand strip**: monochrome logos, color on hover.
- **Testimonial card**, **Stat counter** (count-up on view), **FAQ accordion** (details/summary), **Breadcrumbs**, **Toasts** for form success.
- **Icons**: single SVG sprite, 1.5 px stroke (Lucide/Phosphor style). No icon fonts.

## 6. Motion ("smooth" without jank)
- **Lenis** smooth scroll on desktop only (`lerp: 0.1`), off for touch & `prefers-reduced-motion`.
- Reveal-on-scroll: opacity + 16 px translate, 500 ms `cubic-bezier(.2,.7,.2,1)`, via `IntersectionObserver` (no heavy lib). Stagger ≤ 80 ms.
- Animate **only `transform` and `opacity`**. No layout-thrashing animations.
- Page transitions: View Transitions API cross-fade 200 ms.
- Slider transitions: 600 ms ease-out; autoplay pauses off-screen & on hover/focus.
- Skeleton/blur-up placeholders for images (dominant colour or tiny blur).
- Total motion must feel calm and premium, never playful.

## 7. Imagery Direction
Dark, high-contrast car photography; consistent crop (4:3 cards, 16:9 hero, 3:2 gallery). Admin guidance: shoot at golden hour or in a clean showroom, landscape orientation, min 1600 px wide. Hero text sits on gradient overlay so any photo stays legible.

## 8. Voice
Confident, concise, trustworthy. Short sentences. Avoid hype and unverifiable claims ("best in Bangladesh"). Examples:
- "Hand-picked cars. Honest paperwork."
- "Talk to us on WhatsApp — we reply fast."

## 9. Accessibility
WCAG 2.2 AA: focus-visible ring (`2px red-500 + 2px offset`), skip-to-content link, `aria-label`s on sliders (`role="region" aria-roledescription="carousel"`), keyboard-operable galleries, alt text required in admin for hero & car images (auto-fallback "Brand Model Year – photo N").
