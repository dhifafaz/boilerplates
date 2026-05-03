import 'dart:math';

import 'package:flutter/material.dart';

/// Utility warna untuk menghitung kontras dan memilih warna teks yang
/// dapat dibaca di atas background tertentu.
class ColorUtils {
  /// Prioritaskan putih jika sudah memenuhi rasio minimum.
  /// Jika putih gagal, coba hitam. Jika keduanya gagal, cari abu-abu netral yang memenuhi.
  Color getTextColor(
    Color background, {
    double minRatio =
        3.0, // 4.5 (AA teks normal), 3.0 (AA teks besar), 7.0 (AAA)
  }) {
    const white = Colors.white;
    const black = Colors.black;

    final crWhite = contrastRatio(white, background);
    if (crWhite >= minRatio) return white; // prioritas putih

    final crBlack = contrastRatio(black, background);
    if (crBlack >= minRatio) return black; // fallback hitam

    // Keduanya gagal → cari abu-abu netral (R=G=B) yang memenuhi minRatio
    final lB = _luminance(background);

    // Syarat luminance linear untuk foreground Lf:
    // Jika Lf >= lB: (Lf + 0.05)/(lB + 0.05) >= R  =>  Lf >= R*(lB+0.05) - 0.05
    // Jika Lf <= lB: (lB + 0.05)/(Lf + 0.05) >= R  =>  Lf <= (lB+0.05)/R - 0.05
    final needBrighter = (minRatio * (lB + 0.05) - 0.05).clamp(0.0, 1.0);
    final needDarker = ((lB + 0.05) / minRatio - 0.05).clamp(0.0, 1.0);

    // Karena user memprioritaskan “arah putih”, coba kandidat lebih terang dulu.
    double? candBright = (needBrighter >= lB) ? needBrighter : null;
    if (candBright != null) {
      final s = _linearToSrgb(candBright);
      final ch = (s * 255).round().clamp(0, 255);
      return Color.fromARGB(255, ch, ch, ch);
    }

    // Kalau tak bisa lebih terang yang valid, pakai kandidat lebih gelap.
    double? candDark = (needDarker <= lB) ? needDarker : null;
    if (candDark != null) {
      final s = _linearToSrgb(candDark);
      final ch = (s * 255).round().clamp(0, 255);
      return Color.fromARGB(255, ch, ch, ch);
    }

    // Fallback ekstrem (harusnya jarang terjadi): pilih sisi kontras lebih tinggi.
    return (crWhite >= crBlack) ? white : black;
  }

  double contrastRatio(Color a, Color b) {
    final la = _luminance(a) + 0.05;
    final lb = _luminance(b) + 0.05;
    return la > lb ? la / lb : lb / la;
  }

  double _srgbToLinear(double c) =>
      (c <= 0.04045) ? (c / 12.92) : pow((c + 0.055) / 1.055, 2.4).toDouble();

  double _linearToSrgb(double c) =>
      (c <= 0.0031308) ? (12.92 * c) : (1.055 * pow(c, 1 / 2.4) - 0.055);

  double _luminance(Color c) {
    // c.r, c.g, c.b udah return double 0.0 - 1.0, jadi langsung gas aja
    final r = _srgbToLinear(c.r);
    final g = _srgbToLinear(c.g);
    final b = _srgbToLinear(c.b);
    return 0.2126 * r + 0.7152 * g + 0.0722 * b;
  }
}
