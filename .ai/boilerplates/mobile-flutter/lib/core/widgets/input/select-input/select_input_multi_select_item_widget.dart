import 'package:boilerplate_mobile/core/themes/extensions/color_scheme_extension.dart';
import 'package:boilerplate_mobile/core/themes/extensions/textstyle_extension.dart';
import 'package:dropdown_search/dropdown_search.dart';
import 'package:flutter/material.dart';
import 'package:phosphor_flutter/phosphor_flutter.dart';

/// Item widget untuk menampilkan pilihan yang dipilih dalam dropdown multi-
/// select.
class DropdownMultiSelectItemWidget<T> extends StatelessWidget {
  final String Function(T)? itemAsString;
  final T item;
  final Function(T)? onCallBack;
  const DropdownMultiSelectItemWidget({
    super.key,
    required this.dropDownCustomBGKey,
    this.itemAsString,
    required this.item,
    this.onCallBack,
  });

  final GlobalKey<DropdownSearchState> dropDownCustomBGKey;

  @override
  Widget build(BuildContext context) {
    String getItemString(T? data) {
      if (data == null) {
        return "";
      } else if (itemAsString != null) {
        return itemAsString!(data);
      }

      return data.toString();
    }

    return Container(
      padding: const EdgeInsets.only(left: 8, right: 1),
      margin: const EdgeInsets.symmetric(horizontal: 2, vertical: 1),
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(8),
        color: Theme.of(context).colorScheme.outline.withValues(alpha: .5),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          Flexible(
            child: Text(
              getItemString(item),
              style: Theme.of(context).textTheme.bodySmall?.dynamicColor(
                Theme.of(context).colorScheme.fontColorPlaceholder,
              ),
              overflow: TextOverflow.ellipsis,
            ),
          ),
          const Padding(padding: EdgeInsets.only(left: 8)),
          SizedBox(
            width: 32,
            height: 32,
            child: IconButton(
              iconSize: 20,
              padding: EdgeInsets.zero,
              icon: const Icon(PhosphorIconsRegular.x, size: 18),
              onPressed: onCallBack != null
                  ? () => onCallBack!(item)
                  : () {
                      dropDownCustomBGKey.currentState?.removeItem(item);
                    },
            ),
          ),
        ],
      ),
    );
  }
}
