---
name: flutter-adding-input-widget
description: Mandatory guide for utilizing existing core input widgets and implementing new custom input components. Use this skill WHENEVER you need to add text fields, dropdowns, radio buttons, or any user-entry widget. You MUST follow the kebab-case directory, snake_case file naming convention, use FormField wrappers for validation, and strictly avoid function-based widgets.
---

# Adding & Utilizing Input Widgets

This skill defines the architecture for core input components within the `lib/core/widgets/input/` directory. All input widgets must prioritize consistency, high performance, and full integration with the application's validation system.

## Contents
- [Current Core Input Inventory](#current-core-input-inventory)
- [The Mandatory FormField Wrapper](#the-mandatory-formfield-wrapper)
- [The "Class-Only" Architecture](#the-class-only-architecture)
- [Directory & File Standards](#directory--file-standards)
- [Workflow: Adding a New Input Widget](#workflow-adding-a-new-input-widget)

## Current Core Input Inventory
- **Text Input (`text-input/`):**
    * `CustomTextInputWidget`: Base text field supporting labels and validation.
    * `CustomPasswordInputWidget`: Specialized HookWidget for secure entries with visibility toggling.
- **Select Input (`select-input/`):**
    * `CustomDropdownInputWidget`: Standard search-enabled dropdown.
    * `CustomDropdownInputBottomSheetWidget`: Modal-based selection.
    * `CustomDropdownMultipleInputWidget`: Menu-based multi-selection.
    * `CustomDropdownMultipleInputBottomSheetWidget`: Modal-based multi-selection with search.
- **Radio Input (`radio-input/`):**
    * `CustomRadioInputWidget`: Tag-styled radio button group with horizontal/vertical support.

## The Mandatory FormField Wrapper
Every custom input widget that is NOT a `TextFormField` MUST be wrapped in a `FormField<T>`.
- **Validation Integration**: Wrapping ensures the widget supports the `validator` callback and integrates with `FormState.validate()`.
- **State Management**: Use the `FormFieldState` object within the builder to handle `errorText` and trigger `didChange(newValue)` to notify the form of updates.

## The "Class-Only" Architecture
- **No Function Widgets**: IT IS STRICTLY FORBIDDEN to use private helper functions to return UI (e.g., `Widget _buildLabel()`).
- **Class Requirement**: Every repeatable UI segment must be an independent `StatelessWidget` or `HookWidget` class to ensure performance optimization and clear widget tree debugging.

## Directory & File Standards
Follow the existing visual hierarchy:
- **Category Folder**: Kebab-case (e.g., `radio-input`, `select-input`, `text-input`).
- **File Name**: Snake_case, prefixed with `custom_` (e.g., `custom_text_input_widget.dart`).
- **Location**: All core inputs reside in `lib/core/widgets/input/[category-folder]/`.

## Workflow: Adding a New Input Widget
- [ ] **Step 1: Create a Class.** Define a `StatelessWidget` or `HookWidget`.
- [ ] **Step 2: Implement Label.** Use a dedicated sub-widget class to display the `titleText` and a red required asterisk (`*`) if `isRequired` is true.
- [ ] **Step 3: FormField Wrapper.** Wrap the input logic in a `FormField<T>`.
- [ ] **Step 4: Connect Logic.** Ensure `state.didChange()` is called during user interaction.
- [ ] **Step 5: Error Display.** Render `state.errorText` below the input component if validation fails.
- [ ] **Step 6: Use Phosphor Icons.** Exclusively use `PhosphorIcons` for any prefix or suffix icons.

## Examples

### Correct Implementation with FormField and Sub-Widget Classes
```dart
// 1. Separate Class for Label (Replacing a private function)
class InputLabelWidget extends StatelessWidget {
  final String title;
  final bool isRequired;
  const InputLabelWidget({super.key, required this.title, this.isRequired = false});

  @override
  Widget build(BuildContext context) {
    return Row(
      children: [
        Text(title, style: Theme.of(context).textTheme.labelLarge),
        if (isRequired) Text('*', style: TextStyle(color: Colors.red)),
      ],
    );
  }
}

// 2. Main Input Widget wrapped in FormField
class CustomToggleInputWidget extends StatelessWidget {
  final String title;
  final bool isRequired;
  final bool value;
  final Function(bool)? onChanged;
  final String? Function(bool?)? validator;

  const CustomToggleInputWidget({
    super.key, 
    required this.title, 
    this.value = false,
    this.onChanged,
    this.validator,
    this.isRequired = false,
  });

  @override
  Widget build(BuildContext context) {
    return FormField<bool>(
      initialValue: value,
      validator: validator,
      builder: (state) {
        return Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            InputLabelWidget(title: title, isRequired: isRequired),
            Switch(
              value: state.value ?? false,
              onChanged: (newValue) {
                state.didChange(newValue); // Notify Form
                onChanged?.call(newValue);
              },
            ),
            if (state.hasError)
              Text(state.errorText!, style: TextStyle(color: Colors.red, fontSize: 12)),
          ],
        );
      },
    );
  }
}
```