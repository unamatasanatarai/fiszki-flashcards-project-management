# Fiszki (Flashcards Terminal)

![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=flat-square&logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?style=flat-square&logo=css3&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=flat-square&logo=javascript&logoColor=black)
![JSON](https://img.shields.io/badge/JSON-000000?style=flat-square&logo=json&logoColor=white)
![Platform](https://img.shields.io/badge/Browser-Universal-brightgreen?style=flat-square)
![UI Style](https://img.shields.io/badge/UI_Style-Neon_Retro-00FF66?style=flat-square)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)

Fiszki is a client-side, interactive study application designed to help users master specialized technical terms and methodologies. Styled with a retro-futuristic green-screen console theme, the app delivers a responsive active recall workflow tailored for both desktop and touch-enabled mobile screens. 

The application loads study decks asynchronously, shuffles them in memory, tracks self-evaluation inputs, and outputs detailed session analytics.

---

## Features

- **Asynchronous Deck Loading & Validation:** Dynamically retrieves and validates the card collection at runtime, ensuring data compliance with a predefined object schema.
- **3D Interactive Card Stage:** Renders fluid, hardware-accelerated 3D flipping animations via CSS custom properties and perspective transforms.
- **Multi-Channel Control Scheme:** Supports button triggers, global keyboard listeners, and mobile touch swiping.
- **Mobile Touch Physics:** Features active touch-tracking with proportional visual offset scaling, rotational physics, and alpha-level transparency changes matching swipe-state progress.
- **Real-Time Study Analytics:** Dynamically updates correctness metrics, remaining card counts, and linear session progression via a responsive progress indicator.
- **Session Recap Performance Board:** Displays a visual performance dashboard upon deck exhaustion, summarizing total count, final correctness totals, and numeric accuracy percentage.
- **Example data:** Project Management glossary.

---

## Tech Stack

- **Markup:** Semantic HTML5 (`main`, `header`, `section`, `article`, `svg`).
- **Styling:** Custom Vanilla CSS3 (CSS Custom Variables, Flexbox, 3D Perspective Transforms, Custom Scrollbars, CSS Grid, clamp Typography).
- **Behavior Engine:** Native Vanilla JavaScript (ES6 Modules/IIFEs, Fetch API, Touch Event Listeners, Keyboard Listeners).
- **Data Store:** Static local JSON (`cards.json`) holding flashcard entities.

---

## Project Structure

```text
├── index.html   # Primary UI layout structure and interface nodes
├── styles.css   # Neon-retro variables, layouts, and 3D card transition mechanics
├── app.js       # App initialization, swipe gesture physics, keyboard hooks, and state tracking
└── cards.json   # Structural database of technical terms and definition mappings
```

---

## Installation

Because Fiszki is built entirely using standard client-side technologies, it requires no build compilations, node packages, or framework installations.

Clone the repository locally:
```bash
git clone https://github.com/yourusername/fiszki.git
cd fiszki
```

---

## Usage

The application requires a standard local static web server to avoid CORS constraints when loading the JSON dataset via the Fetch API.

### Option A: Using python (Standard)
Run Python's native static server utility:
```bash
# Python 3
python -m http.server 8000

# Python 2
python -m SimpleHTTPServer 8000
```
Open `http://localhost:8000` in your web browser.

### Option B: Using Node.js (npx)
Serve the static directory instantly using `serve`:
```bash
npx serve .
```
Open `http://localhost:3000` in your web browser.

### Interactive Controls

- **Flip Card:** Click/Tap card, press **[SPACE]**, or click the blue center controls button.
- **Mark Correct:** Press **[Y]**, click the green checkmark controls button, or drag the card over 100px to the right.
- **Mark Incorrect:** Press **[N]**, click the red cross controls button, or drag the card over 100px to the left.
- **Reset Deck:** Click the top-bar or completion-card **Restart** button to re-shuffle the cards and clear metric arrays.

---

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
