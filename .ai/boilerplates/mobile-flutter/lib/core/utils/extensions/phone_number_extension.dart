/// Utility extension for normalizing phone numbers to standard format.
extension PhoneNumberFormatter on String {
  /// Format phone number to standard prefix (default: +62)
  String toStandardPhoneNumber({String prefix = '+62'}) {
    // Bersihin spasi atau strip (user kadang suka aneh ngetiknya)
    String cleaned = trim().replaceAll('-', '').replaceAll(' ', '');

    if (cleaned.isEmpty) return '';

    // Kalau udah bener depannya +62, gas aja langsung
    if (cleaned.startsWith(prefix)) return cleaned;

    // Kalau depannya 62 doang (ketinggalan plus), tambahin plus
    final prefixNoPlus = prefix.replaceAll('+', '');
    if (cleaned.startsWith(prefixNoPlus)) {
      return '+$cleaned';
    }

    // Kalau depannya 0, babat 0-nya, ganti pake prefix
    if (cleaned.startsWith('0')) {
      return '$prefix${cleaned.substring(1)}';
    }

    // Kalau user ngetik langsung 812... (tanpa 0 dan tanpa 62)
    return '$prefix$cleaned';
  }
}
