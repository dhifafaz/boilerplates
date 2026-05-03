/// Extension for string manipulation, including conversion to Title Case.
extension StringExtension on String {
  String toTitleCase() {
    if (trim().isEmpty) return this;

    String lowerCased = toLowerCase();

    return lowerCased.replaceAllMapped(RegExp(r'[a-z]+'), (match) {
      String word = match.group(0)!;

      if (romanNumerals.contains(word)) {
        return word.toUpperCase();
      }

      return word[0].toUpperCase() + word.substring(1);
    });
  }
}

final romanNumerals = {
  'i',
  'ii',
  'iii',
  'iv',
  'v',
  'vi',
  'vii',
  'viii',
  'ix',
  'x',
  'xi',
  'xii',
  'xiii',
  'xiv',
  'xv',
  'xvi',
  'xvii',
  'xviii',
  'xix',
  'xx',
  'xxi',
  'xxii',
  'xxiii',
  'xxiv',
  'xxv',
  'xxx',
  'xl',
  'l',
};
