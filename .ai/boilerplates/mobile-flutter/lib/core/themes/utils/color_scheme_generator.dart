import 'package:boilerplate_mobile/core/themes/extensions/color_scheme_extension.dart';
import 'package:flutter/material.dart';

/// ColorScheme generator that builds color scheme from seed color and
/// adds custom values like `outline` and `error`.
class ColorSchemeGenerator {
  static ColorScheme generate({
    required Color primary,
    required Brightness brightness,
    Color? secondary,
    Color? tertiary,
  }) {
    ColorScheme tempColorScheme = ColorScheme.fromSeed(
      seedColor: primary,
      brightness: brightness,
      primary: primary,
      secondary: secondary,
      tertiary: tertiary,
      dynamicSchemeVariant: DynamicSchemeVariant.content,
    );
    ColorScheme finalColorScheme = tempColorScheme.copyWith(
      outline: tempColorScheme.borderColorPrimary,
      error: tempColorScheme.errorColorBase,
    );
    return finalColorScheme;
  }
}
