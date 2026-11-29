# Sikshya Global AI — 7G Creator Studio

> **Free universal education AI & creator studio by Niraj Mallik (Mallik Group).**

A single-file, zero-build Progressive Web App that turns any browser into an AI tutor, a peer study group, a quiz arena, and a content-creation studio. No backend. No tracking. No build step.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Build: none](https://img.shields.io/badge/build-none-brightgreen.svg)](#)
[![File: single](https://img.shields.io/badge/file-single-blue.svg)](#)
[![Author](https://img.shields.io/badge/author-Niraj%20Mallik-ffd700.svg)](#)

---

## ✨ Features

| Tab | What it does |
|-----|--------------|
| **AI Coaching** | Chat tutor with offline knowledge base, instant arithmetic solver, file/image upload, voice output. Optional live Gemini responses. |
| **Humanity Videos** | Curated masterclass hub + your own published creations. |
| **Peer Solving** | Simulated global study group — post questions, get peer replies. |
| **EMAX Arena** | Leveled quantum-physics & math quiz. Points, streaks, ranks. |
| **Creator Studio** | 5-step pipeline: script → voice → artwork → cinematic render → publish. |

Additional:

- 🌍 **5 languages** — English, नेपाली, हिन्दी, বাংলা, العربية (with RTL)
- 📱 **PWA install** — one-tap "Add to Home Screen"
- 🔐 **Quantum gate** — biometric-style access screen
- ⚡ **Fully offline** after first load (except optional AI/GitHub calls)
- 🎨 **Procedural artwork** — deterministic SVG, no external image API
- ☁️ **GitHub publishing** — push artwork & app HTML straight to a repo

---

## 🚀 Quick start

### Run locally

```bash
git clone https://github.com/<username>/sikshya-global-ai.git
cd sikshya-global-ai
# any static server works — pick one:
python3 -m http.server 8000
# or: npx serve
```

Open <http://localhost:8000>.

> Opening `index.html` directly via `file://` mostly works, but **PWA install**, **voice synthesis**, and **GitHub push** require `http://` or `https://`.

### Deploy to GitHub Pages

1. Push the repo to GitHub (public).
2. **Settings → Pages → Source: Deploy from a branch → `main` / `/ (root)` → Save.**
3. Wait ~60 s → `https://<username>.github.io/sikshya-global-ai/`

### Install as an app

Open the Pages URL → tap **ONE-TAP INSTALL** in the header (or use your browser's "Add to Home Screen").

---

## ⚙️ Configuration

Everything is optional — the app is fully functional out of the box.

### Gemini API key *(enables live AI responses)*

1. Get a key: <https://aistudio.google.com/app/apikey>
2. Open the app → ⚙ **Settings** → paste → **SAVE**.

Without a key, the built-in offline tutor handles every question (math, physics, biology, study strategy, and more).

### GitHub publishing *(pushes artwork & app HTML to your repo)*

1. Create a **fine-grained** token: <https://github.com/settings/tokens?type=beta>
   - **Repository access:** Only select repositories → your repo
   - **Permissions → Repository permissions → Contents: Read and write**
2. Open **Settings** → fill **GitHub Publishing** → **SAVE** → **Test**.

Then in **Creator Studio**:

- **PUSH TO GITHUB** uploads the current AI artwork to `studio/images/` and appends `studio/published.json`.
- **Publish Artwork** (in Settings) does the same without leaving the modal.
- **Push App HTML → index.html** commits the live `index.html` — useful for one-click deploys from a running instance.

**Security notes**

- The token is stored in `localStorage` — **never** commit it, and revoke it if the device is shared.
- Fine-grained, single-repo, Contents-only. Never use a classic `repo`-scope token.
- No server sees your token; the browser calls GitHub directly.

---

## 🧩 Project structure

```
.
├── index.html          # the entire application
├── README.md           # this file
├── LICENSE             # MIT text
├── .nojekyll           # tells GitHub Pages to skip Jekyll
└── studio/             # created automatically on first publish
    ├── images/         # uploaded AI artwork
    └── published.json  # gallery manifest
```

---

## 🛠️ Built with

- **Vanilla JavaScript** — no framework, no bundler
- **Tailwind CSS** (CDN) + custom CSS variables
- **Font Awesome 6** (CDN)
- **Plus Jakarta Sans** (Google Fonts)
- **Web Speech API** — voice synthesis
- **Canvas 2D** — cinematic render
- **PWA manifest** — installability
- **GitHub Contents API** — optional publishing
- **Google Gemini API** — optional live AI

---

## 🌍 Languages

| Code | Language | Direction |
|------|----------|-----------|
| `en` | English  | LTR |
| `ne` | नेपाली    | LTR |
| `hi` | हिन्दी    | LTR |
| `bn` | বাংলা     | LTR |
| `ar` | العربية  | **RTL** |

Switch language from the header. Arabic automatically flips the layout via `dir="rtl"`.

---

## ♿ Accessibility

- Skip link to main content
- `:focus-visible` outlines on all controls
- `aria-live` regions for chat, quiz, toast
- `aria-selected` on tabs
- `prefers-reduced-motion` respected
- Semantic headings, labels on every input
- Tap targets ≥ 40 px

---

## 🔐 Privacy

- **No analytics. No cookies. No third-party trackers.**
- API keys live only in your browser's `localStorage`.
- Artwork is generated locally (SVG); nothing is uploaded unless you explicitly publish.
- Optional calls go only to `generativelanguage.googleapis.com` and `api.github.com`.

---

## 📜 License

**MIT** © 2026 Niraj Mallik

See [LICENSE](LICENSE) for the full text. You are free to use, modify, and redistribute — commercially or not — as long as the copyright notice is preserved.

---

## 👤 Author

**Niraj Mallik** — Mallik Group
📧 nirajmallik143@gmail.com
📱 [+971502297451](https://wa.me/971502297451)

---

## 🤝 Contributing

Pull requests welcome. Please keep the project **single-file** — no build step, no `node_modules`. Any change must run by opening `index.html`.

## ⭐ Show your support

If this helped you learn or create, star the repo — it's the only metric that matters here.
