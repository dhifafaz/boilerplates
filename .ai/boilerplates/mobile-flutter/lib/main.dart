import 'package:boilerplate_mobile/core/api-client/api_client.dart';
import 'package:boilerplate_mobile/core/constant.dart';
import 'package:boilerplate_mobile/core/localization/view-models/localization_view_model.dart';
import 'package:boilerplate_mobile/core/localization/widgets/localization_wrapper_widget.dart';
import 'package:boilerplate_mobile/core/routes/routing_generator.dart';
import 'package:boilerplate_mobile/core/themes/themes.dart';
import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:provider/provider.dart';

/// Application entry point.
///
/// Sets up global dependencies through `Provider`, then runs the application
/// with `MaterialApp.router` and the created theme / routing configuration.
void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await EasyLocalization.ensureInitialized();
  runApp(LocalizationWrapperWidget(child: const MyApp()));
}

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MultiProvider(
      providers: [
        Provider(
          create: (context) => ApiClient(baseUrl: baseUrlENV),
          lazy: true,
        ),
        ChangeNotifierProvider(
          create: (context) => LocalizationViewModel(),
          lazy: true,
        ),
      ],
      builder: (context, _) {
        return MaterialApp.router(
          localizationsDelegates: context.localizationDelegates,
          supportedLocales: context.supportedLocales,
          locale: context.locale,
          title: 'Example Todo App',
          theme: ThemeConfig().setTheme(
            brightness: Brightness.light,
            primary: Color.fromARGB(255, 113, 14, 233),
            secondary: Color.fromARGB(255, 233, 14, 14),
            tertiary: Color.fromARGB(255, 14, 233, 126),
            textTheme: GoogleFonts.lexendTextTheme(
              Typography.material2021().englishLike.merge(
                Typography.material2021().black,
              ),
            ),
          ),
          darkTheme: ThemeConfig().setTheme(
            brightness: Brightness.dark,
            primary: Color.fromARGB(255, 113, 14, 233),
            secondary: Color.fromARGB(255, 233, 14, 14),
            tertiary: Color.fromARGB(255, 14, 58, 233),
            textTheme: GoogleFonts.lexendTextTheme(
              Typography.material2021().englishLike.merge(
                Typography.material2021().white,
              ),
            ),
          ),
          debugShowCheckedModeBanner: false,

          routerConfig: RouteGenerator.router,
        );
      },
    );
  }
}
