---
name: flutter-setup-localization
description: Mandatory guide for implementing internationalization (i18n) using the easy_localization package. Use this skill WHENEVER setting up multi-language support, defining translation keys, or implementing advanced formatting like plurals and arguments.
---

# Internationalization with easy_localization

This skill standardizes our approach to multi-language support. We bypass Flutter's default ARB generation in favor of the `easy_localization` package, utilizing JSON files and centralized dictionary classes for a more agile and maintainable translation workflow.

## Contents
- [Core Architecture](#core-architecture)
- [Setup Workflow](#setup-workflow)
- [Implementation Workflow](#implementation-workflow)
- [Advanced Formatting (Arguments, Plurals, Genders)](#advanced-formatting-arguments-plurals-genders)
- [Examples](#examples)

## Core Architecture
- **JSON Based:** All translations are stored in `assets/localization/{language_code}.json`.
- **Wrapper Pattern:** Initialization happens within a dedicated `LocalizationWrapperWidget` to keep `main.dart` clean.
- **State Management:** Locale switching and persistence (via SharedPreferences) are managed by `LocalizationViewModel`.
- **Centralized Dictionary:** Raw string keys (e.g., `'appbar_title'.tr()`) should be centralized in `ConstantDictionary` to avoid typo errors scattered across the UI.

## Setup Workflow

Follow this checklist to initialize localization:

- [ ] **1. Add Dependencies:** `flutter pub add easy_localization shared_preferences`
- [ ] **2. Asset Configuration:** Declare the localization path in `pubspec.yaml`:
  ```yaml
  flutter:
    assets:
      - assets/localization/
  ```
- [ ] **3. Create JSON Files:** Create `en.json` and `id.json` inside `assets/localization/`.
- [ ] **4. Initialize at Root:** Await `EasyLocalization.ensureInitialized()` in `main()` before `runApp`.
- [ ] **5. Wrap Application:** Wrap the root app with `LocalizationWrapperWidget` and provide the `LocalizationViewModel`.
- [ ] **6. MaterialApp Config:** Pass `context.localizationDelegates`, `context.supportedLocales`, and `context.locale` to `MaterialApp`.

## Implementation Workflow

When adding new translations:
1. **Update JSON:** Add the new key-value pair to both `en.json` and `id.json`.
   ```json
   {
       "form_todos": {
           "title": "Add Todos"
       }
   }
   ```
2. **Update Dictionary:** Map the key in `ConstantDictionary`.
   ```dart
   // lib/core/localization/utils/constant_dictionary.dart
   var formTitleAddTodos = 'form_todos.title'.tr();
   ```
3. **Consume in UI:** Use the dictionary instance inside the widget's `build` method to ensure it re-translates upon locale change.
   ```dart
   Text(ConstantDictionary().formTitleAddTodos)
   ```

## Advanced Formatting (Arguments, Plurals, Genders)

`easy_localization` supports advanced text formatting directly in the JSON files.

### 1. Named Arguments (Placeholders)
Pass dynamic data into your translations.
**JSON (`en.json`):**
```json
"greeting": "Hello {name}, welcome to {app_name}!"
```
**Dart Usage:**
```dart
Text('greeting'.tr(namedArgs: {'name': 'Zaka', 'app_name': 'SIPENA'}))
```

### 2. Plurals (Quantity-based)
Handle singular/plural logic automatically. The JSON must define nested keys like `zero`, `one`, and `other`.
**JSON (`en.json`):**
```json
"task_count": {
  "zero": "You have no unfinished tasks.",
  "one": "You have 1 unfinished task.",
  "other": "You have {} unfinished tasks."
}
```
**Dart Usage:**
Use `.plural()` instead of `.tr()`.
```dart
Text('task_count'.plural(5)) // Outputs: You have 5 unfinished tasks.
```

### 3. Genders / Conditional Context
Display different text based on a context variable.
**JSON (`en.json`):**
```json
"user_role": {
  "admin": "You have full access.",
  "guest": "Read-only access.",
  "other": "Unknown role."
}
```
**Dart Usage:**
```dart
Text('user_role'.tr(gender: 'admin'))
```

## Examples

### 1. The Localization Wrapper
```dart
// lib/core/localization/widgets/localization_wrapper_widget.dart
import 'package:flutter/material.dart';
import 'package:easy_localization/easy_localization.dart';

class LocalizationWrapperWidget extends StatelessWidget {
  final Widget child;
  const LocalizationWrapperWidget({super.key, required this.child});

  @override
  Widget build(BuildContext context) {
    return EasyLocalization(
      supportedLocales: const [Locale('id'), Locale('en')],
      path: 'assets/localization',
      startLocale: const Locale('id'),
      saveLocale: true,
      fallbackLocale: const Locale('id'),
      useOnlyLangCode: true,
      child: child,
    );
  }
}
```

### 2. Consuming Localization in a HookWidget
Notice how `ConstantDictionary()` is instantiated inside the `build` method. This guarantees the strings are re-evaluated when the locale changes.

```dart
// lib/features/example/views/example_todos_view.dart
import 'package:flutter/material.dart';
import 'package:flutter_hooks/flutter_hooks.dart';
import 'package:easy_localization/easy_localization.dart';

class ExampleTodosView extends HookWidget {
  const ExampleTodosView({super.key});

  @override
  Widget build(BuildContext context) {
    // Dictionary instantiated here to react to locale changes
    final dictionary = ConstantDictionary(); 

    return Scaffold(
      appBar: AppBar(
        title: Text(dictionary.appbarTitle),
        actions: [
          IconButton(
            onPressed: () {
              // Example: Toggle Language
              context.setLocale(
                context.locale == const Locale('id') 
                    ? const Locale('en') 
                    : const Locale('id')
              );
            },
            icon: const Icon(PhosphorIconsRegular.globe),
          )
        ],
      ),
      body: Center(child: Text(dictionary.noData)),
    );
  }
}
```