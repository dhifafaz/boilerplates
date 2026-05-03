import 'package:boilerplate_mobile/core/constant.dart';
import 'package:boilerplate_mobile/core/widgets/skeleton-loading/skeleton_loading_widget.dart';
import 'package:flutter/material.dart';
import 'package:flutter_cache_manager/flutter_cache_manager.dart';
import 'package:flutter_hooks/flutter_hooks.dart';
import 'package:flutter_svg/flutter_svg.dart';

/// Widget yang menampilkan gambar dari URL dengan caching dan placeholder
/// skeleton loading.
///
/// Dapat menampilkan file SVG atau bitmap, serta mendukung normalisasi URL
/// untuk sumber media internal.
class ImageFromNetworkWidget extends HookWidget {
  final String iconUrl;
  final double? width;
  final double? height;
  final BoxFit? boxFit;
  final double? radius;
  const ImageFromNetworkWidget({
    super.key,
    required this.iconUrl,
    this.boxFit,
    this.height = 32,
    this.width = 32,
    this.radius,
  });

  String _resolveUrl(String iconUrl) {
    if (iconUrl.isEmpty) return '';
    final normalizedIconUrl =
        iconUrl.trim().startsWith('{') && iconUrl.trim().endsWith('}')
        ? iconUrl.trim().substring(1, iconUrl.trim().length - 1).trim()
        : iconUrl.trim();
    if (normalizedIconUrl.startsWith('http://') ||
        normalizedIconUrl.startsWith('https://')) {
      return normalizedIconUrl;
    }
    if (normalizedIconUrl.startsWith('/cdn/media')) {
      return "$baseUrlENV$normalizedIconUrl";
    }
    if (normalizedIconUrl.startsWith('/media/')) {
      return "$baseUrlENV/cdn$normalizedIconUrl";
    }
    if (normalizedIconUrl.startsWith('s3:/')) {
      final url = normalizedIconUrl.replaceFirst(RegExp(r'^s3:/+'), '');
      return "$baseUrlENV/cdn/media/$url";
    }
    return "$baseUrlENV/cdn/media$normalizedIconUrl";
  }

  @override
  Widget build(BuildContext context) {
    if (iconUrl.isEmpty) {
      return const SizedBox.shrink();
    } else {
      final correctedUrl = _resolveUrl(iconUrl);

      final future = useMemoized(
        () => DefaultCacheManager().getSingleFile(correctedUrl),
        [ValueKey("$correctedUrl-callback-widget").toString()],
      );
      return FutureBuilder(
        key: ValueKey(correctedUrl),
        future: future,
        builder: (context, data) {
          switch (data.connectionState) {
            case ConnectionState.waiting:
              return SkeletonLoadingWidget(
                height: height ?? 32,
                width: width ?? 32,
                radius: radius ?? 8,
              );
            case ConnectionState.done:
              try {
                if (data.data != null) {
                  if (iconUrl.toLowerCase().endsWith('svg')) {
                    return SvgPicture.file(
                      data.requireData,
                      height: height,
                      width: width,
                      fit: boxFit ?? BoxFit.contain,
                    );
                  } else {
                    return ClipRRect(
                      borderRadius: BorderRadius.circular(radius ?? 8),
                      child: Image.file(
                        data.requireData,
                        width: width,
                        height: height,
                        fit: boxFit,
                        errorBuilder: (context, error, stackTrace) {
                          return SizedBox();
                        },
                      ),
                    );
                  }
                } else {
                  return const SizedBox();
                }
              } catch (e) {
                return SizedBox.shrink();
              }

            default:
              return SkeletonLoadingWidget(
                height: height ?? 32,
                width: width ?? 32,
                radius: radius ?? 8,
              );
          }
        },
      );
    }
  }
}
