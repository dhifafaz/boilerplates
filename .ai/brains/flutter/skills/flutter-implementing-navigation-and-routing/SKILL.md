---
name: flutter-implementing-navigation-and-routing
description: Mandatory guide for implementing declarative navigation, ShellRoutes, and lazy dependency injection. Use this skill WHENEVER you add a new screen, implement navigation actions, register route-level providers, or configure the central router. You MUST consult this skill to ensure all routes use static centralized identifiers (routeName/routePath) for consistency.
---

# Declarative Navigation & Routing

This skill ensures that navigation in our application is predictable, deep-linkable, and memory-efficient. We prioritize centralized route identifiers to eliminate "stringly-typed" errors and prevent dynamic parameter routing bugs.

## Contents
- [The Core Routing Philosophy](#the-core-routing-philosophy)
- [Centralized Route Identifiers](#centralized-route-identifiers)
- [GoRouter & ShellRoute Standard](#gorouter--shellroute-standard)
- [Route-Level Dependency Injection](#route-level-dependency-injection)
- [Examples](#examples)

## The Core Routing Philosophy
- **Deep Linking by Default:** We strictly use `go_router` for declarative navigation. NEVER use manual `Navigator.push()` for primary screen navigation.
- **Memory Management:** The router is the primary gatekeeper for *Lazy Injection*. ViewModels MUST be injected here so they are automatically disposed of when the user navigates away from the page, preventing memory leaks.
- **Named Navigation:** Always navigate using the route's name (`routeName`), not its path (`routePath`). This ensures that if the URL structure changes, our navigation code remains unbroken.

## Centralized Route Identifiers
Every View class MUST define its own identity statically. **Why?** This prevents magic strings scattered across the app and explicitly separates URL structures from navigation IDs, which is critical when handling dynamic parameters (like IDs).
- **`static const String routeName`**: The unique name of the route (used via `context.pushNamed`).
- **`static const String routePath`**: The URL pattern of the route (used in the `GoRoute` definition).

## GoRouter & ShellRoute Standard
- **GoRoute:** Used for standalone, full-screen pages.
- **ShellRoute:** Used for *Persistent UI* (e.g., BottomNavigationBar or side menus). A `ShellRoute` wraps its child routes so that navigating between them does not destroy and rebuild the main UI component.

## Route-Level Dependency Injection
- IT IS STRICTLY FORBIDDEN to register Feature ViewModels in `main.dart`.
- Dependency injection MUST occur inside the route's `builder` using `ChangeNotifierProvider`.

## Examples

### 1. View Identity Pattern
Every View must declare its identity statically at the top of the class.

```dart
// lib/features/product/views/product_detail_view.dart
import 'package:flutter/material.dart';
import 'package:flutter_hooks/flutter_hooks.dart';

class ProductDetailView extends HookWidget {
  // Centralized Identifiers
  static const String routeName = 'productDetail';
  static const String routePath = '/product-detail/:id';

  const ProductDetailView({super.key});
  
  @override
  Widget build(BuildContext context) {
    return Scaffold(body: Center(child: Text('Product Detail')));
  }
}
```

### 2. GoRouter Definition with Static Identifiers
Use the View's static identifiers when defining the route to avoid typos. Mandatory path parameters must be extracted here and passed to the ViewModel.

```dart
// lib/features/product/routing/product_routes.dart
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

class ProductRoutes {
  static List<GoRoute> getRoutes() {
    return [
      GoRoute(
        path: ProductDetailView.routePath,
        name: ProductDetailView.routeName,
        builder: (context, state) {
          // Parameter extraction
          final productId = int.parse(state.pathParameters['id'] ?? '0');

          // Lazy Injection with parameter passing
          return ChangeNotifierProvider(
            create: (context) => ProductDetailViewModel(
              repository: context.read<ProductRepositories>(),
            )..init(id: productId),
            child: const ProductDetailView(),
          );
        },
      )
    ];
  }
}
```

### 3. Executing Navigation
Navigate using the statically defined `routeName`. Notice how dynamic parameters are passed cleanly without polluting the route name.

```dart
ElevatedButton(
  onPressed: () {
    // CORRECT: Referencing static property and passing parameters cleanly
    context.pushNamed(
      ProductDetailView.routeName,
      pathParameters: {'id': '123'},
    );
  },
  child: const Text('Go to Detail'),
);
```

### 4. ShellRoute with Persistent UI (BottomNav)
Example of using `ShellRoute` for a Bottom Navigation Bar, maintaining static route rules and injecting a provider at the shell level.

```dart
// Inside main_routes.dart or similar
ShellRoute(
  builder: (context, state, child) {
    // Injecting state specifically for the wrapper/bottom nav
    return ChangeNotifierProvider(
      create: (context) => MainWrapperViewModel(),
      child: MainWrapperView(child: child),
    );
  },
  routes: [
    GoRoute(
      path: HomeView.routePath,
      name: HomeView.routeName,
      builder: (context, state) => const HomeView(), 
    ),
  ],
)
```

### 5. The Central Router Aggregator
All feature-specific route lists MUST be aggregated in the central router configuration using the spread operator (`...`).

```dart
// lib/core/routes/routing_generator.dart
import 'package:go_router/go_router.dart';
import 'package:your_app/features/product/routing/product_routes.dart';
import 'package:your_app/features/auth/routing/auth_routes.dart';

class RouteGenerator {
  static final GoRouter router = GoRouter(
    initialLocation: '/home', // Define the startup route
    debugLogDiagnostics: true,
    routes: [
      // Aggregate all feature routes using the spread operator
      ...AuthRoutes.getRoutes(),
      ...ProductRoutes.getRoutes(),
      // Add future feature routes here...
    ],
    errorBuilder: (context, state) => const Scaffold(
      body: Center(child: Text('Page Not Found')),
    ),
  );
}
```