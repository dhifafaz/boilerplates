---
name: flutter-architecturing-apps
description: Mandatory architectural framework for building scalable Antigravity apps. Use this skill whenever you are creating new features, modifying ViewModels, defining data contracts, or organizing file structures. You MUST consult this skill even if the user doesn't explicitly mention 'architecture' but asks for any structural code changes.
---

# Core Architecting Apps

This skill ensures that every Antigravity application remains maintainable, testable, and memory-efficient by strictly separating concerns through a refined MVVM + Repository pattern.

## Contents
- [Core Philosophy](#core-philosophy)
- [SOLID Principles in Action](#solid-principles-in-action)
- [Layered Structure Strategy](#layered-structure-strategy)
- [Implementation Workflows](#implementation-workflows)
- [Code Examples](#examples)

## Core Philosophy
We don't just write code; we build sustainable software. Understanding **why** we follow these rules is key to your success:
- **Separation of Concerns:** By isolating UI from logic, we ensure that changing a design doesn't break a business rule.
- **Lazy Dependency Injection:** We only load what we need, when we need it. This keeps the app's memory footprint small and prevents "bloat" in `main.dart`.
- **Named Parameters Overload:** We use `{}` for all functions and constructors to make the code self-documenting. It's immediately clear what data is being passed without checking the definition.

## SOLID Principles in Action
Every line of code you write should respect these pillars:
- **[S]ingle Responsibility:** Each class does one thing. If a ViewModel is handling pagination, error logging, and data fetching, it's too big—split it.
- **[O]pen/Closed:** Use `mixins` to add functionality to ViewModels without modifying the core class.
- **[L]iskov Substitution:** Use Abstract Services so you can swap a Remote API with a Local Database without the Repository ever knowing.
- **[I]nterface Segregation:** Keep your Service contracts lean. Don't force a Repository to implement methods it doesn't need.
- **[D]ependency Inversion:** Always depend on abstractions (Abstract Classes), never on concrete implementations.

## Layered Structure Strategy
Organize every feature into these strict directories:
- `models/`: Immutable data blueprints.
- `services/`: The "Contract" (Abstract Class) and its specific implementations.
- `repositories/`: The "Warehouse" that aggregates data from services.
- `view-models/`: The "Brain" that manages UI state.
  - `mixins/`: **MANDATORY** sub-folder for any logic extractions (e.g., pagination).
- `views/`: The "Face" of the feature.
  - `pages/`: Sub-content for TabBars, Drawers, or BottomNavBars.
  - `widgets/`: Local components specific only to this feature.

## Implementation Workflows

### Feature Setup Checklist
Use this to ensure you haven't missed any architectural steps:
- [ ] **Step 1: Define the Contract.** Create an `abstract class` for the service.
- [ ] **Step 2: Build the Repository.** Ensure it accepts the `abstract class` in its constructor using named parameters.
- [ ] **Step 3: Create the ViewModel.** If the logic exceeds 100 lines, extract helper logic into `view-models/mixins/`.
- [ ] **Step 4: Register Lazily.** Only inject the ViewModel inside the `routing/` layer or the specific UI context.

## Examples

### 1. Abstract Service & Named Parameters (SOLID: DIP)
Always define the "How" through a contract first.

```dart
// The Contract (Service)
abstract class ExampleTodosServices {
  Future<List<ExampleTodoModel>> fetch({required Map<String, dynamic> params});
}

// The Implementation
class ExampleRemoteTodosService extends ExampleTodosServices {
  final ApiClient _apiClient;
  ExampleRemoteTodosService({required ApiClient apiClient}) : _apiClient = apiClient;

  @override
  Future<List<ExampleTodoModel>> fetch({required Map<String, dynamic> params}) async {
    // ... API logic ...
  }
}

// The Repository using Named Parameters
class ExampleTodosRepositories {
  final ExampleTodosServices _remote;

  ExampleTodosRepositories({required ExampleTodosServices remoteService})
    : _remote = remoteService;
}
```

### 2. ViewModel Mixin Extraction (SOLID: OCP)
Keep your ViewModels clean by delegating repetitive tasks to mixins in their own files.

```dart
// lib/features/todo/view-models/mixins/mixin_todo_pagination_view_model.dart
mixin MixinTodoPaginationViewModel on ChangeNotifier {
  int limit = 30;
  int skip = 0;
  
  void resetPagination() {
    skip = 0;
    notifyListeners();
  }
}

// lib/features/todo/view-models/todo_view_model.dart
class TodoViewModel extends ChangeNotifier with MixinTodoPaginationViewModel {
  final TodoRepositories _repo;
  TodoViewModel({required TodoRepositories repo}) : _repo = repo;
}
```

### 3. Folder Hierarchy Reference
```text
lib/features/profile/
├── models/
├── services/
│   ├── profile_services.dart (Abstract)
│   └── remote_profile_services.dart (Concrete)
├── repositories/
├── view-models/
│   ├── profile_view_model.dart
│   └── mixins/
│       └── mixin_profile_validation_view_model.dart
├── views/
│   ├── profile_view.dart (Main Router Target)
│   ├── pages/
│   │   └── profile_settings_page.dart (Sub-View)
│   └── widgets/
│       └── avatar_selector_widget.dart
└── routing/
```