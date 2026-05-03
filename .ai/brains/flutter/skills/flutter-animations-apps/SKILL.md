---
name: flutter-animating-apps
description: Mandatory guide for implementing animations, transitions, and motion using Flutter Hooks. Use this skill WHENEVER you add visual feedback, Hero transitions, or staggered animations. You MUST follow the Hook-based architecture and avoid manual TickerProviderStateMixin.
---

# High-Performance Animations with Hooks

This skill ensures that animations are smooth (60/120fps), memory-safe, and highly modular. We strictly use Flutter Hooks to manage animation lifecycles, eliminating the boilerplate of StateMixins and manual disposal.

## Contents
- [The Hook-Animation Philosophy](#the-hook-animation-philosophy)
- [Animation Strategies](#animation-strategies)
- [Workflow: Implementing Explicit Animations](#workflow-implementing-explicit-animations)
- [The "One Animation, One Class" Rule](#the-one-animation-one-class-rule)
- [Examples](#examples)

## The Hook-Animation Philosophy
- **Automatic Lifecycle Management:** Use `useAnimationController()` to automatically handle the Ticker and disposal.
- **No Mixins:** We do not use `SingleTickerProviderStateMixin`. The hook handles the `vsync` internally.
- **Isolate Logic:** If an animation involves multiple tweens or complex curves, it MUST be extracted into its own Widget class in the `widgets/` directory.

## Animation Strategies
Choose the right tool for the job:
- **Implicit Animations:** Use for simple state-to-state transitions (e.g., `AnimatedContainer`, `AnimatedOpacity`).
- **Explicit Animations:** Use when you need control (play, reverse, loop) via `useAnimationController`.
- **Hero Transitions:** Use for shared elements between routes using the `Hero` widget and a unique `tag`.
- **Staggered Animations:** Use a single controller with multiple `Interval` curves.

## Workflow: Implementing Explicit Animations
- [ ] **Step 1: Define the Controller.** Use `final controller = useAnimationController(duration: ...)`.
- [ ] **Step 2: Create Tweens.** Use `useMemoized` to define `Tween` objects.
- [ ] **Step 3: Build UI.** Use `AnimatedBuilder` or `FadeTransition`/`ScaleTransition` wrappers.
- [ ] **Step 4: Trigger.** Use `useEffect` or button callbacks to call `controller.forward()`.

## The "One Animation, One Class" Rule
To prevent file bloating and performance jank:
- **IT IS STRICTLY FORBIDDEN** to implement complex explicit animations directly inside a `View` file.
- **Mandatory Extraction:** Extract the animating component into a separate `StatelessWidget` or `HookWidget` file within the feature's `widgets/` folder or `core/widgets/` if global.

## Examples

### 1. Staggered Animation using Hooks (Extracted Widget)
Notice the use of `useAnimationController` and the complete absence of manual `dispose()` or `StatefulWidget`.

```dart
// lib/features/home/widgets/staggered_entrance_widget.dart
class StaggeredEntranceWidget extends HookWidget {
  final Widget child;
  const StaggeredEntranceWidget({super.key, required this.child});

  @override
  Widget build(BuildContext context) {
    // 1. Hook manages controller lifecycle
    final controller = useAnimationController(
      duration: const Duration(milliseconds: 800),
    );

    // 2. Define staggered tweens
    final opacity = useMemoized(() => Tween<double>(begin: 0, end: 1).animate(
      CurvedAnimation(parent: controller, curve: const Interval(0.0, 0.5, curve: Curves.easeIn)),
    ));

    final offset = useMemoized(() => Tween<Offset>(begin: const Offset(0, 0.2), end: Offset.zero).animate(
      CurvedAnimation(parent: controller, curve: const Interval(0.4, 1.0, curve: Curves.easeOutCubic)),
    ));

    // 3. Trigger on mount
    useEffect(() {
      controller.forward();
      return null;
    }, []);

    return AnimatedBuilder(
      animation: controller,
      builder: (context, _) {
        return Opacity(
          opacity: opacity.value,
          child: FractionalTranslation(
            translation: offset.value,
            child: child,
          ),
        );
      },
    );
  }
}
```

### 2. Hero Transition within GoRouter
When using `Hero`, ensure the tags are unique and data-driven to avoid collisions.

```dart
// Source View
Hero(
  tag: 'product_${product.id}',
  child: Image.network(product.imageUrl),
)

// Destination View
Hero(
  tag: 'product_${product.id}',
  child: Material(
    child: Image.network(product.imageUrl),
  ),
)
```