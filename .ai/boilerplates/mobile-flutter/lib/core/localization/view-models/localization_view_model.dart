import 'package:boilerplate_mobile/core/localization/enums/language_enum.dart';
import 'package:boilerplate_mobile/core/localization/utils/localization_utils.dart';
import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';

class LocalizationViewModel extends ChangeNotifier {
  LanguageEnum? _languageEnum = LanguageEnum.indonesia;
  LanguageEnum? get languageEnum => _languageEnum;

  Future<LanguageEnum?> getLocale() async {
    _languageEnum = await LocalizationUtils.getLanguagePreference();
    notifyListeners();
    return _languageEnum;
  }

  Future<void> saveLocale(LanguageEnum language, BuildContext context) async {
    switch (language) {
      case LanguageEnum.english:
        await context.setLocale(const Locale('en'));
        _languageEnum = language;
        await LocalizationUtils.saveLanguagePreference(language);
        notifyListeners();
      case LanguageEnum.indonesia:
        await context.setLocale(const Locale('id'));
        _languageEnum = language;
        await LocalizationUtils.saveLanguagePreference(language);
        notifyListeners();
      case LanguageEnum.system:
        await context.resetLocale();
        _languageEnum = language;
        await LocalizationUtils.saveLanguagePreference(language);
        notifyListeners();
    }
  }
}
