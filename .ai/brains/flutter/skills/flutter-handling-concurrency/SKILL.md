---
name: flutter-handling-concurrency
description: Mandatory guide for executing long-running tasks, managing isolates, and async operations. Use this skill WHENEVER you perform heavy computations, parse massive JSONs, or deal with background threads. You MUST consult this skill to prevent Main Isolate blockage and UI jank, ensuring smooth 60fps/120fps performance.
---

# Managing Concurrency and Isolates

This skill ensures that heavy computations do not block the Main Isolate (UI Thread). We strictly manage background operations to prevent UI freezing, jank, and frame drops.

## Contents
- [The Core Concurrency Philosophy](#the-core-concurrency-philosophy)
- [Decision Matrix: Async vs. Isolates](#decision-matrix-async-vs-isolates)
- [Workflow: UI Asynchronous Hooks](#workflow-ui-asynchronous-hooks)
- [Examples](#examples)

## The Core Concurrency Philosophy
Understanding **why** we separate tasks is critical for a high-performance app:
- **The Event Loop Limit:** Dart is single-threaded. Everything runs on the Main Isolate by default. If a function takes longer than 16ms, the UI will freeze.
- **Async != Background Thread:** `async`/`await` only yields the Event Loop for I/O tasks. CPU-bound math or heavy JSON parsing with `async` WILL still freeze the UI.
- **Isolates are the Answer:** To move CPU-bound work off the main thread, we use Isolates. They possess their own memory and communicate via message passing.

## Decision Matrix: Async vs. Isolates
Apply this strict logic:
- **Rule 1:** I/O tasks (Network/Database) -> Use `async`/`await` on the Main Isolate.
- **Rule 2:** CPU-bound but extremely fast (< 16ms) -> Use `async`/`await`.
- **Rule 3:** Heavy, one-off CPU task (e.g., parsing >1000 items) -> Use `Isolate.run()`.
- **Rule 4:** Continuous background process -> Use `Isolate.spawn()` with `ReceivePort`.

## Workflow: UI Asynchronous Hooks
We strictly use `HookWidget`. DO NOT use standard `FutureBuilder` or `StreamBuilder` widgets.
- [ ] Create a `HookWidget`.
- [ ] Cache the asynchronous function using `useMemoized()`.
- [ ] Listen to the state using `useFuture()` or `useStream()`.

## Examples

### 1. Asynchronous UI with Hooks
Strictly use `flutter_hooks` to handle async UI states without nested builders.

```dart
import 'package:flutter/material.dart';
import 'package:flutter_hooks/flutter_hooks.dart';

class AsyncProfileView extends HookWidget {
  final ProfileServices services;
  const AsyncProfileView({super.key, required this.services});

  @override
  Widget build(BuildContext context) {
    final profileFuture = useMemoized(() => services.fetchUserProfile());
    final snapshot = useFuture(profileFuture);

    if (snapshot.connectionState == ConnectionState.waiting) {
      return const Center(child: CircularProgressIndicator());
    }
    if (snapshot.hasError) {
      return Center(child: Text('Error: ${snapshot.error}'));
    }
    return Center(child: Text('User: ${snapshot.data?.name}'));
  }
}
```

### 2. Heavy JSON Parsing with Isolate.run (Strongly Typed)
For heavy payloads, always map to a Model within the top-level parsing function to ensure the Isolate returns a strictly typed object.

```dart
import 'dart:isolate';
import 'dart:convert';
import 'package:your_app/features/product/models/product_model.dart';

// 1. TOP-LEVEL CALLBACK: Must be outside the class.
// It parses the JSON AND maps it to the defined Model.
List<ProductModel> _parseMassiveProductList(String jsonString) {
  final Map<String, dynamic> decoded = jsonDecode(jsonString);
  final List<dynamic> list = decoded['data'] ?? [];
  
  // Always return the defined Model, not raw Map/List
  return list.map((e) => ProductModel.fromJson(e as Map<String, dynamic>)).toList();
}

class ProductService {
  Future<List<ProductModel>> fetchMassiveProducts() async {
    final String rawJson = await getRawJsonFromApi(); // Assume this exists
    
    // 2. OFF-LOAD: Return the strongly typed Model list back to Main Isolate
    return await Isolate.run(() => _parseMassiveProductList(rawJson));
  }
}
```

### 3. Long-Lived Worker Isolate
Persistent background workers for continuous data processing.

```dart
import 'dart:isolate';

class ContinuousWorker {
  late SendPort _workerSendPort;
  final ReceivePort _mainReceivePort = ReceivePort();
  Isolate? _isolate;

  Future<void> initialize() async {
    _isolate = await Isolate.spawn(_workerEntry, _mainReceivePort.sendPort);
    _mainReceivePort.listen((message) {
      if (message is SendPort) {
        _workerSendPort = message;
      } else {
        print('Main Isolate received data: $message');
      }
    });
  }

  static void _workerEntry(SendPort mainSendPort) {
    final workerReceivePort = ReceivePort();
    mainSendPort.send(workerReceivePort.sendPort);
    workerReceivePort.listen((message) {
      final result = "Processed: $message";
      mainSendPort.send(result);
    });
  }

  void dispose() {
    _mainReceivePort.close();
    _isolate?.kill();
  }
}
```