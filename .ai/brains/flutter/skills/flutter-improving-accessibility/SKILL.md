---
name: flutter-improving-accessibility
description: Mandatory guide for configuring accessibility and adaptive layouts for mobile devices (Smartphones, Tablets, and Foldables). Use this skill WHENEVER you design UI components, handle text scaling, or implement layout changes for different screen factors.
---

# Mobile Accessibility & Adaptive Design

This skill ensures our application is usable for everyone, including users with visual impairments or limited dexterity. We prioritize semantic integrity, high visibility, and adaptive layouts that respect the unique postures of smartphones, tablets, and foldables.

## Contents
- [The Accessible Mobile Philosophy](#the-accessible-mobile-philosophy)
- [Visual Accessibility & Contrast](#visual-accessibility--contrast)
- [Semantics & Screen Readers](#semantics--screen-readers)
- [Adaptive Postures (Tablet & Flip/Foldable)](#adaptive-postures-tablet--flipfoldable)
- [Workflows](#workflows)
- [Examples](#examples)

## The Accessible Mobile Philosophy
- **Inclusion by Default:** Accessibility is not a "later" feature. It is baked into every widget we create.
- **Dynamic Content:** Never hardcode heights for containers containing text. Users might scale their OS fonts to 200%, and your UI MUST handle it without overflow.
- **Standard Tap Targets:** Every interactive element MUST have a minimum hit area of 48x48 logical pixels to accommodate various motor abilities.

## Visual Accessibility & Contrast
- **WCAG Standards:** Maintain a contrast ratio of at least 4.5:1 for normal text and 3.0:1 for large text.
- **Focus Indicators:** Ensure that focused elements (especially for users using external keyboards/controllers on Tablets) have a clear visual boundary.

## Semantics & Screen Readers
- **`Semantics`**: Annotate custom widgets with meaningful labels. If a widget acts as a button but isn't one natively, assign `SemanticsRole.button`.
- **`MergeSemantics`**: Group complex cards (e.g., a product card with image, title, and price) into a single selectable node to prevent "Screen Reader Fatigue."
- **`ExcludeSemantics`**: Hide purely decorative icons (like background patterns) from assistive technologies.

## Adaptive Postures (Tablet & Flip/Foldable)
We differentiate design based on the device context:
- **Smartphones:** Focus on vertical flow and reachability (bottom-heavy actions).
- **Tablets/iPads:** Utilize the extra real estate. Use Master-Detail views or Navigation Rails instead of simple BottomNavs.
- **Foldables/Flip:** Handle "Half-Opened" postures. Ensure the UI doesn't place interactive elements on the "hinge" or "fold" area. Use `DisplayFeature` to detect folds.

## Workflows

### Accessibility Compliance Checklist
- [ ] **Tap Targets:** Is every button/link at least 48x48 pixels?
- [ ] **Text Scaling:** Does the layout break when system fonts are set to "Extra Large"?
- [ ] **Contrast:** Are text colors readable against their backgrounds?
- [ ] **Semantics Labels:** Do custom icons/widgets have descriptive `Semantics` labels?
- [ ] **Grouping:** Are related items wrapped in `MergeSemantics`?

## Examples

### 1. Merging Semantics for a Custom Card
Prevent the screen reader from reading title, price, and description separately. Group them into one logical block.

```dart
// lib/features/product/widgets/product_card_widget.dart
class ProductCardWidget extends StatelessWidget {
  final ProductModel product;
  const ProductCardWidget({super.key, required this.product});

  @override
  Widget build(BuildContext context) {
    return MergeSemantics(
      child: Column(
        children: [
          // Exclude the decorative image from the screen reader
          ExcludeSemantics(child: Image.network(product.imageUrl)),
          Text(product.name, style: Theme.of(context).textTheme.titleMedium),
          Text('\$${product.price}', style: Theme.of(context).textTheme.bodyLarge),
        ],
      ),
    );
  }
}
```

### 2. Adaptive Layout for Tablets & Foldables
Use `LayoutBuilder` or `MediaQuery` to detect screen size and adapt the navigation pattern.

```dart
// lib/features/main/views/main_wrapper_view.dart
class MainWrapperView extends HookWidget {
  final Widget child;
  const MainWrapperView({super.key, required this.child});

  @override
  Widget build(BuildContext context) {
    final screenWidth = MediaQuery.of(context).size.width;
    final isTablet = screenWidth > 600;

    return Scaffold(
      body: Row(
        children: [
          if (isTablet)
            const CustomNavigationRailWidget(), // Side nav for wide screens
          Expanded(child: child),
        ],
      ),
      bottomNavigationBar: isTablet 
          ? null 
          : const CustomBottomNavbarWidget(), // Bottom nav only for phones
    );
  }
}
```

### 3. Accessible Custom Input
When using our `CustomTextInputWidget`, ensure we pass meaningful `hintText` and labels that `Semantics` can pick up.

```dart
CustomTextInputWidget(
  titleText: 'Full Name',
  hintText: 'Enter your legal name',
  isRequired: true,
  // CustomTextInputWidget internally uses TextFormField which has native accessibility
);
```