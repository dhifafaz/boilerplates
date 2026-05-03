import 'package:flutter/material.dart';

/// Extension to facilitate creating colored and bold `TextStyle` from
/// existing styles.
extension TextStyleExtension on TextStyle? {
  TextStyle? onPrimary(BuildContext context) =>
      this!.copyWith(color: Theme.of(context).colorScheme.onPrimary);

  TextStyle get boldStyle => this!.copyWith(fontWeight: FontWeight.bold);

  TextStyle? onBackground(BuildContext context) =>
      this!.copyWith(color: Theme.of(context).colorScheme.onSurface);

  TextStyle? primary(BuildContext context) =>
      this!.copyWith(color: Theme.of(context).colorScheme.primary);

  TextStyle? dynamicColor(Color? color) => this!.copyWith(color: color);

  TextStyle outline(BuildContext context) =>
      this!.copyWith(color: Theme.of(context).colorScheme.outline);

  TextStyle error(BuildContext context) =>
      this!.copyWith(color: Theme.of(context).colorScheme.error);
}
