---
name: orchestra-rules
description: Master index and navigation guide for the core architectural rules (RULE.md). Use this to quickly find the relevant section of the Supreme Law Guide based on the current task.
---

# 🏛️ Orchestra: The Rules Navigator

This document serves as the primary "Address Book" for the **[Supreme Law Guide (rule.md)](rule.md)**. Always consult the relevant section before initiating any coding task to ensure strict compliance with the architecture.

## ⚖️ Rules Map (Navigation by Section)

| Section | Law Name | When to Consult |
| :--- | :--- | :--- |
| **[Section 1](rule.md#1-architectural-integrity-the-core)** | **Architectural Integrity** | Structuring feature folders, creating ViewModels, or defining API interactions (Core Layering). |
| **[Section 2](rule.md#2-strict-ui--widget-standards)** | **Strict UI & Widget Standards** | Building custom widgets, defining layout structures, or implementing icons (UI Consistency). |
| **[Section 3](rule.md#3-data-safety--performance)** | **Data, Safety & Performance** | Parsing JSON data, offloading tasks to Isolates, or requesting OS permissions (Security & Speed). |
| **[Section 4](rule.md#4-internationalization-localization)** | **Internationalization** | Adding new localized strings or configuring language support (Easy Localization). |
| **[Section 5](rule.md#5-naming-conventions-mandatory)** | **Naming Conventions** | Creating new files, directories, or classes to maintain standardization. |
| **[Section 6](rule.md#6-resilience--fallback-protocol-mvp-guarantee)** | **Resilience & Fallback** | Receiving incomplete or unstructured UI references (HTML/JSON) that require architectural adaptation (MVP Strategy). |

## 🚩 The "Do Not Cross" List
- **FORBIDDEN:** Using `StatefulWidget` (Must use Hooks).
- **FORBIDDEN:** Using `_build` functions (Must use extracted Classes).
- **FORBIDDEN:** Using `freezed/json_serializable` (Must use manual `fromJson`).
- **FORBIDDEN:** Hardcoding colors or spacing (Must use Tokens/Theme).

"Architecture is what survives when you stop caring about the code."