plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
    id("org.jetbrains.kotlin.plugin.compose")
}
android {
    namespace = "pl.mojealterego.chatplus.gamebuilder"
    compileSdk = 35
    buildToolsVersion = "35.0.0"
    defaultConfig {
        applicationId = "pl.mojealterego.chatplus.gamebuilder"
        minSdk = 26
        targetSdk = 35
        versionCode = 1
        versionName = "0.1.0-mvp"
        // 16 KB page size (Google Play od 1.02.2027): tylko 64-bit ABI,
        // biblioteki natywne (llama.cpp/Godot w kolejnych punktach)
        // musza miec wyrownanie segmentow ELF >= 16384 B; sprawdza to
        // ci/check_16kb.py w workflow.
        ndk { abiFilters += listOf("arm64-v8a", "x86_64") }
    }
    buildTypes {
        release {
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
        }
    }
    packaging { jniLibs { useLegacyPackaging = false } }
    buildFeatures { compose = true }
    // Warstwa natywna llama.cpp JNI (rdzen czatu) jest opt-in:
    // wymaga NDK + CMake i checkoutu llama.cpp na commicie f7b4d5d.
    // Bez wlasciwosci build dziala jak dotad (czat na mocku).
    //   ./gradlew :app:assembleDebug -Pchatplus.native=true \
    //       -Pchatplus.llamaDir=/sciezka/do/llama.cpp
    if (providers.gradleProperty("chatplus.native").orNull == "true") {
        externalNativeBuild {
            cmake {
                path = file("src/main/cpp/CMakeLists.txt")
                version = "3.22.1"
            }
        }
        defaultConfig {
            externalNativeBuild {
                cmake {
                    val llamaDir = providers.gradleProperty("chatplus.llamaDir").orNull
                    if (llamaDir != null) arguments += "-DLLAMA_CPP_DIR=$llamaDir"
                    cppFlags += "-std=c++17"
                }
            }
        }
    }
    compileOptions { sourceCompatibility = JavaVersion.VERSION_17; targetCompatibility = JavaVersion.VERSION_17 }
    kotlinOptions { jvmTarget = "17" }
}
dependencies {
    implementation(platform("androidx.compose:compose-bom:2024.12.01"))
    implementation("androidx.activity:activity-compose:1.10.0")
    implementation("androidx.compose.ui:ui")
    implementation("androidx.compose.material3:material3")
    // Wersje jak w buildzie Gra-dla-par (rozstrzygaja transitive Compose)
    implementation("androidx.lifecycle:lifecycle-runtime-compose:2.8.7")
    implementation("org.jetbrains.kotlinx:kotlinx-coroutines-android:1.9.0")
    // Trwaly zapis ustawien i sesji czatu (PersistentStore.kt)
    implementation("androidx.datastore:datastore-preferences:1.1.1")
}
