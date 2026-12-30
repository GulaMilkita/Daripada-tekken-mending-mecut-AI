import 'package:flutter/material.dart';
import 'features/wonder/wonder_home_page.dart';

const kWonderApiUrl = String.fromEnvironment(
  'WONDER_API_URL',
  defaultValue: 'http://127.0.0.1:8000',
);

void main() {
  runApp(const WonderApp());
}

class WonderApp extends StatelessWidget {
  const WonderApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      debugShowCheckedModeBanner: false,
      title: 'WONDER',
      theme: ThemeData.dark().copyWith(
        scaffoldBackgroundColor: const Color(0xFF06090D),
        colorScheme: const ColorScheme.dark(
          primary: Color(0xFF37D0FF),
        ),
      ),
      home: const WonderHomePage(baseUrl: kWonderApiUrl),
    );
  }
}