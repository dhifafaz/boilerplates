---
name: flutter-using-core-widgets
description: The master inventory and usage guide for pre-built core widgets. You MUST consult this skill before building ANY new UI component to check if a global core widget already exists. It also contains rules for using and expanding input components.
---

# 📦 Core Widgets Inventory & Reusability Protocol

This skill ensures that we never duplicate UI logic. Every global component resides in `lib/core/widgets/` and must be reused across all features.

## 📑 Contents
- [📍 Inventory List](#-inventory-list-located-in-libcorewidgets)
- [🛠️ The "Adapt, Don't Duplicate" Rule](#️-the-adapt-dont-duplicate-rule)
- [✍️ Input Widget Architecture Rules (CRITICAL)](#️-input-widget-architecture-rules-critical)
- [💡 Usage Examples](#-usage-examples)

---

## 📍 Inventory List (Located in `lib/core/widgets/`)

### 1. App Bar & Navigation
- **`CustomAppBarWidget`** (`app-bar/custom_appbar_widget.dart`): Standard AppBar wrapper. Handles themes and back navigation automatically.
- **`CustomAppbarSliverHomeWidget`** (`app-bar/custom_sliver_appbar_widget.dart`): Specialized sliver header for dashboard/home screens. Supports SVG backgrounds and flexible content.
- **`CustomBottomNavbarWidget`** (`bottom-navbar/custom_bottom_navbar_widget.dart`): Main navigation bar with custom shadow and styling.

### 2. Loading & Media
- **`SkeletonLoadingWidget`** (`skeleton-loading/skeleton_loading_widget.dart`): Shimmer-based placeholder. Use this for ALL loading states.
- **`ImageFromNetworkWidget`** (`image-network/image_from_network_widget.dart`): Mandatory for all remote images/SVGs. Includes caching, normalization, and auto-skeleton.

### 3. Input Components
- **Text Input:** `CustomTextInputWidget`, `CustomPasswordInputWidget`.
- **Select Input:** `CustomDropdownInputWidget`, `CustomDropdownInputBottomSheetWidget`.
- **Radio Input:** `CustomRadioInputWidget`.

---

## 🛠️ The "Adapt, Don't Duplicate" Rule
If the design catalog (`atoms.html`) requires a different look for an existing core widget:
- **STRICTLY FORBIDDEN:** Creating a new widget in the feature folder.
- **MANDATORY:** Modify the implementation in `lib/core/widgets/...` using `ColorSchemeExtension` and `TextStyleExtension` to maintain global consistency.

---

## ✍️ Input Widget Architecture Rules (CRITICAL)
When using or creating input widgets, you MUST follow these laws:

1. **The Mandatory FormField Wrapper:** Every custom input widget (except `TextFormField`) MUST be wrapped in a `FormField<T>`. You MUST call `state.didChange(newValue)` during interaction to notify the `FormState`.
2. **The "Class-Only" Architecture (NO Function Widgets):**
   - **PROHIBITED:** Using private builder functions (e.g., `Widget _buildLabel()`).
   - **PROHIBITED:** Using private local classes in the same file.
   - **MANDATORY:** Every UI segment (labels, error markers, items) must be an independent `StatelessWidget` or `HookWidget` class in its own file if it's meant to be shared.

---

## 💡 Usage Examples

### 1. Implementing a Dashboard with Sliver Header
Use `CustomAppbarSliverHomeWidget` for home-style headers.
```dart
import 'package:flutter/material.dart';
import 'package:flutter_hooks/flutter_hooks.dart';
import 'package:[project_name]/core/widgets/app-bar/custom_sliver_appbar_widget.dart';
import 'package:[project_name]/core/themes/extensions/color_scheme_extension.dart';

class HomeView extends HookWidget {
  @override
  Widget build(BuildContext context) {
    final headerSize = useState<Size>(Size.zero);

    return Scaffold(
      body: CustomScrollView(
        slivers: [
          CustomAppbarSliverHomeWidget(
            showAppBarOnScroll: false,
            title: "Halo, Zaka!",
            subtitle: "25 April 2026",
            appIcon: "[https://example.com/avatar.png](https://example.com/avatar.png)",
            backgroundColor: Theme.of(context).colorScheme.primaryBase,
            textColor: Theme.of(context).colorScheme.fontColorOnAnccent,
            backgroundSvg: "<svg>...</svg>",
            onChangeSize: (size) => headerSize.value = size,
            contentBuilder: (ctx) => const Padding(
              padding: EdgeInsets.all(16),
              child: Text("Special Dashboard Content"),
            ),
          ),
          SliverToBoxAdapter(child: const Placeholder()),
        ],
      ),
    );
  }
}
```

### 2. Standard Page Navigation
Always use `CustomAppBarWidget` for internal pages.
```dart
import 'package:flutter/material.dart';
import 'package:[project_name]/core/widgets/app-bar/custom_appbar_widget.dart';

class SettingsView extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: CustomAppBarWidget(
        title: const Text('Pengaturan'),
        // Automatically handles the back button (caretLeft) via context.pop()
      ),
      body: const Center(child: Text('Content')),
    );
  }
}
```

### 3. Loading Images Safely (Class-Only Standard)
NEVER use `Image.network`. Always use `ImageFromNetworkWidget`.
```dart
import 'package:flutter/material.dart';
import 'package:[project_name]/core/widgets/image-network/image_from_network_widget.dart';

class ProductThumbnailWidget extends StatelessWidget {
  final String imageUrl;

  const ProductThumbnailWidget({
    super.key,
    required this.imageUrl,
  });

  @override
  Widget build(BuildContext context) {
    return ImageFromNetworkWidget(
      iconUrl: imageUrl,
      width: 64,
      height: 64,
      radius: 12, // Automatically shows SkeletonLoadingWidget while fetching
      boxFit: BoxFit.cover,
    );
  }
}
```