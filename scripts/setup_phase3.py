from pathlib import Path

project = Path('/home/ubuntu/campus-achados')

files = {
    'lib/validation/forms.ts': '''import { z } from "zod";

export const loginSchema = z.object({
  email: z.string().email("Digite um e-mail válido."),
  password: z.string().min(6, "A senha deve ter pelo menos 6 caracteres."),
});

export const itemSchema = z.object({
  title: z.string().min(3, "Informe um nome para o item."),
  category: z.string().min(1, "Escolha uma categoria."),
  location: z.string().min(3, "Informe o local onde o item foi encontrado."),
  description: z.string().min(10, "Descreva melhor o item."),
  contact: z.string().min(8, "Informe um contato válido."),
  date: z.string().min(3, "Informe a data do achado."),
});

export type LoginFormValues = z.infer<typeof loginSchema>;
export type ItemFormValues = z.infer<typeof itemSchema>;
''',
    'app/login.tsx': '''import { useState } from "react";
import { KeyboardAvoidingView, Platform, ScrollView, Text, View } from "react-native";
import { router } from "expo-router";

import { PrimaryButton } from "@/components/primary-button";
import { TextField } from "@/components/text-field";
import { ScreenContainer } from "@/components/screen-container";
import { useSession } from "@/providers/session-provider";
import { loginSchema } from "@/lib/validation/forms";

export default function LoginScreen() {
  const { login } = useSession();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [errors, setErrors] = useState<{ email?: string; password?: string }>({});
  const [submitting, setSubmitting] = useState(false);

  async function handleLogin() {
    const result = loginSchema.safeParse({ email, password });

    if (!result.success) {
      const fieldErrors = result.error.flatten().fieldErrors;
      setErrors({
        email: fieldErrors.email?.[0],
        password: fieldErrors.password?.[0],
      });
      return;
    }

    setErrors({});
    setSubmitting(true);

    const name = result.data.email
      .split("@")[0]
      .replace(/[._-]/g, " ")
      .replace(/\b\w/g, (char) => char.toUpperCase());

    await login({ name, email: result.data.email });
    router.replace("/(tabs)");
    setSubmitting(false);
  }

  return (
    <ScreenContainer className="bg-background px-6">
      <KeyboardAvoidingView behavior={Platform.OS === "ios" ? "padding" : undefined} className="flex-1">
        <ScrollView showsVerticalScrollIndicator={false} keyboardShouldPersistTaps="handled" className="flex-1">
          <View className="flex-1 justify-center py-10">
            <View className="mb-10 gap-4">
              <View className="h-16 w-16 items-center justify-center rounded-3xl bg-primary/10">
                <Text className="text-2xl font-bold text-primary">CA</Text>
              </View>
              <View className="gap-2">
                <Text className="text-4xl font-bold text-foreground">Campus Achados</Text>
                <Text className="text-base leading-6 text-muted">
                  Entre para consultar objetos perdidos, registrar novos achados e acompanhar os itens do campus.
                </Text>
              </View>
            </View>

            <View className="rounded-3xl border border-border bg-surface p-5">
              <Text className="mb-5 text-lg font-semibold text-foreground">Acessar conta</Text>
              <View className="gap-4">
                <TextField
                  label="E-mail"
                  value={email}
                  onChangeText={setEmail}
                  keyboardType="email-address"
                  autoCapitalize="none"
                  placeholder="voce@faculdade.edu"
                  error={errors.email}
                />
                <TextField
                  label="Senha"
                  value={password}
                  onChangeText={setPassword}
                  secureTextEntry
                  placeholder="Mínimo de 6 caracteres"
                  error={errors.password}
                />
                <PrimaryButton title={submitting ? "Entrando..." : "Entrar"} onPress={handleLogin} />
              </View>
            </View>

            <View className="mt-6 rounded-2xl bg-[#DBEAFE] p-4">
              <Text className="text-sm leading-6 text-foreground">
                Use qualquer e-mail válido e uma senha com pelo menos 6 caracteres para demonstrar o fluxo de autenticação local na apresentação.
              </Text>
            </View>
          </View>
        </ScrollView>
      </KeyboardAvoidingView>
    </ScreenContainer>
  );
}
''',
    'app/(tabs)/create.tsx': '''import { useRef, useState } from "react";
import { Alert, Image, ScrollView, StyleSheet, Text, TouchableOpacity, View } from "react-native";
import { CameraView, useCameraPermissions } from "expo-camera";
import * as Location from "expo-location";

import { PrimaryButton } from "@/components/primary-button";
import { ScreenContainer } from "@/components/screen-container";
import { TextField } from "@/components/text-field";
import { categories } from "@/data/mock-items";
import { itemSchema } from "@/lib/validation/forms";

type Coordinates = {
  latitude: number;
  longitude: number;
};

const styles = StyleSheet.create({
  camera: {
    flex: 1,
  },
});

export default function CreateScreen() {
  const cameraRef = useRef<CameraView | null>(null);
  const [cameraPermission, requestCameraPermission] = useCameraPermissions();
  const [showCamera, setShowCamera] = useState(false);
  const [capturedPhoto, setCapturedPhoto] = useState<string | null>(null);
  const [coordinates, setCoordinates] = useState<Coordinates | null>(null);
  const [loadingLocation, setLoadingLocation] = useState(false);
  const [form, setForm] = useState({
    title: "",
    category: "",
    location: "",
    description: "",
    contact: "",
    date: "",
  });
  const [errors, setErrors] = useState<Partial<Record<keyof typeof form, string>>>({});

  function updateField(field: keyof typeof form, value: string) {
    setForm((current) => ({ ...current, [field]: value }));
  }

  async function handleOpenCamera() {
    if (!cameraPermission?.granted) {
      const result = await requestCameraPermission();
      if (!result.granted) {
        Alert.alert("Permissão necessária", "Autorize a câmera para registrar a foto do item.");
        return;
      }
    }

    setShowCamera((current) => !current);
  }

  async function handleTakePicture() {
    try {
      const photo = await cameraRef.current?.takePictureAsync({ quality: 0.7, base64: false });
      if (photo?.uri) {
        setCapturedPhoto(photo.uri);
        setShowCamera(false);
      }
    } catch {
      Alert.alert("Erro ao capturar", "Não foi possível registrar a foto do item.");
    }
  }

  async function handleGetLocation() {
    try {
      setLoadingLocation(true);
      const permission = await Location.requestForegroundPermissionsAsync();

      if (permission.status !== "granted") {
        Alert.alert("Permissão necessária", "Autorize a localização para marcar onde o item foi encontrado.");
        return;
      }

      const currentLocation = await Location.getCurrentPositionAsync({
        accuracy: Location.Accuracy.Balanced,
      });

      const nextCoordinates = {
        latitude: currentLocation.coords.latitude,
        longitude: currentLocation.coords.longitude,
      };

      setCoordinates(nextCoordinates);
      updateField("location", `${nextCoordinates.latitude.toFixed(4)}, ${nextCoordinates.longitude.toFixed(4)}`);
    } catch {
      Alert.alert("Erro de localização", "Não foi possível obter a localização atual do dispositivo.");
    } finally {
      setLoadingLocation(false);
    }
  }

  function handleSubmit() {
    const result = itemSchema.safeParse(form);

    if (!result.success) {
      const fieldErrors = result.error.flatten().fieldErrors;
      setErrors({
        title: fieldErrors.title?.[0],
        category: fieldErrors.category?.[0],
        location: fieldErrors.location?.[0],
        description: fieldErrors.description?.[0],
        contact: fieldErrors.contact?.[0],
        date: fieldErrors.date?.[0],
      });
      return;
    }

    setErrors({});
    Alert.alert(
      "Cadastro realizado",
      capturedPhoto || coordinates
        ? "O item foi registrado com foto e recursos nativos para demonstração."
        : "O item foi registrado localmente para demonstração.",
    );
    setForm({ title: "", category: "", location: "", description: "", contact: "", date: "" });
    setCapturedPhoto(null);
    setCoordinates(null);
    setShowCamera(false);
  }

  return (
    <ScreenContainer className="px-5 pt-4">
      <ScrollView showsVerticalScrollIndicator={false} className="flex-1">
        <View className="gap-5 pb-10">
          <View className="gap-2">
            <Text className="text-3xl font-bold text-foreground">Cadastrar item</Text>
            <Text className="text-base leading-6 text-muted">
              Registre um objeto encontrado com informações claras para facilitar a devolução.
            </Text>
          </View>

          <View className="rounded-3xl border border-border bg-surface p-5">
            <View className="gap-4">
              <TextField label="Nome do item" value={form.title} onChangeText={(value) => updateField("title", value)} placeholder="Ex.: Carteira preta" error={errors.title} />
              <View>
                <Text className="mb-2 text-sm font-medium text-foreground">Categoria</Text>
                <View className="flex-row flex-wrap gap-2">
                  {categories.filter((item) => item !== "Todos").map((category) => {
                    const active = form.category === category;
                    return (
                      <TouchableOpacity
                        key={category}
                        onPress={() => updateField("category", category)}
                        className={active ? "rounded-full bg-primary px-4 py-2" : "rounded-full bg-[#DBEAFE] px-4 py-2"}
                      >
                        <Text className={active ? "text-sm font-semibold text-white" : "text-sm font-semibold text-primary"}>{category}</Text>
                      </TouchableOpacity>
                    );
                  })}
                </View>
                {errors.category ? <Text className="mt-2 text-sm text-error">{errors.category}</Text> : null}
              </View>
              <TextField label="Local encontrado" value={form.location} onChangeText={(value) => updateField("location", value)} placeholder="Ex.: Biblioteca, mesa 12" error={errors.location} />
              <TextField label="Data" value={form.date} onChangeText={(value) => updateField("date", value)} placeholder="Ex.: 14/04/2026" error={errors.date} />
              <TextField label="Descrição" value={form.description} onChangeText={(value) => updateField("description", value)} placeholder="Características, cor, marca e observações" error={errors.description} multiline />
              <TextField label="Contato" value={form.contact} onChangeText={(value) => updateField("contact", value)} placeholder="Telefone ou e-mail" error={errors.contact} />
            </View>
          </View>

          <View className="rounded-3xl bg-[#EFF6FF] p-5">
            <Text className="text-base font-semibold text-foreground">Recursos nativos conectados</Text>
            <Text className="mt-2 text-sm leading-6 text-muted">
              Use a câmera para registrar uma foto do item e o GPS para preencher rapidamente a localização atual.
            </Text>
            <View className="mt-4 flex-row gap-3">
              <View className="flex-1">
                <PrimaryButton title={showCamera ? "Fechar câmera" : "Abrir câmera"} onPress={handleOpenCamera} />
              </View>
              <View className="flex-1">
                <PrimaryButton title={loadingLocation ? "Buscando..." : "Usar GPS"} onPress={handleGetLocation} variant="secondary" />
              </View>
            </View>
          </View>

          {showCamera ? (
            <View className="overflow-hidden rounded-3xl border border-border bg-surface">
              <View className="h-72">
                <CameraView ref={cameraRef} style={styles.camera} facing="back" />
              </View>
              <View className="p-4">
                <PrimaryButton title="Capturar foto do item" onPress={handleTakePicture} />
              </View>
            </View>
          ) : null}

          {capturedPhoto ? (
            <View className="rounded-3xl border border-border bg-surface p-4">
              <Text className="mb-3 text-base font-semibold text-foreground">Pré-visualização da foto</Text>
              <Image source={{ uri: capturedPhoto }} className="h-56 w-full rounded-2xl bg-[#DBEAFE]" resizeMode="cover" />
            </View>
          ) : null}

          {coordinates ? (
            <View className="rounded-3xl border border-border bg-surface p-4">
              <Text className="text-base font-semibold text-foreground">Localização capturada</Text>
              <Text className="mt-2 text-sm leading-6 text-muted">
                Latitude {coordinates.latitude.toFixed(5)} | Longitude {coordinates.longitude.toFixed(5)}
              </Text>
            </View>
          ) : null}

          <PrimaryButton title="Salvar cadastro" onPress={handleSubmit} />
        </View>
      </ScrollView>
    </ScreenContainer>
  );
}
''',
    'app.config.ts': '''import "./scripts/load-env.js";
import type { ExpoConfig } from "expo/config";

const bundleId = "{{bundle_id}}";
const timestamp = bundleId.split(".").pop()?.replace(/^t/, "") ?? "";
const schemeFromBundleId = `manus${timestamp}`;

const env = {
  appName: "Campus Achados",
  appSlug: "{{project_name}}",
  logoUrl: "",
  scheme: schemeFromBundleId,
  iosBundleId: bundleId,
  androidPackage: bundleId,
};

const config: ExpoConfig = {
  name: env.appName,
  slug: env.appSlug,
  version: "1.0.0",
  orientation: "portrait",
  icon: "./assets/images/icon.png",
  scheme: env.scheme,
  userInterfaceStyle: "automatic",
  newArchEnabled: true,
  ios: {
    supportsTablet: true,
    bundleIdentifier: env.iosBundleId,
  },
  android: {
    adaptiveIcon: {
      backgroundColor: "#DBEAFE",
      foregroundImage: "./assets/images/android-icon-foreground.png",
      backgroundImage: "./assets/images/android-icon-background.png",
      monochromeImage: "./assets/images/android-icon-monochrome.png",
    },
    edgeToEdgeEnabled: true,
    predictiveBackGestureEnabled: false,
    package: env.androidPackage,
    permissions: ["POST_NOTIFICATIONS"],
    intentFilters: [
      {
        action: "VIEW",
        autoVerify: true,
        data: [
          {
            scheme: env.scheme,
            host: "*",
          },
        ],
        category: ["BROWSABLE", "DEFAULT"],
      },
    ],
  },
  web: {
    bundler: "metro",
    output: "static",
    favicon: "./assets/images/favicon.png",
  },
  plugins: [
    "expo-router",
    [
      "expo-camera",
      {
        cameraPermission: "Permita que o aplicativo use a câmera para registrar itens encontrados.",
        microphonePermission: "Permita que o aplicativo use o microfone ao gravar pela câmera.",
        recordAudioAndroid: true,
      },
    ],
    [
      "expo-location",
      {
        locationWhenInUsePermission: "Permita que o aplicativo use sua localização para registrar onde o item foi encontrado.",
      },
    ],
    [
      "expo-audio",
      {
        microphonePermission: "Allow $(PRODUCT_NAME) to access your microphone.",
      },
    ],
    [
      "expo-video",
      {
        supportsBackgroundPlayback: true,
        supportsPictureInPicture: true,
      },
    ],
    [
      "expo-splash-screen",
      {
        image: "./assets/images/splash-icon.png",
        imageWidth: 200,
        resizeMode: "contain",
        backgroundColor: "#F7F8FC",
        dark: {
          backgroundColor: "#0F172A",
        },
      },
    ],
    [
      "expo-build-properties",
      {
        android: {
          buildArchs: ["armeabi-v7a", "arm64-v8a"],
        },
      },
    ],
  ],
  experiments: {
    typedRoutes: true,
    reactCompiler: true,
  },
  extra: {
    appName: env.appName,
    appSlug: env.appSlug,
    logoUrl: env.logoUrl,
  },
};

export default config;
''',
    'tests/forms.validation.test.ts': '''import { describe, expect, it } from "vitest";

import { itemSchema, loginSchema } from "@/lib/validation/forms";

describe("loginSchema", () => {
  it("aceita credenciais válidas", () => {
    const result = loginSchema.safeParse({
      email: "aluno@faculdade.edu",
      password: "123456",
    });

    expect(result.success).toBe(true);
  });

  it("rejeita e-mail inválido", () => {
    const result = loginSchema.safeParse({
      email: "aluno-sem-email",
      password: "123456",
    });

    expect(result.success).toBe(false);
  });
});

describe("itemSchema", () => {
  it("aceita um cadastro completo", () => {
    const result = itemSchema.safeParse({
      title: "Carteira preta",
      category: "Documentos",
      location: "Biblioteca",
      description: "Carteira encontrada próxima à saída principal.",
      contact: "(81) 99999-9999",
      date: "14/04/2026",
    });

    expect(result.success).toBe(true);
  });

  it("rejeita descrição curta", () => {
    const result = itemSchema.safeParse({
      title: "Item",
      category: "Outros",
      location: "Bloco A",
      description: "Pouco",
      contact: "12345678",
      date: "14/04/2026",
    });

    expect(result.success).toBe(false);
  });
});
''',
}

for relative_path, content in files.items():
    destination = project / relative_path
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(content + "\n", encoding='utf-8')

print(f'Arquivos atualizados: {len(files)}')
