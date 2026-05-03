import 'package:boilerplate_mobile/core/widgets/input/text-input/custom_text_input_widget.dart';
import 'package:flutter/material.dart';
import 'package:flutter_hooks/flutter_hooks.dart';
import 'package:phosphor_flutter/phosphor_flutter.dart';

class CustomPasswordInputWidget extends HookWidget {
  final TextEditingController? controller;
  final String? titleText;
  final String? hintText;
  final String? Function(String?)? validator;
  final TextInputAction? textInputAction;
  final Function(String)? onSubmitted;
  final bool isRequired;

  const CustomPasswordInputWidget({
    super.key,
    this.controller,
    this.titleText,
    this.hintText,
    this.validator,
    this.textInputAction,
    this.onSubmitted,
    this.isRequired = false,
  });

  @override
  Widget build(BuildContext context) {
    // Menggunakan useState untuk toggle visibility password
    final isObscured = useState(true);

    return CustomTextInputWidget(
      controller: controller,
      titleText: titleText ?? "Password",
      hintText: hintText ?? "Enter your password",
      obscureText: isObscured.value,
      validator: validator,
      textInputAction: textInputAction,
      onSubmitted: onSubmitted,
      isRequired: isRequired,
      suffixIcon: IconButton(
        icon: Icon(
          isObscured.value
              ? PhosphorIconsRegular.eyeSlash
              : PhosphorIconsRegular.eye,
        ),
        onPressed: () => isObscured.value = !isObscured.value,
      ),
    );
  }
}
