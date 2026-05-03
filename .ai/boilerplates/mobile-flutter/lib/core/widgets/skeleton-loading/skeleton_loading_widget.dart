import 'package:boilerplate_mobile/core/themes/extensions/color_scheme_extension.dart';
import 'package:flutter/material.dart';
import 'package:shimmer/shimmer.dart';

/// Shimmer placeholder widget used when images or other content
/// are being loaded.
class SkeletonLoadingWidget extends StatelessWidget {
  final double width;
  final double height;
  final double? radius;
  final Color? color;
  const SkeletonLoadingWidget({
    super.key,
    required this.width,
    required this.height,
    this.radius,
    this.color,
  });

  @override
  Widget build(BuildContext context) {
    return ClipRRect(
      borderRadius: BorderRadius.circular(radius ?? 0),
      child: Shimmer(
        gradient: LinearGradient(
          colors: [
            Theme.of(context).colorScheme.outline,
            Theme.of(context).colorScheme.backgroundColorPrimary,
          ],
        ),
        child: Container(
          width: width,
          height: height,
          decoration: BoxDecoration(
            color:
                color ?? Theme.of(context).colorScheme.backgroundColorSecondary,
            borderRadius: BorderRadius.circular(radius ?? 0),
          ),
        ),
      ),
    );
  }
}
