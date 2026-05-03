import 'package:boilerplate_mobile/core/themes/extensions/color_variant.dart';
import 'package:flutter/material.dart';

/// Extension to expand `ColorScheme` with derived colors and application
/// status colors that are frequently used.
extension ColorSchemeExtension on ColorScheme {
  //PRIMARY COLOR SCHEME
  Color get primaryVeryLight =>
      ColorVariant.fromBase(primary, brightness: brightness).veryLight;
  Color get primaryLight =>
      ColorVariant.fromBase(primary, brightness: brightness).light;
  Color get primarySoft =>
      ColorVariant.fromBase(primary, brightness: brightness).soft;
  Color get primaryBase =>
      ColorVariant.fromBase(primary, brightness: brightness).base;
  Color get primaryBold =>
      ColorVariant.fromBase(primary, brightness: brightness).bold;
  Color get primaryDeep =>
      ColorVariant.fromBase(primary, brightness: brightness).deep;

  //SECONDARY COLOR SCHEME
  Color get secondaryVeryLight =>
      ColorVariant.fromBase(secondary, brightness: brightness).veryLight;
  Color get secondaryLight =>
      ColorVariant.fromBase(secondary, brightness: brightness).light;
  Color get secondarySoft =>
      ColorVariant.fromBase(secondary, brightness: brightness).soft;
  Color get secondaryBase =>
      ColorVariant.fromBase(secondary, brightness: brightness).base;
  Color get secondaryBold =>
      ColorVariant.fromBase(secondary, brightness: brightness).bold;
  Color get secondaryDeep =>
      ColorVariant.fromBase(secondary, brightness: brightness).deep;

  //TERTARY COLOR SCHEME
  Color get tertiaryVeryLight =>
      ColorVariant.fromBase(tertiary, brightness: brightness).veryLight;
  Color get tertiaryLight =>
      ColorVariant.fromBase(tertiary, brightness: brightness).light;
  Color get tertiarySoft =>
      ColorVariant.fromBase(tertiary, brightness: brightness).soft;
  Color get tertiaryBase =>
      ColorVariant.fromBase(tertiary, brightness: brightness).base;
  Color get tertiaryBold =>
      ColorVariant.fromBase(tertiary, brightness: brightness).bold;
  Color get tertiaryDeep =>
      ColorVariant.fromBase(tertiary, brightness: brightness).deep;

  //FONT COLOR SCHEME
  Color get fontColorPrimary => brightness == Brightness.light
      ? const Color(0xFF050505)
      : const Color(0xFFFFFFFF);
  Color get fontColorSecondary => brightness == Brightness.light
      ? const Color(0xFF5B5D63)
      : const Color(0xFFB7BABD);
  Color get fontColorPlaceholder => brightness == Brightness.light
      ? const Color(0xFF7A7C81)
      : const Color(0xFF989B9F);
  Color get fontColorDisabled => brightness == Brightness.light
      ? const Color(0xFF989B9F)
      : const Color(0xFF7A7C81);
  Color get fontColorOnAnccent => brightness == Brightness.light
      ? const Color(0xFFFFFFFF)
      : const Color(0xFF050505);

  //BACKGROUND COLOR SCHEME
  Color get backgroundColorPrimary => brightness == Brightness.light
      ? const Color(0xFFFFFFFF)
      : const Color(0xFF0d1629);
  Color get backgroundColorSecondary => brightness == Brightness.light
      ? const Color(0xFFf2f6fa)
      : const Color(0xFF1e293b);

  //BORDER COLOR SCHEME
  Color get borderColorPrimary => brightness == Brightness.light
      ? const Color(0xFFE6E9F0)
      : const Color(0xFF25272B);
  Color get borderColorSecondary => brightness == Brightness.light
      ? const Color(0xFFB7BABD)
      : const Color(0xFF5B5D63);

  //STATE SUCCESS COLOR SCHEME
  Color get successColorBase => const Color(0xFF167C30);
  Color get successColorBaseLight => const Color(0xFFE8F2EA);

  //STATE WARNING COLOR SCHEME
  Color get warningColorBase => const Color(0xFFE89F05);
  Color get warningColorLight => const Color(0xFFFFF7E6);

  //STATE ERROR COLOR SCHEME
  Color get errorColorBase => const Color(0xFFD12727);
  Color get errorColorLight => const Color(0xFFFAE9E9);

  //STATE INFO COLOR SCHEME
  Color get infoColorBase => const Color(0xFF0177AD);
  Color get infoColorLight => const Color(0xFFE6F1F7);

  //STATE DANGER COLOR SCHEME
  Color get dangerColorBase => const Color(0xFFCB4F4F);
  Color get dangerColorLight => const Color(0xFF500F0F);
  Color get dangerColorSoft => const Color(0xFFAD2020);

  // NEUTRAL COLOR SCHEME
  Color get neutralColorBase => const Color(0xFF7A7C81);
  Color get neutral100ColorBase => const Color(0xFFF5F7FA);
  Color get neutral300ColorBase => const Color(0xFFB7BABD);
  Color get neutral500ColorBase => const Color(0xFF7A7C81);

  Color get quinaryBase => const Color(0xFF8E44AD);
  Color get quaternaryBase => const Color(0xFFC70039);

  Color get senaryBase => const Color(0xFFE94E77);

  Color get sentimentPositiveLight => const Color(0xFFEAE6FF);
  Color get sentimentPositiveBase => const Color(0xFF2A01FF);
  Color get sentimentNegativeLight => const Color(0xFFFFE6E6);
  Color get sentimentNegativeBase => const Color(0xFFFD0904);
  Color get sentimentNeutralLight => const Color(0xFFF2F2F2);
  Color get sentimentNeutralBase => const Color(0xFF808080);
}
