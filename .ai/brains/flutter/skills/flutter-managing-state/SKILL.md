---
name: flutter-managing-state
description: Mandatory guide for managing application and ephemeral state. Use this skill WHENEVER you need to handle UI interactivity, fetch data, manage loading/error states, pass data between widgets, or inject state at a sub-local item level. You MUST consult this skill even if the user just asks to "make a button work", "add a counter", or "show a loading spinner".
---

# Managing State in Flutter

This skill ensures state is managed predictably, preventing memory leaks and maintaining a clean separation between UI logic and business logic.

## Contents
- [The Core State Philosophy](#the-core-state-philosophy)
- [Ephemeral State: The Hooks Standard](#ephemeral-state-the-hooks-standard)
- [App State: MVVM & Unidirectional Data Flow](#app-state-mvvm--unidirectional-data-flow)
- [Workflow: Implementing MVVM State](#workflow-implementing-mvvm-state)
- [Examples](#examples)

## The Core State Philosophy
We strictly categorize state into two types and manage them differently. Understanding **why** we do this is critical:
- **Ephemeral State (Local):** State that only affects one widget. **Why Hooks?** We use `flutter_hooks` instead of `StatefulWidget` because hooks eliminate massive boilerplate and keep UI files incredibly lean.
- **App State (Shared):** State shared across the app or between layers. **Why MVVM + Lazy Provider?** We separate this into a `ViewModel` (`ChangeNotifier`) so the UI is strictly reactive. We inject these providers lazily at the router level, OR at the sub-local item level, to ensure they are disposed of automatically, preventing memory bloat.

## Ephemeral State: The Hooks Standard
- **Rule:** NEVER use `StatefulWidget` or `setState()` for local UI state unless dealing with extreme external lifecycles (like Map SDKs).
- **Implementation:** Subclass `HookWidget`. Use `useState<T>()` for mutable values. 

## App State: MVVM & Unidirectional Data Flow
Enforce a strict Unidirectional Data Flow (UDF):
1. **Model (Repository):** The Single Source of Truth (SSOT).
2. **ViewModel (Logic):** Extends `ChangeNotifier`. Calls the Repository, updates its internal state variables, and calls `notifyListeners()`.
3. **View (UI):** Listens to the ViewModel. Events flow *up*, state flows *down*.

## Workflow: Implementing MVVM State
Follow this sequential workflow to implement app-level state management.

- [ ] **Step 1: Build the ViewModel.** Extend `ChangeNotifier`. Define state variables.
- [ ] **Step 2: Inject Dependencies.** Pass the required Repository into the ViewModel using strict named parameters.
- [ ] **Step 3: Handle Actions.** Create methods that mutate state and call `notifyListeners()`.
- [ ] **Step 4: Lazy Injection.** Inject using `ChangeNotifierProvider` in the router for page-level state, or wrap a specific sub-widget for item-level state.
- [ ] **Step 5: Consume.** Use `context.watch<T>()` for UI updates and `context.read<T>()` inside button callbacks.

## Examples

### 1. Ephemeral State Implementation (HookWidget)
Use strictly for local, UI-only state.

```dart
import 'package:flutter/material.dart';
import 'package:flutter_hooks/flutter_hooks.dart';

class EphemeralCounterWidget extends HookWidget {
  const EphemeralCounterWidget({super.key});

  @override
  Widget build(BuildContext context) {
    final counter = useState(0); 
    return ElevatedButton(
      onPressed: () => counter.value++, 
      child: Text('Count: ${counter.value}'),
    );
  }
}
```

### 2. App State Implementation (ViewModel)
Use for complex business logic, loading states, and shared data.

```dart
import 'package:flutter/material.dart';

class CartViewModel extends ChangeNotifier {
  final CartRepository _repository;
  CartViewModel({required CartRepository repository}) : _repository = repository;

  bool isLoading = false;

  Future<void> addItem({required String item}) async {
    isLoading = true;
    notifyListeners();
    try {
      await _repository.saveItemToCart(item: item);
    } finally {
      isLoading = false;
      notifyListeners();
    }
  }
}
```

### 3. Injecting Page-Level State (Router)
```dart
GoRoute(
  path: '/cart',
  builder: (context, state) {
    return ChangeNotifierProvider(
      create: (context) => CartViewModel(
        repository: context.read<CartRepository>(),
      ),
      child: const CartScreen(),
    );
  },
);
```

### 4. Sub-Local Widget Injection (Item-Level State)
Use this when a single item in a list (e.g., a "Like" button on a post) requires its own complex API calls and loading states, without rebuilding the entire list.

```dart
class PostFeedView extends HookWidget {
  final List<PostModel> posts;
  
  const PostFeedView({super.key, required this.posts});

  @override
  Widget build(BuildContext context) {
    return ListView.builder(
      itemCount: posts.length,
      itemBuilder: (context, index) {
        final post = posts[index];
        
        // STRICT INJECTION: Wrap only the specific item with its own ViewModel instance
        return ChangeNotifierProvider(
          create: (context) => PostItemViewModel(
            postId: post.id,
            repository: context.read<PostRepository>(),
          ),
          child: const PostItemCardWidget(),
        );
      },
    );
  }
}

// Inside views/widgets/post_item_card_widget.dart
class PostItemCardWidget extends HookWidget {
  const PostItemCardWidget({super.key});

  @override
  Widget build(BuildContext context) {
    // Only this specific card rebuilds when its ViewModel changes
    final viewModel = context.watch<PostItemViewModel>();

    return ListTile(
      title: Text(viewModel.postTitle),
      trailing: IconButton(
        icon: viewModel.isLoading 
            ? const CircularProgressIndicator()
            : Icon(viewModel.isLiked ? PhosphorIcons.fill.heart : PhosphorIcons.regular.heart),
        onPressed: () => context.read<PostItemViewModel>().toggleLike(),
      ),
    );
  }
}
```