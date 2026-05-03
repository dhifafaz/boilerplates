---
name: flutter-building-layouts
description: Mandatory guide for architecting UI structures using the constraint system. Use this skill WHENEVER you build new screens, refine complex layouts, or implement adaptive designs. Includes GridView strategies for automatic responsiveness without manual LayoutBuilders.
---

# Architecting High-Performance Layouts

This skill ensures that our UI is robust, pixel-perfect, and adaptive across all mobile form factors. We prioritize efficient layout widgets like GridView to achieve responsiveness with minimal boilerplate.

## Contents
- [The Golden Rule: Constraints & Sizes](#the-golden-rule-constraints--sizes)
- [Structural Widget Standards](#structural-widget-standards)
- [GridView: Automatic Responsiveness](#gridview-automatic-responsiveness)
- [Adaptive Design (Foldables & Tablets)](#adaptive-design-foldables--tablets)
- [The "Deconstruction" Workflow](#the-deconstruction-workflow)
- [Examples](#examples)

## The Golden Rule: Constraints & Sizes
Master the fundamental flow to avoid "Unbounded Constraint" errors:
1.  **Constraints Go Down:** The parent tells the child, "You can be this big or this small."
2.  **Sizes Go Up:** The child tells the parent, "I want to be this size (within your constraints)."
3.  **Parent Sets Position:** The child doesn't know where it is; the parent decides the `x` and `y` coordinates.

## Structural Widget Standards
- **Flex Boxes (`Row`/`Column`):** Use for linear arrangements. ALWAYS wrap scrollable children in `Expanded` or `Flexible` when inside a flex box.
- **GridView:** Use for 2D arrays of widgets. It is the preferred way to create repeating patterns.
- **Overlays (`Stack`):** Use for Z-axis overlapping. Use `Positioned` to anchor children strictly.
- **Class-Based Only:** **IT IS STRICTLY FORBIDDEN** to use function widgets (e.g., `_buildHeader()`). Every layout section must be an independent class file.

## GridView: Automatic Responsiveness
For layouts where the items are identical but the number of columns changes based on screen width, use `GridView` instead of `LayoutBuilder`.
- **`SliverGridDelegateWithMaxCrossAxisExtent`**: This is the "magic" delegate. By setting a `maxCrossAxisExtent` (e.g., 200.0), Flutter will automatically fit as many columns as possible into the available width.
- **Benefit:** You don't need to manually calculate the column count or use `LayoutBuilder` for basic grid responsivity.

## Adaptive Design (Foldables & Tablets)
- **Smartphones:** Vertical stacking and single/double column grids.
- **Tablets/Foldables:** Multi-column layouts. Use `GridView` with `maxCrossAxisExtent` to automatically transition from 2 columns on a phone to 4+ columns on a tablet.
- **One Class, One File:** Even for grid items, extract the item UI into its own separate widget class.

## The "Deconstruction" Workflow
- [ ] **Step 1: Visual Slice.** Break UI into Rows, Columns, Grids, and Stacks.
- [ ] **Step 2: Scoping.** Determine if a piece is Global (`core/widgets/`) or Feature-Specific (`features/[name]/widgets/`).
- [ ] **Step 3: Extract.** Create separate files for major sections. No private local classes.
- [ ] **Step 4: Implementation.** Use `GridView.builder` for performance when dealing with many items.

## Examples

### 1. Automatic Responsive Grid (Smartphone to Tablet)
Using `maxCrossAxisExtent` to handle multiple screen sizes without a `LayoutBuilder`.

```dart
// lib/features/product/widgets/product_grid_widget.dart
class ProductGridWidget extends StatelessWidget {
  final List<ProductModel> products;
  const ProductGridWidget({super.key, required this.products});

  @override
  Widget build(BuildContext context) {
    return GridView.builder(
      padding: const EdgeInsets.all(16),
      // Automatically calculates column count based on width
      gridDelegate: const SliverGridDelegateWithMaxCrossAxisExtent(
        maxCrossAxisExtent: 200, // Each item will be at most 200px wide
        mainAxisSpacing: 16,
        crossAxisSpacing: 16,
        childAspectRatio: 0.75,
      ),
      itemCount: products.length,
      itemBuilder: (context, index) {
        // Extracted widget class (Mandatory)
        return ProductItemCardWidget(product: products[index]);
      },
    );
  }
}
```

### 2. Traditional Adaptive Pivot (LayoutBuilder)
Use this when the actual **structure** (not just the grid count) changes.

```dart
LayoutBuilder(
  builder: (context, constraints) {
    if (constraints.maxWidth > 600) {
      return const TabletLayoutWidget(); // Side-by-side
    }
    return const MobileLayoutWidget(); // Stacked
  },
)
```
```