# Project High-Level Design (HLD) - Fiszki (Flashcards Terminal)

## 1. Executive Summary

### 1.1 Purpose of the System
The **Fiszki (Flashcards Terminal)** is an interactive, web-based self-learning application designed to help users master specialized technical terms and methodologies (specifically within Project Management, Procurement, Agile Software Development, and Engineering Roles). By presenting cards with Polish explanations for English industry terminology, the system functions as a highly efficient study tool.

### 1.2 Core Business Objectives
* **Optimized Learning Efficiency:** Deliver an active recall study tool using a shuffled flashcard queue.
* **Frictionless Accessibility:** Ensure zero-barrier access by running fully client-side without registration or login.
* **Immersive User Experience:** Provide a retro-futuristic "terminal-style" theme with fluent, responsive controls optimized for both desktop and mobile.

### 1.3 Intended Users
* **Project Managers, Product Owners, and Agile Practitioners:** Studying Polish equivalents and industry definitions for professional certifications (e.g., PMP, PMI-ACP, PSM).
* **Software Engineers and Technical Stakeholders:** Familiarizing themselves with procurement terminology (e.g., RFI, RFP, SoW) and engagement metrics.

### 1.4 High-Level Architectural Overview
The system follows a lightweight, serverless, client-side **Single Page Application (SPA)** model. The architecture consists of a static frontend containing all UI logic and rendering assets, coupled with a read-only static JSON data asset (`cards.json`) representing the flashcard database. There are no backend database servers or dynamic application APIs, making the system highly robust, cost-effective, and scale-ready out of the box.

```text
+--------------------------------------------------------+
|                      User Browser                      |
|  +--------------------------------------------------+  |
|  |                   HTML5 Canvas                   |  |
|  |  +--------------------------------------------+  |  |
|  |  |            Tailored UI Layer               |  |  |
|  |  +--------------------------------------------+  |  |
|  |  +-------------------+    +-------------------+  |  |
|  |  |  Input Handlers   |    |   State Engine    |  |  |
|  |  |  (Gestures/Keys)  |    |    (In-Memory)    |  |  |
|  |  +-------------------+    +-------------------+  |  |
|  +---------------------------|----------------------+  |
+------------------------------|-------------------------+
                               |
                               | HTTP GET (JSON Fetch)
                               v
                     +-------------------+
                     | Static CDN/Server |
                     |   (cards.json)    |
                     +-------------------+
```

### 1.5 Scope of the Recreation Effort
The recreation effort focuses on migrating this lightweight application into a modern frontend architecture (such as React, Svelte, or Vue) to increase testability, maintainability, and allow future feature expansions (e.g., custom decks, progress persistence, and spacing repetitions).

---

## 2. System Overview

### 2.1 System Description
The Fiszki application is a self-contained web app styled to look like a terminal window. It downloads a deck of cards, shuffles them in memory, and presents them one-by-one to the user. The user can flip the card to see the answer, classify their understanding as "Correct" or "Incorrect," monitor progress through live metrics, and view a comprehensive performance breakdown at the end of the session.

### 2.2 Major Capabilities
* **Dynamic Deck Ingestion:** Asynchronously fetches, parses, and validates the flashcard library at runtime.
* **Interactive 3D Flashcard Stage:** Features fluid card flipping animations utilizing CSS 3D perspective and transforms.
* **Multi-Channel Interaction:** Supports button clicks, physical keyboard hotkeys, and dynamic touch swipe gestures (with visual resistance translation and rotation).
* **Live Session Metrics:** Real-time updating of Correct, Incorrect, Remaining Queue, and Session Progress Bar.
* **Comprehensive Session Report:** Visual summary overlay upon queue exhaustion showing total, correct, incorrect counts, and accuracy percentage.

### 2.3 Key Modules
1. **Data Ingestion and Validator:** Fetches `cards.json` and performs structural integrity checking.
2. **Session State Coordinator:** Manages queue shuffling, array slicing, answer tracking, and metrics calculation.
3. **Card Presentation Engine:** Controls text binding, CSS class toggles, and state transitioning.
4. **Input Handler Subsystem:** Captures and translates clicks, keys, and touch swipe coordinates into unified dispatches.

### 2.4 External Dependencies
The current implementation has **zero external runtime dependencies**. It relies entirely on native browser APIs:
* **DOM API:** Element traversal and manipulation.
* **Fetch API:** Asynchronous network request for JSON data.
* **Touch Events API:** Mobile swipe physics tracking.
* **CSS 3D Transforms & Grid/Flexbox Layouts:** UI animation and structure.

### 2.5 Architectural Style
The current system implements a **Modular Monolithic SPA** style utilizing the Immediately Invoked Function Expression (IIFE) pattern. It keeps all application state, event handlers, and rendering procedures encapsulated in-memory with no global scope pollution.

---

## 3. Functional Requirements

### 3.1 Core Business Functionalities
* **Active Recall Testing:** Display cards with the term on the front and detailed definition on the back.
* **Randomized Session Queue:** Prevent memorization by proximity; the deck must be shuffled on session start.
* **Self-Evaluation Classifiers:** Let users mark answers as "Correct" (green state) or "Incorrect" (red state) to monitor accuracy.

### 3.2 User-Facing Capabilities
* **Responsive Visual Cues:** Provide clear color codings (Cyan for categories/info, Red for errors/incorrects, Green for brand elements/corrects).
* **Dynamic Flipping Mechanism:** Support flipping by clicking the card body, pressing the spacebar, or clicking the dedicated blue flip control button.
* **Dynamic Swipe Physics:** On mobile, dragging the card to the right translates and rotates it to simulate throwing a card into the "correct stack"; dragging left simulates throwing it into the "incorrect stack."
* **Progress Visualization:** Display a percentage-based, neon-gradient progress bar corresponding to the ratio of completed cards to the total deck size.
* **Session Restart:** Enable resetting the session at any point, re-shuffling the full deck and zeroing out statistics.

### 3.3 Administrative Capabilities
* **Offline Card Authoring:** Developers/Admins can add, edit, or remove card records directly in the structural `cards.json` file. (No administration portal exists in the client).

### 3.4 Integration Workflow Summary

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant App as Client (app.js)
    participant CDN as Static Web Server (cards.json)

    User->>App: Load Application in Browser
    activate App
    App->>App: Render Loading Screen State
    App->>CDN: HTTP GET "./cards.json"
    activate CDN
    CDN-->>App: Return JSON Array of cards
    deactivate CDN
    App->>App: Validate Schema (category, word, summary)
    alt Validation Fails / Load Error
        App->>App: Render Error State Screen
    else Validation Success
        App->>App: Clone & Shuffle Deck into `state.queue`
        App->>App: Render First Card (Front Face) & Initialize Progress
    end
    deactivate App
    
    rect rgb(20, 30, 25)
        note right of User: Loop until state.queue is empty
        User->>App: Perform FLIP Action (Click / Space / Flip Button)
        App->>App: Toggle CSS ".flipped" on stage (3D RotateY 180deg)
        User->>App: Perform ANSWER Action (Swipe L/R, Press Y/N, Click Check/Cross)
        App->>App: Animate card swiping off-stage & Increment Stat Counters
        App->>App: Shift top card off `state.queue`, add to `state.completed`
        App->>App: Re-center & reset card position, render next card front
    end

    App->>App: Queue Empty -> Remove card stage
    App->>App: Render Session Complete Overlay (Total, Correct, Incorrect, Accuracy)
    User->>App: Click "Restart Session"
    App->>App: Re-shuffle original list, clear stats, show card stage
```

---

## 4. Non-Functional Requirements

### 4.1 Scalability
* **Static File Scaling:** Because the app is serverless, caching static files (HTML, CSS, JS, JSON) at CDN edges achieves near-infinite horizontal scalability with minimal origin server load.
* **Memory Constraints:** All card entities are kept in browser memory. A dataset of 1,000 cards occupies less than 1MB of memory, posing no scalability issues on modern client devices.

### 4.2 Availability
* **Client Availability:** High availability is guaranteed by leveraging resilient CDN and static cloud hosting providers (e.g., AWS CloudFront, Cloudflare, Netlify). 
* **Offline Functionality:** The system can be easily adapted to a Progressive Web App (PWA) to achieve 100% offline availability via Service Workers caching the 4 static assets.

### 4.3 Performance Expectations
* **Zero Input Lag:** Key bindings, button presses, and touch gesture tracks must render at 60 FPS (using hardware-accelerated CSS transforms).
* **Instant Initial Load:** Total application size is under 120KB (including standard `cards.json`). First Contentful Paint (FCP) must occur in <500ms on a 3G network.
* **Transition Latency:** Swipe out transitions are strictly capped at 250ms for maximum responsiveness.

### 4.4 Security
* **No Server-Side Vectors:** Without database access or write endpoints, SQL Injection, SSRF, and RCE are fundamentally eliminated.
* **Safe Content Injection:** The application uses `.textContent` instead of `.innerHTML` to insert dynamic card fields, completely mitigating Cross-Site Scripting (XSS) risks.

### 4.5 Reliability & Fault Tolerance
* **Robust Input Validation:** Standard schema verification prevents UI crashes from corrupted or missing card definitions.
* **Fallback States:** Explicit screens exist for loading indicators, JSON fetch failures, and empty arrays.

### 4.6 Maintainability & Extensibility
* **Strict Separation of Concerns:** UI presentation is fully governed by `styles.css` custom variables, structural nodes live in `index.html`, and dynamic behavior exists in `app.js`.
* **Data Decoupling:** Modifying cards requires no code changes, only alterations to `cards.json`.

---

## 5. Assumptions and Constraints

| Dimension | Type | Description |
| :--- | :--- | :--- |
| **Technology Stack** | Assumption | The recreated system will run in a modern evergreen browser context supporting ES6+, CSS Variables, and CSS 3D transforms. |
| **Data Persistence** | Constraint | There is no server-side or local storage persistence. Refreshing the browser tab completely resets the active session, progress, and historical stats. |
| **Content Language** | Constraint | Flashcard terms are English; their categories and detailed summaries are in Polish. |
| **Browser Compatibility** | Constraint | The 3D flip card component requires full support for CSS `perspective` and `transform-style: preserve-3d`. Older engines (e.g., IE11) will not render the visual flip. |
| **JSON Size** | Assumption | The dataset will remain under 10,000 flashcards. Exceeding this might degrade initial load time and mobile memory limits. |

---

## 6. Proposed Architecture

### 6.1 Logical Architecture
The application layout utilizes an **event-driven single-state architecture** where the view strictly reflects the current values of the shared `state` model.

```text
       +---------------------------------------------+
       |                  UI VIEW                    |
       |  (DOM Elements & CSS State Classes)         |
       +---------------------------------------------+
              ^                               |
              | updates view                  | user input / events
              |                               v
+-----------------------------+     +-----------------------------+
|        STATE MODEL          |     |      CONTROLLER LAYER       |
|  - cards (original array)   |     |  - bindEvents()             |
|  - queue (shuffled active)  |     |  - setupSwipeGestures()     |
|  - completed (history)      |     |  - loadCards()              |
|  - stats (correct/incorrect)|<----+  - handleAnswer()           |
+-----------------------------+     +-----------------------------+
```

### 6.2 Component Breakdown & Responsibilities
* **Top Bar (`.topbar`):** Renders branding indicators ("FLASHCARDS TERMINAL") and exposes a quick-access hard "Restart" button.
* **Stats Panel (`.stats-panel`):** A strict 3-column CSS Grid displaying real-time session indicators: `Incorrect` (red), `Queue / Total` (cyan), and `Correct` (green).
* **Progress Section (`.progress-section`):** Shows numerical percentage and controls the width transitions of the linear CSS gradient track.
* **Card Stage (`.card-stage`):** The primary view container managing the three global state overrides:
  1. **Loading State:** Centered indicator displayed while JSON fetch is pending.
  2. **Error State:** Warning block styled with `role="alert"` displayed on fetch failure.
  3. **Empty State:** Text notifying the user if the parsed deck has zero records.
  4. **Active Flashcard (`article#flashcard`):** A 3D transformation viewport housing the inner card container.
* **Card Faces (`.card-front` / `.card-back`):**
  * **Front Face:** Displays the core term to learn (`#frontWord`), its category (`#frontCategory`), and keyboard command hints.
  * **Back Face:** Shows the target definition explanation (`#backWord`, `#backCategory`, `#cardSummary`) and standard control hints.
* **Controls Area (`.controls`):** Fixed grid providing primary touch tap-targets for marking card states:
  * **Incorrect Button:** Leftmost red button, triggers card swipe-left.
  * **Flip Button:** Center blue button, triggers rotation.
  * **Correct Button:** Rightmost green button, triggers card swipe-right.
* **End Screen Overlay (`#endScreen`):** A dark background overlay displaying total metrics and accuracy once `state.queue.length === 0`.

### 6.3 Communication Patterns
* **Asset Retrieval:** Unidirectional JSON data loading via asynchronous HTTP GET during initialization.
* **Internal Event Propagation:** Standard DOM bubbles. Clicks on the flashcard stage or control layout dispatch explicit functions (`flipCard`, `swipeLeft`, `swipeRight`). Keyboard event hooks are bound globally to `document` to listen to window-level key dispatches.

---

## 7. Architecture Diagram (Textual Representation)

```text
+-----------------------------------------------------------------------------------+
|                                 CLIENT BROWSER                                    |
|                                                                                   |
|  +---------------------------  USER INTERACTION LAYER  ------------------------+  |
|  |   [Touch Swipes]            [Keyboard Hooks]           [Control Buttons]    |  |
|  +------------------------------------|----------------------------------------+  |
|                                       v (Dispatches events)                       |
|  +-----------------------------  APPLICATION LOGIC  ---------------------------+  |
|  |  +-----------------------------------------------------------------------+  |  |
|  |  |                        State Store (state)                            |  |  |
|  |  |  - cards[] (Original)                - queue[] (Current Shuffled)     |  |  |
|  |  |  - completed[] (Processed)            - currentCard (Reference)        |  |  |
|  |  |  - stats { correct: Int, incorrect: Int }                             |  |  |
|  |  +-----------------------------------------------------------------------+  |  |
|  |                                    |                                        |  |
|  |                                    v (Triggers updates)                     |  |
|  |  +-----------------------------  DOM RENDERER  --------------------------+  |  |
|  |  |  - updateStats()       - renderCard()          - resetCard()          |  |  |
|  |  |  - finishSession()     - elements.flashcard.classList.toggle()        |  |  |
|  |  +-----------------------------------------------------------------------+  |  |
|  +------------------------------------|----------------------------------------+  |
+---------------------------------------|-------------------------------------------+
                                        | Fetch Request
                                        v
+-----------------------------------------------------------------------------------+
|                              STATIC WEBSERVER / CDN                               |
|                                                                                   |
|     +-------------+      +------------+      +-----------+      +------------+    |
|     |  index.html |      | styles.css |      |   app.js  |      | cards.json |    |
|     +-------------+      +------------+      +-----------+      +------------+    |
+-----------------------------------------------------------------------------------+
```

---

## 8. Frontend Architecture

### 8.1 Framework Assumptions
The baseline application utilizes standard Vanilla JavaScript (ES6) with no build tools. 

If recreating with a framework (e.g., React), components should map to:
* `<App />` (Layout and state coordination)
* `<StatsPanel />` (Interactive metrics tracker)
* `<ProgressBar />` (Progress visualization)
* `<Flashcard />` (Card faces, 3D rotations, and gesture triggers)
* `<Controls />` (Bottom buttons triggering state modifiers)
* `<EndScreen />` (Completion overlay)

### 8.2 Routing Structure
The system is a pure Single Page Application (SPA) with **no routes**. The layout transitions sequentially based on state variables:
1. `loadingState = true` (Initial file fetching)
2. `activeSession = true` (Active review looping)
3. `endScreen = true` (Completion screen visible)

### 8.3 State Management
The state operates as a single global Javascript object in-memory:
* `cards`: Store for the raw parsed data.
* `queue`: Array representing remaining cards to review.
* `completed`: Array containing objects of cards reviewed alongside their assessment (`"correct"` or `"incorrect"`).
* `currentCard`: Direct reference to `queue[0]`.
* `stats`: Counter fields tracks accuracy metrics.

### 8.4 UI Component Organization
* Layout styling uses **Vanilla CSS** with a retro green-screen command console terminal design theme.
* Design details:
  * Font face: `"Courier New", monospace` providing terminal look.
  * Theme Colors: Dark background (`#06110f`) with radial gradient glowing center (`#133129`), panels (`#0d1d1a`), glowing border accents (`#1f3a35`), and high contrast cyan (`#27d7ff`), green (`#29ff87`), and neon red (`#ff476f`).
  * Custom scrollbars are declared via `::-webkit-scrollbar` variables to remain visually coherent with the green screen layout.

### 8.5 Keyboard Integration Flow
```text
Pressed Key
    |
    +---> "Spacebar" ---> [flipCard()] ---> Toggles inner card transform: rotateY(180deg)
    |
    +---> "Y" or "y" ---> [swipeRight()] -> Translates +140% X, marks state "correct"
    |
    +---> "N" or "n" ---> [swipeLeft()] --> Translates -140% X, marks state "incorrect"
```

### 8.6 Mobile Swipe Physics
The touch interactions mimic native mobile application overlays:
1. **Touchstart:** Lock cursor position in `startX`, enable dragging boolean.
2. **Touchmove:** Compute delta $X$ from touch start. Dynamically translate the card's $X$ coordinate and rotate it proportional to the shift ($\text{rotation} = \Delta X / 20$). Apply progressive opacity reduction (lower bounded to `0.3`) as the card approaches the exit threshold.
3. **Touchend:** Evaluate final delta $X$. 
   * If $\Delta X > 100\text{px}$, fire `swipeRight()` -> mark correct.
   * If $\Delta X < -100\text{px}$, fire `swipeLeft()` -> mark incorrect.
   * If thresholds are not met, trigger `resetCard()` returning visual styles smoothly to baseline coordinates.

---

## 9. Backend Architecture

### 9.1 API Design Approach
Since the application operates purely client-side, it exposes **no API endpoints**. Asset loading is performed via static file retrieval:
* **Endpoint:** `GET /cards.json`
* **Response Content-Type:** `application/json`

### 9.2 Background Jobs & Workers
None. All state transitions, queue shuffling, and array splicing are performed synchronously on the browser's primary execution thread.

### 9.3 Caching Strategy
* **Asset Caching:** To ensure high performance, standard caching headers should be sent by the host server:
  * `Cache-Control: public, max-age=31536000, immutable` for static assets (`styles.css`, `app.js`).
  * `Cache-Control: public, max-age=3600` for `cards.json` to allow structural card updates to propagate within 1 hour.

---

## 10. Database Design Overview

### 10.1 Database Type
Static JSON document database (`cards.json`) acting as a read-only local store.

### 10.2 Database Schema

#### Card Collection (`cards.json`)

| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `category` | String | Yes | Subject domain of the card (e.g. "Procurement / kontakt z klientem"). |
| `word` | String | Yes | The technical terms or acronyms (e.g. "RFI (Request for Information)"). |
| `summary` | String | Yes | The detailed definition or conceptual explanation in Polish. |

#### Raw JSON Schema Example:
```json
[
  {
    "category": "Procurement / kontakt z klientem",
    "word": "RFI (Request for Information)",
    "summary": "Służy do wstępnego zbierania informacji o rynku i możliwościach dostawców. Pozwala organizacji zorientować się w dostępnych rozwiązaniach bez zobowiązań do zakupu. Jest to fundament do późniejszego zawężenia listy potencjalnych partnerów."
  }
]
```

### 10.3 Migration Strategy
Since the cards live in a simple source-controlled static file:
* **Versioning:** Changes to cards are checked directly into the git repository alongside code modifications.
* **Validation:** Recreating the project should introduce a CI pipeline validation step verifying that `cards.json` adheres to the JSON structural schema before deployment.

---

## 11. Integration Architecture

* **Authentication Providers:** N/A. No user accounts are captured.
* **Payment Gateways:** N/A. The app is fully free.
* **External Webhooks / Messaging:** N/A.
* **Data Synchronization Patterns:** At launch, the entire card deck is fetched from the static JSON file. All progression is held locally in active browser memory and discarded on exit.

---

## 12. Security Architecture

### 12.1 Client Protection
* **Cross-Site Scripting (XSS) Prevention:** Strict usage of `.textContent` instead of `.innerHTML` when inserting data values from the external JSON file. This guarantees that tags or script blocks in the card dataset are treated strictly as text.
* **Content Security Policy (CSP):** Implement strict security headers on the host server:
  ```http
  Content-Security-Policy: default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:;
  ```

### 12.2 Secrets Management
No secrets, API keys, database credentials, or server-side keys are present in the source files.

---

## 13. Infrastructure & Deployment

### 13.1 Hosting & CDN Architecture
The application is host-agnostic and should be deployed to a modern CDN-based hosting provider.

```text
                   +------------------------+
                   |  Global DNS Resolution |
                   +-----------|------------+
                               |
                               v
                     +-------------------+
                     | Cloudflare / CDN  | (Edge-caching static files)
                     +---------|---------+
                               |
                               v
                     +-------------------+
                     | Static Web Server | (Vercel / AWS S3 / Netlify)
                     +-------------------+
```

### 13.2 CI/CD Strategy
A lightweight automation pipeline (e.g., GitHub Actions) should be executed on every main-branch push:
1. **Linting and Validation:** Check JSON syntax validity and verify HTML/CSS compliance.
2. **Build Stage (if using framework):** Compile JSX/Svelte/Vue templates and bundle assets.
3. **Deployment:** Push build outputs to production static hosts.

---

## 14. Scalability & Performance Considerations

### 14.1 Horizontal Scaling
All requests are served by edge CDN cache nodes, resulting in maximum elasticity. The application can handle extreme concurrent traffic spikes (e.g. slashdotting) with zero backend performance decay.

### 14.2 Bottleneck Analysis
* **Network Payload:** The main scaling risk is the growth rate of `cards.json` file size.
  * *Current Size:* ~100KB for ~300 cards.
  * *Performance Impact:* Fast parse times on mobile devices.
  * *Mitigation Plan:* If the card count exceeds 5,000 (~1.5MB), the deck should be split into domain-specific JSON chunks (e.g., `agile.json`, `procurement.json`), and dynamic lazy loading should be implemented based on the category chosen by the user.

---

## 15. Observability & Monitoring

* **Client Logging:** Runtime issues are handled via standard console outputs (`console.error` logs catch failures in fetch cycles).
* **Monitoring & Web Vitals:** Implement lightweight, privacy-focused client telemetry (e.g., Plausible, Vercel Analytics) to track performance metrics:
  * **LCP (Largest Contentful Paint):** Target $< 800\text{ms}$.
  * **INP (Interaction to Next Paint):** Target $< 50\text{ms}$ on card flips/swipes.
* **Health Checks:** Since the server hosts static files, checking availability is reduced to monitoring the CDN edge node uptime.

---

## 16. Risks and Technical Debt

### 16.1 Critical Risks and Mitigations

| Risk | Impact | Likelihood | Mitigation Strategy |
| :--- | :--- | :--- | :--- |
| **JSON Corruption** | High | Low | Implement pre-commit hooks and automated CI validations that run tests ensuring the `cards.json` contains valid arrays matching structural type patterns. |
| **State Reset on Refresh** | Medium | High | Rebuilding the app should introduce local storage persistence, saving the user's active session state so they don't lose progress on accidental tab reloads. |
| **Touch Gesture Collisions** | Medium | Medium | Swipe handling uses `passive: true` listeners. Ensure swipe thresholds are carefully tuned to avoid colliding with native mobile horizontal history gestures. |

---

## 17. Recommendations for Project Recreation

### 17.1 Suggested Modernization Path
For the rebuild, migrating to a modern **component-based framework** is recommended:
* **Primary Recommendation: Svelte or React (Next.js/Vite)**
  * *Rationale:* Svelte excels at compilation-time optimization producing extremely lightweight bundles with zero-overhead state tracking, fitting the minimal vanilla footprint perfectly.
  * *Modern styling approach:* Keep the custom neon terminal styling but refactor standard raw utility CSS rules into modular scoped styles to protect component interfaces.

### 17.2 Phase-Wise Implementation Strategy

#### Phase 1: MVP Re-implementation (Sprint 1)
* Set up build environment (Vite with Svelte/React).
* Port layout markup, neon-gradient variables, and Courier typography.
* Implement file load, JSON integrity parsing, and array shuffling.
* Code core card UI with 3D flip transform.

#### Phase 2: Input & Interaction Polish (Sprint 2)
* Bind keyboard event hooks (`Space`, `Y`, `N`).
* Code mobile touch gesture handlers with visual translation metrics.
* Complete CSS transition matching (250ms ease-out on swipe, 400ms on flip).
* Link interactive bottom control button assets.

#### Phase 3: Analytics & Persistence (Sprint 3)
* Add **Local Storage persistence** to preserve progress.
* Create a home dashboard letting users filter decks by category.
* Implement audio prompts or speech synthesis for term pronunciation.
* Finalize manual and automated responsiveness testing.

---

## 18. Open Questions

1. **Custom Decks Capability:** Should the rebuilt system support user-created decks loaded via local file uploads, or should card assets remain strictly hardcoded/packaged in the source?
2. **Spaced Repetition Integration (SRS):** Do we want to transition from a simple randomized array queue to a structured Spaced Repetition model (e.g. SuperMemo SM-2 algorithm) that schedules card review intervals based on historical response ratings?
3. **Multi-Language Support:** Are there future plans to support translations of summaries and terms in other languages, or will the core app strictly target English-to-Polish translations?
4. **Offline PWA Capability:** Should the build process generate a service worker configuration to enable full offline usage out-of-the-box?
