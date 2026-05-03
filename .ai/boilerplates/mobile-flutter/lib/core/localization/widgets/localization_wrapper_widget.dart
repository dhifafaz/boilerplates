import 'package:flutter/material.dart';
import 'package:easy_localization/easy_localization.dart';

class LocalizationWrapperWidget extends StatelessWidget {
  final Widget child;

  const LocalizationWrapperWidget({super.key, required this.child});

  @override
  Widget build(BuildContext context) {
    return EasyLocalization(
      supportedLocales: const [Locale('id'), Locale('en')],
      path: 'assets/localization',
      startLocale: const Locale('id'),
      saveLocale: true,
      fallbackLocale: const Locale('id'),
      useOnlyLangCode: true,
      child: child,
    );
  }
}
