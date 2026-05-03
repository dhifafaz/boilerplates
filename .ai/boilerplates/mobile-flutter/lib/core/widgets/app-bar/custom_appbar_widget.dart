import 'package:boilerplate_mobile/core/themes/extensions/color_scheme_extension.dart';
import 'package:boilerplate_mobile/core/themes/extensions/textstyle_extension.dart';
import 'package:boilerplate_mobile/core/themes/utils/color_utils.dart';
import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:phosphor_flutter/phosphor_flutter.dart';

/// Custom AppBar wrapper to provide uniform AppBar configuration,
/// including automatic back button and theme styling.
class CustomAppBarWidget extends StatelessWidget
    implements PreferredSizeWidget {
  final Widget? title;
  final List<Widget>? actions;
  final Widget? leading;
  final int? leadingWidth;
  final bool automaticallyImplyLeading;
  final Widget? flexibleSpace;
  final PreferredSizeWidget? bottom;
  final double? elevation;
  final Color? backgroundColor;
  final Brightness? brightness;
  final IconThemeData? iconTheme;
  final TextTheme? textTheme;
  final bool? centerTitle;
  final double? titleSpacing;
  final double? toolbarOpacity;
  final double? bottomOpacity;
  final Color? foregroundColor;
  final double? scrolledUnderElevation;
  final ShapeBorder? shape;
  final double? toolbarHeight;
  final TextStyle? titleTextStyle;
  final TextStyle? toolbarTextStyle;

  const CustomAppBarWidget({
    super.key,
    this.title,
    this.actions,
    this.leading,
    this.automaticallyImplyLeading = true,
    this.flexibleSpace,
    this.bottom,
    this.elevation,
    this.backgroundColor,
    this.brightness,
    this.iconTheme,
    this.textTheme,
    this.centerTitle,
    this.titleSpacing,
    this.toolbarOpacity,
    this.bottomOpacity,
    this.foregroundColor,
    this.scrolledUnderElevation,
    this.shape,
    this.toolbarHeight,
    this.titleTextStyle,
    this.toolbarTextStyle,
    this.leadingWidth,
  });

  @override
  Widget build(BuildContext context) {
    return AppBar(
      title: title,
      actions: actions,
      leadingWidth: leadingWidth == 0 ? 0 : null,
      leading:
          leading ??
          (ModalRoute.of(context)?.canPop == true
              ? IconButton(
                  onPressed: () {
                    context.pop();
                  },
                  icon: Icon(
                    PhosphorIconsRegular.caretLeft,
                    color:
                        foregroundColor ??
                        ColorUtils().getTextColor(
                          Theme.of(context).colorScheme.backgroundColorPrimary,
                        ),
                  ),
                )
              : null),
      automaticallyImplyLeading: automaticallyImplyLeading,
      flexibleSpace: flexibleSpace,
      bottom: bottom,
      elevation: elevation,
      backgroundColor:
          backgroundColor ??
          Theme.of(context).colorScheme.backgroundColorPrimary,
      iconTheme: iconTheme,
      centerTitle: centerTitle,
      toolbarOpacity: toolbarOpacity ?? 1.0,
      titleSpacing: titleSpacing,
      foregroundColor:
          foregroundColor ?? Theme.of(context).colorScheme.fontColorPrimary,
      bottomOpacity: bottomOpacity ?? 1.0,
      scrolledUnderElevation: scrolledUnderElevation,
      shape: shape ?? const RoundedRectangleBorder(),
      titleTextStyle:
          titleTextStyle ??
          Theme.of(
            context,
          ).textTheme.titleMedium?.copyWith(fontSize: 18).boldStyle,
      toolbarHeight: toolbarHeight,
      toolbarTextStyle: toolbarTextStyle,
    );
  }

  @override
  Size get preferredSize {
    if (bottom != null) {
      return Size.fromHeight(kToolbarHeight + bottom!.preferredSize.height);
    }
    return const Size.fromHeight(kToolbarHeight);
  }
}
