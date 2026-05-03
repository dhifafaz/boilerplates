---
name: readme-factory-blueprint
description: The master README file for the Flutter project, detailing the architecture, tech stack, and the AI-driven .agent_brains system.
---

# 🚀 The Factory Blueprint: Flutter Masterpiece

Welcome to the **Factory**. This project is built using a highly modular, lightweight, and scalable architecture, strictly following **Clean Architecture** principles and the **MVVM (Model-View-ViewModel)** pattern.

## 📂 Project Architecture (`lib/` Structure)

The project is divided into two main pillars: **Core** (Global Infrastructure) and **Features** (Modular Business Logic).

```text
lib/
├── main.dart                    # Entry point & Global Infrastructure Providers
├── core/                        # Global components (Cross-feature)
│   ├── api-client/              # HTTP client, services utils, and session management
│   ├── constants/               # Global constants (endpoints, keys, dictionary)
│   ├── localization/            # i18n setup (easy_localization)
│   ├── routes/                  # Global application routing configuration
│   ├── themes/                  # Design System (Material 3, Tokens, Extensions)
│   ├── utils/                   # Pure utilities & mandatory extension methods
│   └── widgets/                 # Reusable Atomic Widgets (UI Library)
└── features/                    # Modular feature-based logic
    └── [feature_name]/          
        ├── models/              # Pure data structures & manual JSON factories
        ├── repositories/        # Business logic orchestration & data mapping
        ├── routing/             # Feature-specific route paths and names
        ├── services/            # Raw API interactions or Local I/O
        ├── view-models/         # UI State management (ChangeNotifier/Provider)
        └── views/               # UI Layers & feature-specific widgets (HookWidgets)
```

## 🛠️ Main Tech Stack

- **State Management:** `provider` (Global/Lazy) & `flutter_hooks` (Local UI State).
- **Navigation:** `go_router` (Standard routing & deep linking).
- **Networking:** Custom `http` wrapper with `api-client` architecture.
- **Localization:** `easy_localization` (JSON-based bundles).
- **Storage:** `shared_preferences` for lightweight local persistence.
- **Design:** Material 3 with centralized **Design Tokens**.

## ⚖️ Strict Coding Standards

1.  **Logic-Free Views:** No manual string manipulation, currency formatting, or date conversions in View files. Use **Extensions** from `core/utils/extensions/`.
2.  **Atomic Extraction:** Single UI files must not exceed **~150 lines**. Extract complex trees into sub-widgets.
3.  **No Hardcoded Values:** Colors and spacing must use `Theme.of(context)` or centralized tokens.
4.  **Hook-Based Lifecycle:** Use `flutter_hooks` for all controller management and UI lifecycles—Strictly NO `StatefulWidget`.

---

## 🧠 The AI Engine: `.agent_brains`

This project is powered by an **AI-Assisted Development System** located in the `.agent_brains/` directory. This ensures that every developer (human or AI) adheres to the same quality standards.

### 🏛️ The Three-Layer Brain System:

1.  **[RULE.md](.agent_brains/rules/rule.md) (The Supreme Law):**
    Contains the absolute architectural and coding rules. No code is merged unless it satisfies these laws.
2.  **[SKILLS/](.agent_brains/skills/) (The Specialist Library):**
    A library of 17+ Standard Operating Procedures (SOPs) for specific tasks like building forms, handling HTTP, and managing state.
3.  **ORCHESTRA (The Navigator):**
    - **[orchestra-rules.md](.agent_brains/rules/orchestra.md):** Index for the Supreme Laws with direct links.
    - **[orchestra-skills.md](.agent_brains/skills/orchestra.md):** Index for the Technical SOPs with direct links.

"Adapt to the input, but never compromise the architecture."