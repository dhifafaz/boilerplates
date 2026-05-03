import 'package:flutter/material.dart';

/// Utility kecil untuk membuat border input field yang konsisten di seluruh
/// aplikasi.
class InputDecoratorUtils {
  OutlineInputBorder customBorderInput({
    required BuildContext context,
    double? radius,
    Color? colorBorder,
  }) {
    return OutlineInputBorder(
      borderRadius: BorderRadius.all(Radius.circular(radius ?? 8)),
      borderSide: BorderSide(
        color:
            colorBorder ??
            Theme.of(context).colorScheme.outline.withValues(alpha: .9),
      ),
    );
  }
}
