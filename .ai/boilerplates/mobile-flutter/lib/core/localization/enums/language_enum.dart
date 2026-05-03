enum LanguageEnum {
  english,
  indonesia,
  system;

  String toShortString() {
    return toString().split('.').last;
  }

  static LanguageEnum fromString(String value) {
    try {
      return LanguageEnum.values.firstWhere(
        (element) => element.toShortString() == value,
        orElse: () => LanguageEnum.indonesia,
      );
    } catch (e) {
      return LanguageEnum.indonesia;
    }
  }
}
