import 'package:boilerplate_mobile/core/themes/extensions/color_scheme_extension.dart';
import 'package:boilerplate_mobile/core/themes/extensions/textstyle_extension.dart';
import 'package:flutter/material.dart';

/// Widget radio button kustom dengan styling tag dan opsi inline.
///
/// Mendukung judul, status required, dan callback perubahan item.
class CustomRadioInputWidget<T> extends StatelessWidget {
  final String? title;
  final String? labelText;
  final String? hintText;
  final List<T> items;
  final T? selectedItem;
  final String Function(T)? itemAsString;
  final void Function(T?)? onChanged;
  final String? Function(T?)? validator;
  final bool isRequired;
  final bool enabled;
  final TextStyle? titleTextStyle;
  final TextStyle? hintStyle;
  final TextStyle? optionTextStyle;
  final Color? selectedColor;
  final Color? unselectedColor;
  final Color? selectedBackgroundColor;
  final double? spacing;
  final Axis? direction;
  final double? runSpacing;
  final EdgeInsets? optionPadding;
  final BorderRadius? optionBorderRadius;
  final double? optionBorderWidth;

  const CustomRadioInputWidget({
    super.key,
    this.title,
    this.labelText,
    this.hintText,
    required this.items,
    this.selectedItem,
    this.itemAsString,
    this.onChanged,
    this.validator,
    this.isRequired = false,
    this.enabled = true,
    this.titleTextStyle,
    this.hintStyle,
    this.optionTextStyle,
    this.selectedColor,
    this.unselectedColor,
    this.selectedBackgroundColor,
    this.spacing = 8,
    this.runSpacing = 12,
    this.optionPadding,
    this.optionBorderRadius,
    this.optionBorderWidth,
    this.direction,
  });

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final selectedColor = this.selectedColor ?? theme.colorScheme.primary;
    final unselectedColor = this.unselectedColor ?? theme.colorScheme.outline;
    final selectedBackgroundColor =
        this.selectedBackgroundColor ??
        theme.colorScheme.primary.withValues(alpha: 0.1);
    const defaultOptionPadding = EdgeInsets.only(
      bottom: 2,
      top: 2,
      right: 12,
      left: 4,
    );
    final defaultBorderRadius = BorderRadius.circular(8);

    return FormField<T>(
      initialValue: selectedItem,
      validator: validator,
      builder: (FormFieldState<T> state) {
        return Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                if (title != null)
                  Flexible(
                    child: Text(
                      title!,
                      style:
                          titleTextStyle ??
                          Theme.of(context).textTheme.labelLarge,
                    ),
                  ),
                if (isRequired == true)
                  Text(
                    '*',
                    style:
                        titleTextStyle ??
                        Theme.of(context).textTheme.bodyMedium?.dynamicColor(
                          Theme.of(context).colorScheme.errorColorBase,
                        ),
                  ),
              ],
            ),
            if (title != null) const SizedBox(height: 8),
            Wrap(
              spacing: spacing!,
              direction: direction ?? Axis.horizontal,
              runSpacing: runSpacing!,
              children: items.map((item) {
                final bool isSelected = selectedItem == item;
                final String label =
                    itemAsString?.call(item) ?? item.toString();
                return Container(
                  margin: const EdgeInsets.symmetric(horizontal: 4),
                  padding: optionPadding ?? defaultOptionPadding,
                  decoration: BoxDecoration(
                    border: Border.all(
                      color: isSelected ? selectedColor : unselectedColor,
                      width: optionBorderWidth ?? 1,
                    ),
                    borderRadius: optionBorderRadius ?? defaultBorderRadius,
                    color: isSelected
                        ? selectedBackgroundColor
                        : Theme.of(context).colorScheme.backgroundColorPrimary,
                  ),
                  child: Row(
                    mainAxisAlignment: MainAxisAlignment.start,
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      RadioGroup<T>(
                        groupValue: selectedItem,
                        onChanged: (value) {
                          state.didChange(value);
                          onChanged?.call(value);
                        },
                        child: Radio<T>(
                          value: item,
                          enabled:
                              enabled, // Tinggal passing boolean lu ke sini
                          activeColor: selectedColor,
                        ),
                      ),
                      Flexible(
                        child: InkWell(
                          splashFactory: NoSplash.splashFactory,
                          splashColor: Colors.transparent,
                          borderRadius:
                              optionBorderRadius ?? defaultBorderRadius,
                          onTap: enabled
                              ? () {
                                  state.didChange(item);
                                  onChanged?.call(item);
                                }
                              : null,
                          child: Text(
                            label.isEmpty ? "-" : label,
                            style:
                                (optionTextStyle ?? theme.textTheme.bodyMedium)
                                    ?.copyWith(
                                      color: isSelected
                                          ? selectedColor
                                          : theme.colorScheme.fontColorPrimary,
                                      fontWeight: isSelected
                                          ? FontWeight.bold
                                          : FontWeight.normal,
                                    ),
                          ),
                        ),
                      ),
                    ],
                  ),
                );
              }).toList(),
            ),
            if (state.hasError)
              Padding(
                padding: const EdgeInsets.only(top: 8.0),
                child: Text(
                  state.errorText!,
                  style: theme.textTheme.bodySmall?.copyWith(
                    color: theme.colorScheme.error,
                  ),
                ),
              ),
          ],
        );
      },
    );
  }
}
