---
name: flutter-adding-permission
description: Mandatory guide for handling system permissions (Camera, Storage, Location, etc.) across Android and iOS. Use this skill WHENEVER a feature requires hardware or sensitive data access. You MUST ensure OS configuration and centralized utility usage.
---

# Handling System Permissions

This skill ensures that permission requests are handled gracefully, transparently, and consistently. We avoid scattered permission logic by using a centralized utility and strictly following OS-specific configuration requirements.

## Contents
- [The Permission Philosophy](#the-permission-philosophy)
- [OS Configuration (Mandatory)](#os-configuration-mandatory)
- [Centralized Permission Utility](#centralized-permission-utility)
- [Workflow: Implementing a Permission-Gated Feature](#workflow-implementing-a-permission-gated-feature)
- [Examples](#examples)

## The Permission Philosophy
- **Graceful Handling:** Never assume a permission is granted. Always check before executing hardware-dependent code.
- **Explain Why:** For sensitive permissions (like Location), provide a custom dialog/explanation BEFORE the system prompt to increase the "Grant" rate.
- **Centralized Logic:** UI components should never call `permission_handler` directly. Use a dedicated `PermissionServices` or `PermissionUtils` class.

## OS Configuration (Mandatory)
Before writing Dart code, you MUST configure the native platforms:

### 1. Android (`android/app/src/main/AndroidManifest.xml`)
Add the required `<uses-permission>` tags inside the `<manifest>` node.
```xml
<uses-permission android:name="android.permission.CAMERA" />
<uses-permission android:name="android.permission.READ_EXTERNAL_STORAGE" />
```

### 2. iOS (`ios/Runner/Info.plist`)
Add the usage description keys. THE APP WILL CRASH OR BE REJECTED if these descriptions are missing or too generic.
```xml
<key>NSCameraUsageDescription</key>
<string>This app needs camera access to scan QR codes for SIPENA survey data.</string>
```

## Centralized Permission Utility
We store permission logic in `lib/core/utils/permission-handler/` using **kebab-case** for the directory.

- **Location:** `lib/core/utils/permission-handler/permission_utils.dart`.
- **Class Name:** `PermissionUtils` or `PermissionServices`.

## Workflow: Implementing a Permission-Gated Feature
- [ ] **Step 1: Native Config.** Add permissions to `AndroidManifest.xml` and `Info.plist`.
- [ ] **Step 2: Utility Check.** Implement a check/request function in `PermissionUtils`.
- [ ] **Step 3: UI Integration.** Use `HookWidget` to trigger the check before performing an action.
- [ ] **Step 4: Handle "Permanently Denied".** If a user denies twice, provide a button to "Open App Settings" using `openAppSettings()`.

## Examples

### 1. Centralized Permission Service
```dart
// lib/core/utils/permission-handler/permission_services.dart
import 'package:permission_handler/permission_handler.dart';

class PermissionServices {
  /// Request camera access and return true if granted.
  Future<bool> requestCameraPermission() async {
    final status = await Permission.camera.request();
    
    if (status.isGranted) return true;
    
    if (status.isPermanentlyDenied) {
      // Logic to show a dialog suggesting to open settings
      await openAppSettings();
    }
    
    return false;
  }
}
```

### 2. UI Integration with Hooks
Using `useEffect` to check permissions when a "Camera View" is mounted, or using a button callback.

```dart
// lib/features/survey/views/camera_scanner_view.dart
class CameraScannerView extends HookWidget {
  const CameraScannerView({super.key});

  @override
  Widget build(BuildContext context) {
    final permissionService = useMemoized(() => PermissionServices());

    return Scaffold(
      body: Center(
        child: FilledButton(
          onPressed: () async {
            final isGranted = await permissionService.requestCameraPermission();
            if (isGranted) {
              // Proceed to Camera Logic
            } else {
              // Show error/denied UI
            }
          },
          child: const Text('Start Scanning'),
        ),
      ),
    );
  }
}
```