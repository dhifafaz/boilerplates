---
name: flutter-building-forms
description: Mandatory guide for building validated forms using Hooks and Custom Input Widgets. Covers single-page and multi-step (stepper) form architectures. Use this skill WHENEVER you create data entry screens, login forms, or multi-step wizards.
---

# Building Validated Forms

This skill defines the architecture for high-performance, validated user inputs. We strictly use Flutter Hooks to manage form states and lifecycle, ensuring clean code and robust validation logic across all form types.

## Contents
- [Form Architecture (Hooks Standard)](#form-architecture-hooks-standard)
- [The Custom Widget & FormField Standard](#the-custom-widget--formfield-standard)
- [Handling Multi-Step Forms (Steppers)](#handling-multi-step-forms-steppers)
- [Workflow: Implementing a Hook-Based Form](#workflow-implementing-a-hook-based-form)
- [Examples](#examples)

## Form Architecture (Hooks Standard)
- **HookWidget Only:** Every form MUST be a `HookWidget`. Using `StatefulWidget` is strictly forbidden to prevent boilerplate and manual resource management.
- **Key Persistence:** Use `useMemoized(() => GlobalKey<FormState>())` for the `Form` key. This ensures the key is stable across rebuilds.
- **Controller Management:** Use `useTextEditingController()` for every text input. Hooks handle the automatic disposal of these controllers.

## The Custom Widget & FormField Standard
- **No Raw Fields:** IT IS STRICTLY FORBIDDEN to use raw `TextFormField` or `TextField`. You MUST use `CustomTextInputWidget`, `CustomPasswordInputWidget`, and other core components.
- **Mandatory FormField Wrapper:** Every new custom input (like a custom toggle or specialized picker) MUST be wrapped in a `FormField<T>`. This ensures it can utilize the `validator` property and participate in the `Form` validation cycle.

## Handling Multi-Step Forms (Steppers)
For forms with multiple stages (Wizards/Steppers), you MUST isolate validation logic to prevent "validation leaks" where hidden fields trigger errors.
- **Isolated Keys:** Do NOT use a single `GlobalKey` for the entire stepper. Create a unique `GlobalKey<FormState>` for every individual step.
- **Step Validation:** Before advancing to the next step, you MUST trigger `formKeys[currentStep].currentState!.validate()`. Block any forward progression if this returns false.
- **Data Persistence:** Store the accumulated data in a `ViewModel` (Provider) as the user progresses through steps to ensure data integrity.

## Workflow: Implementing a Hook-Based Form
- [ ] **Step 1:** Initialize the `formKey` using `useMemoized`.
- [ ] **Step 2:** Initialize controllers and focus nodes using hooks (e.g., `useTextEditingController()`).
- [ ] **Step 3:** Wrap the input section in a `Form` widget using the `formKey`.
- [ ] **Step 4:** Implement `validator` callbacks for all `CustomTextInputWidget` instances.
- [ ] **Step 5:** On submit/next, call `formKey.currentState!.validate()` before executing the business logic.

## Examples

### 1. Standard Form with Custom Widgets
```dart
class LoginView extends HookWidget {
  @override
  Widget build(BuildContext context) {
    final formKey = useMemoized(() => GlobalKey<FormState>());
    final emailController = useTextEditingController();

    return Form(
      key: formKey,
      child: Column(
        children: [
          CustomTextInputWidget(
            controller: emailController,
            titleText: 'Email Address',
            isRequired: true,
            validator: (val) => (val?.isEmpty ?? true) ? 'Required' : null,
          ),
          FilledButton(
            onPressed: () {
              if (formKey.currentState!.validate()) {
                // Proceed to ViewModel login logic
              }
            },
            child: const Text('Login'),
          ),
        ],
      ),
    );
  }
}
```

### 2. Multi-Step Validation Logic
```dart
class MultiStepFormView extends HookWidget {
  @override
  Widget build(BuildContext context) {
    final currentStep = useState(0);
    // Keys for Step 1 and Step 2
    final stepKeys = [
      useMemoized(() => GlobalKey<FormState>()),
      useMemoized(() => GlobalKey<FormState>()),
    ];

    void goNext() {
      // Validate ONLY the active step
      if (stepKeys[currentStep.value].currentState!.validate()) {
        currentStep.value++;
      }
    }

    return Column(
      children: [
        if (currentStep.value == 0)
          Form(key: stepKeys[0], child: PersonalInfoStepWidget()),
        if (currentStep.value == 1)
          Form(key: stepKeys[1], child: AddressStepWidget()),
        
        FilledButton(onPressed: goNext, child: const Text('Next')),
      ],
    );
  }
}
```