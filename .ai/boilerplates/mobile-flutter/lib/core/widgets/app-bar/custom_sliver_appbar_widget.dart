import 'package:boilerplate_mobile/core/themes/extensions/textstyle_extension.dart';
import 'package:boilerplate_mobile/core/widgets/image-network/image_from_network_widget.dart';
import 'package:flutter/material.dart';
import 'package:flutter_svg/svg.dart';

/// Main widget for displaying custom appbar/sliver header on home page.
///
/// This widget provides two main modes:
/// 1. `showAppBarOnScroll == true`: display simple `SliverAppBar` when scrolling.
/// 2. `showAppBarOnScroll == false`: display full header with background,
///    icon, title, subtitle, and custom content through `contentBuilder`.
class CustomAppbarSliverHomeWidget extends StatelessWidget {
  /// Callback yang dipanggil ketika ukuran header berubah.
  final Function(Size) onChangeSize;

  /// Jika true, tampilkan `SliverAppBar` yang menempel di atas ketika user scroll.
  final bool showAppBarOnScroll;

  /// Jika true, judul akan dipusatkan pada `SliverAppBar`.
  final bool? titleCenter;

  /// Builder untuk konten fleksibel di bawah header utama.
  final Widget Function(BuildContext) contentBuilder;

  /// Judul utama yang ditampilkan di header atau appbar.
  final String title;

  /// Subjudul atau teks tanggal yang ditampilkan di bawah judul.
  final String subtitle;

  /// Warna latar belakang header.
  final Color backgroundColor;

  /// String SVG yang akan ditampilkan sebagai dekorasi background.
  final String backgroundSvg;

  /// Warna teks judul dan subtitle.
  final Color textColor;

  /// URL icon aplikasi yang ditampilkan di pojok kiri header.
  final String appIcon;

  /// Tombol aksi opsional yang ditampilkan di sisi kanan header.
  final List<Widget>? actionButton;

  /// Properti tambahan untuk pengaturan title di `SliverAppBar`.
  final bool centerTitle;

  /// TextStyle khusus untuk judul. Saat tidak disediakan, style default digunakan.
  final TextStyle? titleTextStyle;

  /// Jika true, `SliverAppBar` atau header bagian atas akan disembunyikan.
  final bool hideAppBar;

  /// Jika true, konten builder tidak akan dirender.
  final bool? contentIsEmpty;

  const CustomAppbarSliverHomeWidget({
    super.key,
    required this.onChangeSize,
    required this.showAppBarOnScroll,
    required this.contentBuilder,
    required this.title,
    required this.subtitle,
    required this.backgroundColor,
    this.titleCenter = false,
    this.actionButton,
    required this.textColor,
    required this.backgroundSvg,
    required this.appIcon,
    this.centerTitle = false,
    this.titleTextStyle,
    this.hideAppBar = false,
    this.contentIsEmpty = false,
  });

  @override
  Widget build(BuildContext context) {
    if (showAppBarOnScroll) {
      if (hideAppBar) {
        return const SliverToBoxAdapter(child: SizedBox.shrink());
      }
      return SliverAppBar(
        pinned: true,
        backgroundColor: backgroundColor,
        surfaceTintColor: backgroundColor,
        centerTitle: titleCenter ?? false,
        title: Text(
          title,
          style: Theme.of(
            context,
          ).textTheme.bodyMedium?.boldStyle.copyWith(fontSize: 18),
        ),
        elevation: 1,
      );
    } else {
      return SliverToBoxAdapter(
        child: MeasureSize(
          onChange: onChangeSize,
          child: Container(
            color: backgroundColor,
            child: HeaderSection(
              appIcon: appIcon,
              hideAppBar: hideAppBar,
              actionButton: actionButton,
              textColor: textColor,
              contentIsEmpty: contentIsEmpty,
              title: title,
              dateText: subtitle,
              backgroundColor: backgroundColor,
              backgroundSvg: backgroundSvg,
              contentBuilder: contentBuilder,
            ),
          ),
        ),
      );
    }
  }
}

/// Widget utilitas yang mengukur ukuran child setelah layout selesai.
///
/// Berguna untuk mendapatkan nilai tinggi aktual dari widget sebelum
/// memutuskan threshold scroll atau menyesuaikan tata letak lainnya.
class MeasureSize extends StatefulWidget {
  /// Child widget yang akan diukur.
  final Widget child;

  /// Callback ketika ukuran child berubah.
  final ValueChanged<Size> onChange;

  const MeasureSize({super.key, required this.onChange, required this.child});

  @override
  State<MeasureSize> createState() => _MeasureSizeState();
}

class _MeasureSizeState extends State<MeasureSize> {
  Size? oldSize;

  @override
  Widget build(BuildContext context) {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      final size = context.size;
      if (size != null && oldSize != size) {
        oldSize = size;
        widget.onChange(size);
      }
    });
    return widget.child;
  }
}

/// Bagian header yang menampilkan judul, subtitle, icon, tombol aksi, dan konten custom.
///
/// `HeaderSection` dibungkus dengan `SafeArea` agar tampil rapi pada perangkat
/// dengan notch atau status bar yang berbeda.
class HeaderSection extends StatelessWidget {
  /// Judul utama header.
  final String title;

  /// Teks subtitle atau tanggal.
  final String dateText;

  /// Warna latar belakang section.
  final Color backgroundColor;

  /// Menentukan apakah konten builder kosong atau tidak.
  final bool? contentIsEmpty;

  /// Builder untuk konten fleksibel di bawah judul.
  final WidgetBuilder contentBuilder;

  /// Warna teks untuk judul dan subtitle.
  final Color textColor;

  /// TextStyle khusus untuk judul jika diperlukan.
  final TextStyle? titleTextStyle;

  /// String SVG untuk efek dekoratif latar belakang.
  final String backgroundSvg;

  /// URL icon aplikasi yang ditampilkan di kiri header.
  final String appIcon;

  /// Tombol aksi opsional di pojok kanan header.
  final List<Widget>? actionButton;

  /// Jika true, bagian appbar internal akan disembunyikan.
  final bool hideAppBar;

  const HeaderSection({
    super.key,
    required this.title,
    required this.dateText,
    required this.backgroundColor,
    this.contentIsEmpty,
    required this.contentBuilder,
    required this.textColor,
    required this.backgroundSvg,
    required this.appIcon,
    this.actionButton,
    this.titleTextStyle,
    this.hideAppBar = false,
  });

  @override
  Widget build(BuildContext context) {
    return Stack(
      children: [
        // Latar belakang hijau + SVG motif
        if (backgroundSvg.isNotEmpty)
          Positioned(
            top: -24,
            right: 0,
            child: SizedBox(
              width: 200,
              height: 280,
              child: SvgPicture.string(backgroundSvg, fit: BoxFit.contain),
            ),
          ),

        // Konten header
        SafeArea(
          bottom: false,
          child: Padding(
            padding: EdgeInsets.zero,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                if (!hideAppBar) ...[
                  const SizedBox(height: 16),
                  Padding(
                    padding: const EdgeInsets.symmetric(horizontal: 16),
                    child: Row(
                      children: [
                        if (appIcon.isNotEmpty)
                          ImageFromNetworkWidget(
                            iconUrl: appIcon,
                            width: 32,
                            height: 32,
                          ),
                        Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            if (dateText.isEmpty) SizedBox(height: 12),
                            Padding(
                              padding: const EdgeInsets.symmetric(
                                horizontal: 12,
                              ),
                              child: Text(
                                title,
                                style: Theme.of(context).textTheme.bodyLarge
                                    ?.copyWith(
                                      color: textColor,
                                      fontWeight: FontWeight.w700,
                                    ),
                              ),
                            ),
                            SizedBox(height: (dateText.isEmpty) ? 8 : 2),
                            if (dateText.isNotEmpty)
                              Padding(
                                padding: const EdgeInsets.symmetric(
                                  horizontal: 12,
                                ),
                                child: Text(
                                  dateText,
                                  style: Theme.of(context).textTheme.bodySmall
                                      ?.copyWith(color: textColor),
                                ),
                              ),
                          ],
                        ),
                        if (actionButton != null) ...[
                          const Spacer(),
                          ...actionButton!,
                        ],
                      ],
                    ),
                  ),
                  if (contentIsEmpty == false) ...[const SizedBox(height: 16)],
                ],
                // Builder konten fleksibel (bisa kamu isi apapun)
                if (contentIsEmpty == false) ...[
                  Builder(builder: contentBuilder),
                ],
              ],
            ),
          ),
        ),
      ],
    );
  }
}
