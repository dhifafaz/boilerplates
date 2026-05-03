import 'package:boilerplate_mobile/core/localization/contants.dart';
import 'package:boilerplate_mobile/core/localization/enums/language_enum.dart';
import 'package:shared_preferences/shared_preferences.dart';

class LocalizationUtils {
  static Future<LanguageEnum> getLanguagePreference() async {
    final prefs = await SharedPreferences.getInstance();
    final languageModeString = prefs.getString(languagePreferenceKey);
    return LanguageEnum.fromString(languageModeString ?? 'id');
  }

  static Future<void> saveLanguagePreference(LanguageEnum language) async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString(languagePreferenceKey, language.toShortString());
  }
}
