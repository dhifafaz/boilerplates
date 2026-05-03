---
name: flutter-fix-layout-issues
description: Mandatory guide for diagnosing and resolving Flutter layout errors (overflows, unbounded constraints). Use this skill WHENEVER you encounter "RenderFlex overflowed", "Vertical viewport was given unbounded height", or similar layout crashes.
---

# Resolving Flutter Layout Errors

This skill provides the standard operating procedure for fixing layout constraint violations. We resolve these issues while strictly maintaining our "Class-Based" architecture and utilizing our custom input/UI widgets.

## Contents
- [Constraint Violation Diagnostics](#constraint-violation-diagnostics)
- [Layout Error Resolution Workflow](#layout-error-resolution-workflow)
- [Examples (Pabrik Standard)](#examples-pabrik-standard)

## Constraint Violation Diagnostics
Flutter layout operates on a strict rule: **Constraints go down. Sizes go up. Parent sets position.** Layout errors occur when this negotiation fails.

Diagnose failures using these signatures:
* **"Vertical viewport was given unbounded height"**: Occurs when a scrollable widget (`ListView`, `GridView`) is inside an unconstrained vertical parent (`Column`). The child attempts to expand infinitely.
* **"An InputDecorator...cannot have an unbounded width"**: Occurs when an input widget (e.g., our `CustomTextInputWidget`) is inside an unconstrained horizontal parent (`Row`).
* **"RenderFlex overflowed"**: A child of a `Row` or `Column` requests a size larger than the parent's constraints (yellow/black stripes).
* **"Incorrect use of ParentData widget"**: E.g., using `Expanded` outside a `Flex` (`Row`/`Column`), or `Positioned` outside a `Stack`.

## Layout Error Resolution Workflow
Copy and use this checklist to resolve violations cleanly:

- [ ] **Step 1: Identify Error.** Find the primary error message in the console (ignore cascading "RenderBox was not laid out" errors).
- [ ] **Step 2: Apply the Fix.**
  - **Unbounded Height (ListView in Column):** Wrap the `ListView` in an `Expanded` widget.
  - **Unbounded Width (Input in Row):** Wrap the `CustomTextInputWidget` in an `Expanded` widget.
  - **RenderFlex Overflow (Text/UI in Row):** Wrap the overflowing child in an `Expanded` or `Flexible` widget.
  - **ParentData Error:** Move `Expanded`/`Flexible` to be a DIRECT child of `Row`/`Column`.
- [ ] **Step 3: Refactor (If Needed).** If fixing the layout makes the file too deeply nested, extract the fixed section into a new `StatelessWidget` class file.

## Examples (Pabrik Standard)

### 1. Fixing Unbounded Height (ListView in Column)
**Error State:** `Column` gives infinite height to `ListView`.
**Resolved State:** Wrap in `Expanded`.

```dart
// lib/features/example/widgets/list_section_widget.dart
class ListSectionWidget extends StatelessWidget {
  const ListSectionWidget({super.key});

  @override
  Widget build(BuildContext context) {
    return Column(
      children: <Widget>[
        const Text('Header'),
        // FIX: Wrapped in Expanded to constrain height
        Expanded(
          child: ListView(
            // Remember: Items should ideally be extracted classes too
            children: const <Widget>[
              CustomListItemWidget(title: 'Item 1'),
              CustomListItemWidget(title: 'Item 2'),
            ],
          ),
        ),
      ],
    );
  }
}
```

### 2. Fixing Unbounded Width (Custom Input in Row)
**Error State:** `Row` gives infinite width to `CustomTextInputWidget`.
**Resolved State:** Wrap the input in `Expanded`.

```dart
// lib/features/example/widgets/search_bar_widget.dart
class SearchBarWidget extends StatelessWidget {
  const SearchBarWidget({super.key});

  @override
  Widget build(BuildContext context) {
    return Row(
      children: [
        Icon(PhosphorIcons.regular.magnifyingGlass),
        const SizedBox(width: 8),
        // FIX: Wrapped in Expanded so the input takes remaining width
        Expanded(
          child: CustomTextInputWidget(
            hintText: 'Search...',
          ),
        ),
      ],
    );
  }
}
```

### 3. Fixing RenderFlex Overflow (Text in Row)
**Error State:** Long text overflows the screen width.
**Resolved State:** Wrap `Text` in `Expanded` to force it to wrap.

```dart
// lib/features/example/widgets/info_row_widget.dart
class InfoRowWidget extends StatelessWidget {
  const InfoRowWidget({super.key});

  @override
  Widget build(BuildContext context) {
    return Row(
      children: [
        Icon(PhosphorIcons.regular.info),
        const SizedBox(width: 8),
        // FIX: Wrapped in Expanded to prevent right-side overflow
        const Expanded(
          child: Text(
            'This is a very long text string that will definitely overflow the available screen width if not constrained properly.',
          ),
        ),
      ],
    );
  }
}
```