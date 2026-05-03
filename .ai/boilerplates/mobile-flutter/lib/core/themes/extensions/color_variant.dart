import 'package:flutter/material.dart';
import 'dart:math' as math;

/// Derived color model that generates shade and tint variations from base
/// color to support dynamic themes.
class ColorVariant {
  final Color veryLight;
  final Color light;
  final Color soft;
  final Color base;
  final Color bold;
  final Color deep;

  ColorVariant({
    required this.veryLight,
    required this.light,
    required this.soft,
    required this.base,
    required this.bold,
    required this.deep,
  });

  factory ColorVariant.fromBase(
    Color baseColor, {
    Brightness brightness = Brightness.light,
  }) {
    return ColorVariant(
      veryLight: brightness == Brightness.light
          ? _adjustLightness(baseColor, 0.99, 1.0)
          : _adjustLightness(baseColor, 0.1, 0.9),
      light: brightness == Brightness.light
          ? _adjustLightness(baseColor, 0.94, 0.55)
          : _adjustLightness(baseColor, 0.16, 0.88),
      soft: brightness == Brightness.light
          ? _adjustLightness(baseColor, 0.72, 0.55)
          : _adjustLightness(baseColor, 0.28, 0.87),
      base: brightness == Brightness.light
          ? baseColor
          : _adjustLightness(baseColor, 0.45, 0.80),
      bold: brightness == Brightness.light
          ? _adjustLightness(baseColor, 0.28, 0.87)
          : _adjustLightness(baseColor, 0.72, 0.55),
      deep: brightness == Brightness.light
          ? _adjustLightness(baseColor, 0.16, 0.88)
          : _adjustLightness(baseColor, 0.94, 0.55),
    );
  }

  factory ColorVariant.dark(Color baseColor) {
    return ColorVariant(
      veryLight: _adjustLightness(baseColor, 0.1, 0.9),
      light: _adjustLightness(baseColor, 0.16, 0.88),
      soft: _adjustLightness(baseColor, 0.28, 0.87),
      // base: _adjustLightness(baseColor, 0.15, 0.80),
      base: baseColor,
      bold: _adjustLightness(baseColor, 0.72, 0.55),
      deep: _adjustLightness(baseColor, 0.94, 0.55),
    );
  }

  static Color _adjustLightness(
    Color color,
    double targetLightness,
    double saturation,
  ) {
    HSLColor hsl = HSLColor.fromColor(color);
    return HSLColor.fromAHSL(
      hsl.alpha,
      hsl.hue,
      saturation,
      targetLightness,
    ).toColor();
  }

  static Map<int, Color> generateMaterialScale(Color baseColor) {
    return {
      100: _adjustLightness(baseColor, 0.95, 0.85),
      200: _adjustLightness(baseColor, 0.85, 0.85),
      300: _adjustLightness(baseColor, 0.70, 0.87),
      400: _adjustLightness(baseColor, 0.60, 0.88),
      500: baseColor,
      600: _adjustLightness(baseColor, 0.45, 0.89),
      700: _adjustLightness(baseColor, 0.35, 0.90),
      800: _adjustLightness(baseColor, 0.27, 0.90),
      900: _adjustLightness(baseColor, 0.20, 0.90),
    };
  }

  bool isColorReadable(Color backgroundColor, Color textColor) {
    return _calculateContrast(backgroundColor, textColor) >= 4.5;
  }

  static double _calculateContrast(Color color1, Color color2) {
    double luminance1 = color1.computeLuminance();
    double luminance2 = color2.computeLuminance();

    double lighter = math.max(luminance1, luminance2);
    double darker = math.min(luminance1, luminance2);

    return (lighter + 0.05) / (darker + 0.05);
  }
}

List<Color> generateColors({required Color baseColor}) {
  List<Color> result = [];
  ColorVariant generateColor = ColorVariant.fromBase(baseColor);
  result.addAll([
    generateColor.veryLight,
    generateColor.light,
    generateColor.soft,
    generateColor.base,
    generateColor.bold,
    generateColor.deep,
  ]);
  return result;
}
