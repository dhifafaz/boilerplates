---
name: flutter-building-plugins
description: Mandatory guide for developing native bridges, federated plugins, and FFI interop. Use this skill WHENEVER you need to access platform-specific APIs (Android/iOS) or native C++ libraries. You MUST follow federated architecture and Android V2 embedding standards.
---

# Developing High-Performance Flutter Plugins

This skill ensures that all native integrations (bridges) are built using the Federated Plugin pattern for scalability and the Android V2 embedding for stable lifecycle management. We prioritize clean Dart interfaces and robust native implementations.

## Contents
- [The Bridge Philosophy](#the-bridge-philosophy)
- [Plugin Architectures (Standard vs Federated)](#plugin-architectures-standard-vs-federated)
- [Directory & Naming Standards](#directory--naming-standards)
- [Workflow: Implementing Android V2 Embedding](#workflow-implementing-android-v2-embedding)
- [Example App Standards (Hooks Only)](#example-app-standards-hooks-only)
- [Examples](#examples)

## The Bridge Philosophy
- **Dart-First Interface:** The public API must be clean, typed, and follow Hook standards.
- **Federated by Default:** For enterprise-grade plugins, split the API, interface, and implementation into separate packages.
- **No Manual Lifecycle:** Android implementations MUST use `FlutterPlugin` and `ActivityAware` to handle attachment/detachment safely.

## Plugin Architectures
Choose the template based on the requirements:
- **Standard Plugin (`--template=plugin`):** For accessing OS-level APIs (Camera, Sensors, Bluetooth) via Method Channels.
- **FFI Plugin (`--template=plugin_ffi`):** For high-performance C/C++ libraries (e.g., TFLite custom ops, image processing).
- **Federated Plugin:** Split into:
  1. **App-facing:** The main package users import.
  2. **Platform-interface:** Defines the `abstract class` contract.
  3. **Platform-implementation:** The actual Kotlin/Swift code.

## Directory & Naming Standards
- **Folder Structure:** Even inside a plugin, use **kebab-case** for categorical folders in `lib/` (e.g., `src/platform-interface/`).
- **File Naming:** Use **snake_case** for all `.dart`, `.kt`, and `.swift` files.
- **Class Suffix:** Dart interfaces should use the `Services` suffix (e.g., `CruzrSensorServices`).

## Workflow: Implementing Android V2 Embedding
1. **Initialize:** Implement `FlutterPlugin` to get access to the `BinaryMessenger`.
2. **Activity Access:** If the plugin needs an `Activity` (e.g., for permissions or intents), implement `ActivityAware`.
3. **Cleanup:** ALWAYS nullify the `MethodChannel` and listeners in `onDetachedFromEngine` to prevent memory leaks.

## Example App Standards (Hooks Only)
The `example/` folder is a showcase of our standards:
- **NO StatefulWidget:** Use `HookWidget` for the example app UI.
- **Custom Widgets:** Reuse core widgets or create local feature widgets (One Class, One File).

## Examples

### 1. Android V2 Embedding (Native Kotlin)
Robust implementation for a custom sensor bridge.

```kotlin
package com.pabrik.custom_sensor

import androidx.annotation.NonNull
import io.flutter.embedding.engine.plugins.FlutterPlugin
import io.flutter.embedding.engine.plugins.activity.ActivityAware
import io.flutter.embedding.engine.plugins.activity.ActivityPluginBinding
import io.flutter.plugin.common.MethodCall
import io.flutter.plugin.common.MethodChannel

class CustomSensorPlugin: FlutterPlugin, MethodChannel.MethodCallHandler, ActivityAware {
    private lateinit var channel : MethodChannel

    override fun onAttachedToEngine(@NonNull binding: FlutterPlugin.FlutterPluginBinding) {
        channel = MethodChannel(binding.binaryMessenger, "custom_sensor")
        channel.setMethodCallHandler(this)
    }

    override fun onMethodCall(@NonNull call: MethodCall, @NonNull result: MethodChannel.Result) {
        if (call.method == "getSensorData") {
            result.success(42.0)
        } else {
            result.notImplemented()
        }
    }

    override fun onDetachedFromEngine(@NonNull binding: FlutterPlugin.FlutterPluginBinding) {
        channel.setMethodCallHandler(null)
    }

    // ActivityAware implementation for permissions/intents
    override fun onAttachedToActivity(binding: ActivityPluginBinding) {}
    override fun onDetachedFromActivityForConfigChanges() {}
    override fun onReattachedToActivityForConfigChanges(binding: ActivityPluginBinding) {}
    override fun onDetachedFromActivity() {}
}
```

### 2. Dart Platform Interface (Federated Pattern)
Standardizing the contract using suffixes and clean abstractions.

```dart
// lib/src/platform-interface/sensor_services.dart
import 'package:plugin_platform_interface/plugin_platform_interface.dart';

abstract class SensorServices extends PlatformInterface {
  SensorServices() : super(token: _token);
  static final Object _token = Object();

  Future<double?> getSensorData();
}
```

### 3. Example App with Hooks
Demonstrating how to consume the plugin using our UI standards.

```dart
// example/lib/main.dart
class SensorExampleView extends HookWidget {
  const SensorExampleView({super.key});

  @override
  Widget build(BuildContext context) {
    final sensorData = useState<double?>(null);
    final sensorService = useMemoized(() => CustomSensorPlugin());

    return Scaffold(
      appBar: AppBar(title: const Text('Sensor Plugin Example')),
      body: Center(
        child: Column(
          children: [
            Text('Data: ${sensorData.value ?? "No Data"}'),
            FilledButton(
              onPressed: () async {
                sensorData.value = await sensorService.getSensorData();
              },
              child: const Text('Fetch Data'),
            ),
          ],
        ),
      ),
    );
  }
}
```