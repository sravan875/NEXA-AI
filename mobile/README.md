# Mobile application setup

The Flutter and Dart SDKs were unavailable when NEXA-01 was initialized, so no
Flutter project has been generated and no mobile build is claimed.

## Initialize the Flutter project

1. Install the stable Flutter SDK using the
   [official Flutter installation guide](https://docs.flutter.dev/get-started/install)
   and add its `bin` directory to `PATH`.
2. Open a new terminal and verify the SDKs:

   ```powershell
   flutter --version
   dart --version
   flutter doctor
   ```

3. From the repository root, create the application:

   ```powershell
   flutter create --project-name nexa_ai mobile/flutter_app
   cd mobile/flutter_app
   flutter pub add flutter_riverpod dio go_router
   ```

4. Build the planned application layers and Material 3 shell in a separate
   mobile-foundation feature. Do not add authentication or assistant business
   functionality as part of NEXA-01.
5. Verify the project with:

   ```powershell
   dart format --set-exit-if-changed .
   flutter analyze
   flutter test
   flutter build apk --debug
   ```

The Android build additionally requires the Android toolchain reported by
`flutter doctor`.
