import 'package:boilerplate_mobile/features/example/routing/todos_routes.dart';
import 'package:boilerplate_mobile/features/example/views/example_todos_view.dart';
import 'package:go_router/go_router.dart';

/// Application router configuration using `go_router`.
///
/// `RouteGenerator.router` provides the main routes that are passed to
/// `MaterialApp.router` in the application.
class RouteGenerator {
  static final router = GoRouter(
    initialLocation: ExampleTodosView.routeName,
    routes: [...TodosRoutes.getRoutes()],
  );
}
