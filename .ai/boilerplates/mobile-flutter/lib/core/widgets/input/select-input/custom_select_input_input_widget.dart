import 'package:boilerplate_mobile/core/themes/extensions/color_scheme_extension.dart';
import 'package:boilerplate_mobile/core/themes/extensions/textstyle_extension.dart';
import 'package:dropdown_search/dropdown_search.dart';
import 'package:flutter/material.dart';

/// Dropdown input sederhana dengan dukungan search dan validasi.
class CustomDropdownInputWidget<T> extends StatelessWidget {
  final String? title;
  final String? labelText;
  final String? hintText;
  final bool showSearchBox;
  final String Function(T)? itemAsString;
  final void Function(T?)? onSelected;
  final List<T> items;
  final String? Function(T?)? validator;
  final T? selectedItem;
  final bool clearButton;
  final bool enabled;
  final Widget Function(BuildContext, String)? emptyBuilder;
  final bool Function(T)? disabledItemFn;
  final TextStyle? hintStyle;
  final bool isRequired;
  final Widget? trailing;
  final TextStyle? titleTextStyle;
  const CustomDropdownInputWidget({
    super.key,
    this.title,
    this.labelText,
    this.hintText,
    this.itemAsString,
    this.onSelected,
    required this.items,
    this.validator,
    this.selectedItem,
    this.emptyBuilder,
    this.disabledItemFn,
    this.hintStyle,
    this.clearButton = false,
    this.showSearchBox = false,
    this.isRequired = false,
    this.enabled = true,
    this.titleTextStyle,
    this.trailing,
  });

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        if (title != null)
          Row(
            children: [
              Flexible(
                child: Text(
                  title ?? "",
                  style:
                      titleTextStyle ?? Theme.of(context).textTheme.labelLarge,
                ),
              ),
              if (isRequired)
                Text(
                  '*',
                  style:
                      (titleTextStyle ?? Theme.of(context).textTheme.bodyMedium)
                          .dynamicColor(
                            Theme.of(context).colorScheme.errorColorBase,
                          ),
                ),
            ],
          ),
        if (title != null) const SizedBox(height: 10),
        DropdownSearch<T>(
          compareFn: (item1, item2) => item1 == item2,
          enabled: enabled,
          autoValidateMode: AutovalidateMode.onUserInteraction,
          validator: validator,
          selectedItem: selectedItem,

          clickProps: const ClickProps(),

          decoratorProps: DropDownDecoratorProps(
            baseStyle: hintStyle,
            decoration: InputDecoration(
              floatingLabelBehavior: FloatingLabelBehavior.always,
              hintText: hintText,
              hintMaxLines: 1,
              floatingLabelStyle: hintStyle,
              // isDense: true,
            ),
          ),
          popupProps: PopupProps.menu(
            menuProps: const MenuProps(),
            searchDelay: Duration.zero,
            disabledItemFn: disabledItemFn,
            fit: FlexFit.loose,
            emptyBuilder: emptyBuilder,
            showSearchBox: showSearchBox,
            searchFieldProps: const TextFieldProps(autofocus: false),
          ),
          itemAsString: itemAsString,
          items: (filter, loadProps) {
            return items;
          },
          // items: items,
          onSelected: onSelected,
        ),
      ],
    );
  }
}
