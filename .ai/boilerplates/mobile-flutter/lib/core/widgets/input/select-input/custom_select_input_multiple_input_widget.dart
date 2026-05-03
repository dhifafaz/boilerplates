import 'package:boilerplate_mobile/core/themes/extensions/color_scheme_extension.dart';
import 'package:boilerplate_mobile/core/themes/extensions/textstyle_extension.dart';
import 'package:boilerplate_mobile/core/widgets/input/select-input/select_input_multi_select_item_widget.dart';
import 'package:dropdown_search/dropdown_search.dart';
import 'package:flutter/material.dart';

/// Dropdown multi-select kustom dengan tampilan pilihan yang dapat dihapus.
class CustomDropdownMultipleInputWidget<T> extends StatelessWidget {
  final String? title;
  final String? labelText;
  final String? hintText;
  final bool showSearchBox;
  final String Function(T)? itemAsString;
  final void Function(List<T>?)? onSelected;
  final List<T> items;
  final String? Function(T?)? validator;
  final List<T> selectedItem;
  final bool clearButton;
  final bool enabled;
  final Widget Function(BuildContext, String)? emptyBuilder;
  final bool Function(T)? disabledItemFn;
  final TextStyle? hintStyle;
  final bool isRequired;
  final Widget? trailing;
  final TextStyle? titleTextStyle;
  const CustomDropdownMultipleInputWidget({
    super.key,
    this.title,
    this.labelText,
    this.hintText,
    this.itemAsString,
    this.onSelected,
    required this.items,
    this.validator,
    required this.selectedItem,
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
    final dropDownCustomBGKey = GlobalKey<DropdownSearchState<T>>();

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
                      titleTextStyle ??
                      Theme.of(context).textTheme.bodyMedium.dynamicColor(
                        Theme.of(context).colorScheme.errorColorBase,
                      ),
                ),
            ],
          ),
        if (title != null) const SizedBox(height: 10),
        DropdownSearch<T>.multiSelection(
          compareFn: (item1, item2) => item1 == item2,
          enabled: enabled,
          autoValidateMode: AutovalidateMode.onUserInteraction,
          selectedItems: selectedItem,
          validator: (value) {
            return null;
          },
          dropdownBuilder: (context, selectedItems) {
            return Wrap(
              runSpacing: 5,
              spacing: 5,
              crossAxisAlignment: WrapCrossAlignment.center,
              children: selectedItems
                  .map(
                    (e) => DropdownMultiSelectItemWidget(
                      item: e,
                      itemAsString: itemAsString,
                      onCallBack: (item) {
                        selectedItems.remove(item);
                        onSelected?.call(List<T>.from(selectedItems));
                      },
                      dropDownCustomBGKey: dropDownCustomBGKey,
                    ),
                  )
                  .toList(),
            );
          },
          decoratorProps: DropDownDecoratorProps(
            baseStyle: hintStyle,
            decoration: InputDecoration(
              contentPadding: const EdgeInsets.all(10),
              floatingLabelBehavior: FloatingLabelBehavior.always,
              hintText: hintText,
              hintMaxLines: 1,
              floatingLabelStyle: hintStyle,
              // isDense: true,
            ),
          ),

          popupProps: MultiSelectionPopupProps.menu(
            showSelectedItems: true,
            cacheItems: true,
            searchDelay: Duration.zero,
            disabledItemFn: disabledItemFn,
            fit: FlexFit.loose,
            checkBoxBuilder: (context, item, isDisabled, isSelected) =>
                const SizedBox(),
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
