---
name: flutter-naming-conventions
description: Mandatory guide for file, class, and directory naming. Use this skill WHENEVER you create a new file, folder, or class. You MUST consult this skill to ensure consistency with the existing project structure (kebab-case directories vs snake_case files).
---

# Naming Conventions & Project Structure

This skill ensures that the codebase remains organized and searchable. We follow a specific hybrid naming convention for directories and files to maintain a clear visual hierarchy.

## Contents
- [Directory Naming (Kebab-Case)](#directory-naming-kebab-case)
- [File Naming (Snake_Case)](#file-naming-snake_case)
- [Class Naming & Suffixes](#class-naming--suffixes)
- [Layer-Specific Rules](#layer-specific-rules)

## Directory Naming (Kebab-Case)
Unlike standard Flutter packages, this project uses **kebab-case** for categorical and component-based directories, especially within the `core/` and `widgets/` folders.
- **Rules:** - Use lowercase with hyphens.
  - Examples: `api-client`, `app-bar`, `bottom-navbar`, `image-network`, `text-input`, `select-input`.
- **Why?** This provides a clear visual distinction between a "category/folder" and an actual "executable file".

## File Naming (Snake_Case)
All `.dart` files MUST follow the standard Flutter **snake_case**.
- **Rules:** Lowercase with underscores.
- **Examples:** `api_client.dart`, `custom_text_input_widget.dart`, `product_repositories.dart`.

## Class Naming & Suffixes
All classes MUST use **PascalCase** and include a functional suffix based on their architectural layer.

| Layer | File Suffix | Class Suffix | Example Class |
| :--- | :--- | :--- | :--- |
| **Model** | `_model.dart` | `Model` | `ProductModel` |
| **Enum** | `_enum.dart` | `Enum` | `PaymentStatusEnum` |
| **Service (Abstract)** | `_services.dart` | `Services` | `ProductServices` |
| **Service (Concrete)** | `remote_..._services.dart` | `Remote...Services` | `RemoteProductServices` |
| **Repository** | `_repositories.dart` | `Repositories` | `ProductRepositories` |
| **ViewModel** | `_view_model.dart` | `ViewModel` | `ProductViewModel` |
| **View (Page)** | `_view.dart` | `View` | `ProductDetailView` |
| **Widget (Component)**| `_widget.dart` | `Widget` | `CustomTextInputWidget` |
| **Page (Component)**| `_page.dart` | `Page` | `ProductPage` |

*Note: Services and Repositories use plural suffixes (Services/Repositories) as per project standards.*

## Layer-Specific Rules
- **View Identity:** Every View file MUST contain `static const String routeName` and `static const String routePath`.
- **Core Widgets:** Custom widgets inside `core/widgets/` must follow the pattern `custom_[name]_widget.dart`.
- **Enumerations (Enums):** Enums MUST NEVER be placed inside `views/` or `view-models/` directories. Feature-specific enums MUST go to `lib/features/[name]/models/enums/` and global enums to `lib/core/constants/enums/`. All enums MUST end with the suffix `Enum`.

## Examples

### 1. Correct Component Pathing
When creating a new input widget:
- Folder: `lib/core/widgets/input/date-input/` (kebab-case)
- File: `custom_date_input_widget.dart` (snake_case)
- Class: `CustomDateInputWidget` (PascalCase)

### 2. Correct Feature Pathing
When creating a new feature like "Ordering":
- Path: `lib/features/ordering/repositories/ordering_repositories.dart`
- Class: `OrderingRepositories`