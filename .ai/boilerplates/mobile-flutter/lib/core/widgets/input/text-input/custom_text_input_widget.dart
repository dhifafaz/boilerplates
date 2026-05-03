import 'package:boilerplate_mobile/core/themes/extensions/color_scheme_extension.dart';
import 'package:boilerplate_mobile/core/themes/extensions/textstyle_extension.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

/// Input teks kustom yang dipakai secara konsisten di seluruh aplikasi.
///
/// Mendukung label, validasi, helper text, readOnly, dan tampilan border
/// kustom.
class CustomTextInputWidget extends StatelessWidget {
  final String? titleText;
  final Function(String value)? onChanged;
  final String? hintText;
  final AutovalidateMode? autoValidateMode;
  final bool? isRequired;
  final bool? obscureText;
  final TextEditingController? controller;
  final String? Function(String? value)? validator;
  final List<TextInputFormatter>? inputFormatters;
  final TextInputAction? textInputAction;
  final FocusNode? focusNode;
  final bool? enabled;
  final int? maxLength;
  final int? maxLines;
  final TextInputType? keyboardType;
  final Function()? onEditingComplete;
  final Function(String value)? onSubmitted;
  final Function()? onTap;
  final bool? readOnly;
  final String? helperText;
  final Widget? suffixIcon;
  final String? suffixText;
  final TextStyle? titleTextStyle;
  final TextStyle? hintTextStyle;
  final Widget? prefixIcon;
  final InputBorder? border;
  final InputBorder? disabledBorder;
  final InputBorder? focusedBorder;
  final InputBorder? enabledBorder;
  final Color? filledColor;
  final bool? isDense;
  final bool? filled;
  final double? cursorHeight;
  final int? minLines;
  final TextStyle? textStyle;
  final EdgeInsetsGeometry? contentPadding;
  final ScrollController? scrollController;

  const CustomTextInputWidget({
    super.key,
    this.titleText,
    this.onChanged,
    this.hintText,
    this.autoValidateMode,
    this.isRequired = false,
    this.obscureText = false,
    this.controller,
    this.validator,
    this.inputFormatters,
    this.textInputAction,
    this.focusNode,
    this.enabled,
    this.maxLength,
    this.maxLines,
    this.keyboardType,
    this.onEditingComplete,
    this.onSubmitted,
    this.onTap,
    this.readOnly,
    this.helperText,
    this.suffixIcon,
    this.titleTextStyle,
    this.prefixIcon,
    this.suffixText,
    this.hintTextStyle,
    this.border,
    this.disabledBorder,
    this.focusedBorder,
    this.enabledBorder,
    this.filledColor,
    this.isDense = false,
    this.filled = false,
    this.cursorHeight,
    this.minLines,
    this.textStyle,
    this.contentPadding,
    this.scrollController,
  });

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            if (titleText != null)
              Flexible(
                child: Text(
                  titleText ?? "",
                  style:
                      titleTextStyle ?? Theme.of(context).textTheme.labelLarge,
                ),
              ),
            if (isRequired == true)
              Text(
                '*',
                style:
                    (titleTextStyle ?? Theme.of(context).textTheme.bodyMedium)
                        ?.dynamicColor(
                          Theme.of(context).colorScheme.errorColorBase,
                        ),
              ),
          ],
        ),
        if (titleText != null) const SizedBox(height: 8),
        TextFormField(
          scrollController: scrollController,
          style: textStyle,
          cursorHeight: cursorHeight,
          autovalidateMode: autoValidateMode,
          focusNode: focusNode,
          enabled: enabled,
          maxLines: maxLines,
          minLines: minLines,
          maxLength: maxLength,
          onTap: onTap,
          readOnly: readOnly ?? false,
          onEditingComplete: onEditingComplete,
          onFieldSubmitted: onSubmitted,
          obscureText: obscureText ?? false,
          inputFormatters: inputFormatters,
          keyboardType: keyboardType,
          textInputAction: textInputAction,
          onChanged: onChanged,
          controller: controller,

          validator: validator,

          decoration: InputDecoration(
            isDense: isDense,
            contentPadding:
                contentPadding ??
                const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
            counter: const SizedBox(),
            suffixIcon: suffixIcon,
            prefixIcon: prefixIcon,
            suffixText: suffixText,
            hintText: hintText,
            helperText: helperText,
            hintMaxLines: 1,
            hintStyle: hintTextStyle,
            fillColor:
                filledColor ??
                (filled == true
                    ? Theme.of(context).colorScheme.backgroundColorPrimary
                    : enabled == false
                    ? Theme.of(context).colorScheme.borderColorPrimary
                    : null),
            filled: filled == true || filledColor != null || enabled == false,
            border: border,
            enabledBorder: enabledBorder,
            focusedBorder: focusedBorder,
            disabledBorder:
                disabledBorder ??
                OutlineInputBorder(
                  borderRadius: BorderRadius.circular(8),
                  borderSide: BorderSide(
                    color: Theme.of(context).colorScheme.borderColorPrimary,
                  ),
                ),
          ),
          onTapOutside: (event) {
            FocusManager.instance.primaryFocus!.unfocus();
          },
        ),
      ],
    );
  }
}
