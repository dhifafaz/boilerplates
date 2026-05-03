import 'package:boilerplate_mobile/core/themes/extensions/color_scheme_extension.dart';
import 'package:flutter/material.dart';

/// Custom BottomNavigationBar dengan styling bayangan khusus dan opsi
/// kustomisasi warna / label.
class CustomBottomNavbarWidget extends StatelessWidget {
  final List<BottomNavigationBarItem> items;
  final ValueChanged<int>? onTap;
  final int currentIndex;
  final double? elevation;
  final BottomNavigationBarType? type;
  final Color? fixedColor;
  final Color? backgroundColor;
  final double iconSize;
  final Color? selectedItemColor;
  final Color? unselectedItemColor;
  final IconThemeData? selectedIconTheme;
  final IconThemeData? unselectedIconTheme;
  final double selectedFontSize;
  final double unselectedFontSize;
  final TextStyle? selectedLabelStyle;
  final TextStyle? unselectedLabelStyle;
  final bool? showSelectedLabels;
  final bool? showUnselectedLabels;
  final MouseCursor? mouseCursor;
  final bool? enableFeedback;
  final BottomNavigationBarLandscapeLayout? landscapeLayout;
  final bool useLegacyColorScheme;

  const CustomBottomNavbarWidget({
    super.key,
    required this.items,
    this.onTap,
    this.currentIndex = 0,
    this.elevation,
    this.type,
    this.fixedColor,
    this.backgroundColor,
    this.iconSize = 24.0,
    this.selectedItemColor,
    this.unselectedItemColor,
    this.selectedIconTheme,
    this.unselectedIconTheme,
    this.selectedFontSize = 11.0,
    this.unselectedFontSize = 11.0,
    this.selectedLabelStyle,
    this.unselectedLabelStyle,
    this.showSelectedLabels,
    this.showUnselectedLabels,
    this.mouseCursor,
    this.enableFeedback,
    this.landscapeLayout,
    this.useLegacyColorScheme = true,
  });

  @override
  Widget build(BuildContext context) {
    return Container(
      decoration: const BoxDecoration(
        boxShadow: [
          BoxShadow(
            color: Color(0x28A6B7DA),
            blurRadius: 8,
            offset: Offset(0, -2),
            spreadRadius: 0,
          ),
        ],
      ),
      child: BottomNavigationBar(
        items: items,
        onTap: onTap,
        currentIndex: currentIndex,
        // Praktisnya: kalau udah pakai custom shadow di Container,
        // elevation bawaan harusnya 0 biar nggak nabrak/double shadow.
        elevation: elevation ?? 0.0,
        type: type ?? BottomNavigationBarType.fixed,
        fixedColor: fixedColor,
        backgroundColor:
            backgroundColor ??
            Theme.of(context).colorScheme.backgroundColorPrimary,
        iconSize: iconSize,
        selectedItemColor: selectedItemColor,
        unselectedItemColor: unselectedItemColor,
        selectedIconTheme: selectedIconTheme,
        unselectedIconTheme: unselectedIconTheme,
        selectedFontSize: selectedFontSize,
        unselectedFontSize: unselectedFontSize,
        selectedLabelStyle: selectedLabelStyle,
        unselectedLabelStyle: unselectedLabelStyle,
        showSelectedLabels: showSelectedLabels,
        showUnselectedLabels: showUnselectedLabels,
        mouseCursor: mouseCursor,
        enableFeedback: enableFeedback,
        landscapeLayout:
            landscapeLayout ?? BottomNavigationBarLandscapeLayout.linear,
        useLegacyColorScheme: useLegacyColorScheme,
      ),
    );
  }
}
