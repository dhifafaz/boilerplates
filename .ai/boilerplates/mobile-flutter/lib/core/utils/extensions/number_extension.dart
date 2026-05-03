import 'package:intl/intl.dart';

extension NumExtension on num? {
  /// Format ke Rupiah: 150000 -> Rp 150.000
  String toRupiah({bool withSymbol = true}) {
    if (this == null) return withSymbol ? 'Rp 0' : '0';
    final formatCurrency = NumberFormat.currency(
      locale: 'id_ID',
      symbol: withSymbol ? 'Rp ' : '',
      decimalDigits: 0,
    );
    return formatCurrency.format(this);
  }

  /// Format angka ribuan biasa: 150000 -> 150.000
  String toThousandFormat() {
    if (this == null) return '0';
    final formatCurrency = NumberFormat('#,##0', 'id_ID');
    return formatCurrency.format(this);
  }
}
