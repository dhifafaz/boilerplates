import 'package:intl/intl.dart';

extension DateTimeExtension on DateTime? {
  /// Format ke tanggal standar: 17 Agustus 1945
  String toStandardDate({String? format}) {
    if (this == null) return '-';
    return DateFormat(format ?? 'dd MMMM yyyy', 'id_ID').format(this!);
  }

  /// Format ke waktu: 14:30
  String toTimeOnly() {
    if (this == null) return '-';
    return DateFormat('HH:mm').format(this!);
  }
}
