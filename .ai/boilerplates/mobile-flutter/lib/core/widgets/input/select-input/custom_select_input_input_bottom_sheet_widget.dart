import 'package:boilerplate_mobile/core/themes/extensions/color_scheme_extension.dart';
import 'package:boilerplate_mobile/core/themes/extensions/textstyle_extension.dart';
import 'package:boilerplate_mobile/core/themes/utils/input_decorator_utils.dart';
import 'package:boilerplate_mobile/core/utils/extensions/string_extension.dart';
import 'package:dropdown_search/dropdown_search.dart';
import 'package:flutter/material.dart';
import 'package:phosphor_flutter/phosphor_flutter.dart';

/// Dropdown input yang memunculkan opsi di bottom sheet modal.
class CustomDropdownInputBottomSheetWidget<T> extends StatelessWidget {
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
  final Widget Function(BuildContext, String, dynamic)? errorBuilder;
  const CustomDropdownInputBottomSheetWidget({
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
    this.errorBuilder,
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
            ),
          ),
          popupProps: PopupProps.modalBottomSheet(
            showSelectedItems: true,
            cacheItems: false,
            searchDelay: Duration.zero,
            disabledItemFn: disabledItemFn,
            errorBuilder: errorBuilder,
            containerBuilder: (context, popupWidget) {
              return popupWidget;
            },
            modalBottomSheetProps: ModalBottomSheetProps(
              // padding: EdgeInsets.all(16),
              elevation: 2,

              useSafeArea: true,
              // backgroundColor: Colors.amber,
              shape: RoundedRectangleBorder(
                borderRadius: BorderRadiusGeometry.only(
                  topLeft: Radius.circular(12),
                  topRight: Radius.circular(12),
                ),
              ),
            ),
            listViewProps: ListViewProps(padding: EdgeInsets.only(bottom: 32)),
            fit: FlexFit.loose,
            emptyBuilder: emptyBuilder,
            showSearchBox: showSearchBox,
            searchFieldProps: TextFieldProps(
              containerBuilder: (context, child) {
                return Padding(
                  padding: EdgeInsets.only(
                    left: 16,
                    right: 16,
                    top: 0,
                    bottom: 8,
                  ),
                  child: child,
                );
              },
              decoration: InputDecoration(
                border: InputDecoratorUtils().customBorderInput(
                  context: context,
                  radius: 8,
                  colorBorder: Theme.of(
                    context,
                  ).colorScheme.backgroundColorSecondary,
                ),
                enabledBorder: InputDecoratorUtils().customBorderInput(
                  context: context,
                  radius: 8,
                  colorBorder: Theme.of(
                    context,
                  ).colorScheme.backgroundColorSecondary,
                ),
                focusedBorder: InputDecoratorUtils().customBorderInput(
                  context: context,
                  radius: 8,
                  colorBorder: Theme.of(
                    context,
                  ).colorScheme.backgroundColorSecondary,
                ),
                fillColor: Theme.of(
                  context,
                ).colorScheme.backgroundColorSecondary,
                hintText: 'Cari Item',
                prefixIcon: PhosphorIcon(
                  PhosphorIconsRegular.magnifyingGlass,
                  size: 20,
                ),
              ),
              autofocus: false,
            ),
            itemBuilder: (context, item, isDisabled, isSelected) {
              final label = itemAsString != null
                  ? itemAsString!(item)
                  : item.toString();
              return ListTile(
                minTileHeight: 0,
                minVerticalPadding: 12,
                contentPadding: EdgeInsets.symmetric(horizontal: 20),
                dense: true,
                title: Text(
                  label.toTitleCase(),
                  style: Theme.of(context).textTheme.bodyMedium.dynamicColor(
                    isSelected ? Theme.of(context).colorScheme.primary : null,
                  ),
                ),
                trailing: Container(
                  width: 18,
                  height: 18,
                  padding: EdgeInsets.all(2),
                  decoration: BoxDecoration(
                    border: Border.all(
                      color: Theme.of(context).colorScheme.outline,
                    ),
                    borderRadius: BorderRadius.circular(100),
                  ),
                  child: Center(
                    child: Container(
                      width: 16,
                      height: 16,
                      decoration: BoxDecoration(
                        color: isSelected
                            ? Theme.of(context).colorScheme.primary
                            : null,
                        borderRadius: BorderRadius.circular(100),
                      ),
                    ),
                  ),
                ),
              );
            },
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
