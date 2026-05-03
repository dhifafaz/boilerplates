import 'package:boilerplate_mobile/core/themes/extensions/color_scheme_extension.dart';
import 'package:boilerplate_mobile/core/themes/extensions/textstyle_extension.dart';
import 'package:boilerplate_mobile/core/themes/utils/input_decorator_utils.dart';
import 'package:boilerplate_mobile/core/utils/extensions/string_extension.dart';
import 'package:boilerplate_mobile/core/widgets/input/select-input/select_input_multi_select_item_widget.dart';
import 'package:dropdown_search/dropdown_search.dart';
import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:phosphor_flutter/phosphor_flutter.dart';

class CustomDropdownMultipleInputBottomSheetWidget<T> extends StatefulWidget {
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
  final int maxSelectedItem;
  const CustomDropdownMultipleInputBottomSheetWidget({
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
    this.maxSelectedItem = 0,
  });

  @override
  State<CustomDropdownMultipleInputBottomSheetWidget<T>> createState() =>
      _CustomDropdownMultipleInputBottomSheetWidgetState<T>();
}

class _CustomDropdownMultipleInputBottomSheetWidgetState<T>
    extends State<CustomDropdownMultipleInputBottomSheetWidget<T>> {
  final dropDownCustomBGKey = GlobalKey<DropdownSearchState<T>>();

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        if (widget.title != null)
          Row(
            children: [
              Flexible(
                child: Text(
                  widget.title ?? "",
                  style:
                      widget.titleTextStyle ??
                      Theme.of(context).textTheme.labelLarge,
                ),
              ),
              if (widget.isRequired)
                Text(
                  '*',
                  style:
                      widget.titleTextStyle ??
                      Theme.of(context).textTheme.bodyMedium.dynamicColor(
                        Theme.of(context).colorScheme.errorColorBase,
                      ),
                ),
            ],
          ),
        if (widget.title != null) const SizedBox(height: 10),
        DropdownSearch<T>.multiSelection(
          key: dropDownCustomBGKey,
          compareFn: (item1, item2) => item1 == item2,
          enabled: widget.enabled,
          autoValidateMode: AutovalidateMode.onUserInteraction,
          selectedItems: widget.selectedItem,
          validator: widget.isRequired
              ? (value) {
                  if ((value ?? []).isEmpty) {
                    return 'Harap Pilih ${widget.title}';
                  }
                  return null;
                }
              : null,
          dropdownBuilder: (context, selectedItems) {
            return Wrap(
              runSpacing: 5,
              spacing: 5,
              crossAxisAlignment: WrapCrossAlignment.center,
              children: selectedItems
                  .map(
                    (e) => DropdownMultiSelectItemWidget(
                      item: e,
                      itemAsString: widget.itemAsString,
                      onCallBack: (item) {
                        selectedItems.remove(item);
                        widget.onSelected?.call(List<T>.from(selectedItems));
                      },
                      dropDownCustomBGKey: dropDownCustomBGKey,
                    ),
                  )
                  .toList(),
            );
          },
          decoratorProps: DropDownDecoratorProps(
            baseStyle: widget.hintStyle,
            decoration: InputDecoration(
              contentPadding: const EdgeInsets.all(10),
              floatingLabelBehavior: FloatingLabelBehavior.always,
              hintText: widget.hintText,
              hintMaxLines: 1,
              floatingLabelStyle: widget.hintStyle,
              // isDense: true,
            ),
          ),

          popupProps: MultiSelectionPopupProps.modalBottomSheet(
            onItemAdded: (selectedItems, addedItem) {},
            showSelectedItems: true,
            cacheItems: true,
            searchDelay: Duration.zero,
            disabledItemFn: widget.disabledItemFn,
            containerBuilder: (context, popupWidget) {
              return popupWidget;
            },
            modalBottomSheetProps: ModalBottomSheetProps(
              elevation: 2,
              shape: RoundedRectangleBorder(
                borderRadius: BorderRadiusGeometry.only(
                  topLeft: Radius.circular(12),
                  topRight: Radius.circular(12),
                ),
              ),
            ),
            fit: FlexFit.loose,
            checkBoxBuilder: (context, item, isDisabled, isSelected) =>
                const SizedBox(),
            emptyBuilder: widget.emptyBuilder,
            showSearchBox: widget.showSearchBox,
            searchFieldProps: TextFieldProps(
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
              autofocus: false,
            ),
            itemBuilder: (context, item, isDisabled, isSelected) {
              final label = widget.itemAsString != null
                  ? widget.itemAsString!(item)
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
            validationBuilder: (context, items) {
              if (items.isEmpty) {
                return SizedBox();
              }
              return Column(
                children: [
                  Divider(height: 0),
                  Padding(
                    padding: const EdgeInsets.only(
                      left: 16,
                      right: 16,
                      bottom: 24,
                      top: 8,
                    ),
                    child: Align(
                      alignment: Alignment.center,
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          if (widget.maxSelectedItem == 0
                              ? false
                              : items.length > 1)
                            Text(
                              '*Maksimal item yang dipilih ${widget.maxSelectedItem}',
                              style: Theme.of(context).textTheme.bodyMedium
                                  .dynamicColor(
                                    Theme.of(context).colorScheme.error,
                                  ),
                            ),
                          if (widget.maxSelectedItem == 0
                              ? false
                              : items.length > 1)
                            const SizedBox(height: 8),
                          FilledButton(
                            style: FilledButton.styleFrom(
                              minimumSize: Size(double.infinity, 44),
                            ),
                            onPressed: () {
                              if (widget.maxSelectedItem == 0
                                  ? false
                                  : items.length > 1) {
                                // ScaffoldMessenger.of(context).showSnackBar(
                                //   SnackBar(
                                //     content: Text(
                                //         'Maksimal item yang dipilih ${widget.maxSelectedItem}'),
                                //     duration: Duration(seconds: 10),
                                //   ),
                                // );
                                return;
                              } else {
                                dropDownCustomBGKey.currentState
                                    ?.changeSelectedItems(items);
                                context.pop();
                              }
                            },
                            child: Text("Terapkan"),
                          ),
                        ],
                      ),
                    ),
                  ),
                ],
              );
            },
          ),

          itemAsString: widget.itemAsString,
          items: (filter, loadProps) {
            return widget.items;
          },

          // items: items,
          onSelected: widget.onSelected,
        ),
      ],
    );
  }
}
