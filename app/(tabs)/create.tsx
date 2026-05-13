import { Alert, Image, ScrollView, StyleSheet, Text, TouchableOpacity, View } from "react-native";
import { router } from "expo-router";
import { useRef, useState } from "react";
import { CameraView, useCameraPermissions } from "expo-camera";
import * as Location from "expo-location";

import { PrimaryButton } from "@/components/primary-button";
import { ScreenContainer } from "@/components/screen-container";
import { TextField } from "@/components/text-field";
import { categories } from "@/data/mock-items";
import { itemSchema } from "@/lib/validation/forms";
import { useItems } from "@/providers/items-provider";
import { useSession } from "@/providers/session-provider";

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
  const { addItem } = useItems();
  const { user } = useSession();
  const [cameraPermission, requestCameraPermission] = useCameraPermissions();
  const [showCamera, setShowCamera] = useState(false);
  const [capturedPhoto, setCapturedPhoto] = useState<string | null>(null);
  const [coordinates, setCoordinates] = useState<Coordinates | null>(null);
  const [loadingLocation, setLoadingLocation] = useState(false);
  const [submitting, setSubmitting] = useState(false);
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

  async function handleSubmit() {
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

    if (!user) {
      Alert.alert("Sessão expirada", "Entre novamente antes de cadastrar um item no Supabase.");
      router.replace("/login");
      return;
    }

    try {
      setSubmitting(true);
      setErrors({});
      const storedItem = await addItem(result.data, user.name);
      Alert.alert(
        "Cadastro realizado",
        capturedPhoto || coordinates
          ? "O item foi salvo no Supabase. Foto e GPS foram usados na demonstração do fluxo mobile, e o registro textual já está sincronizado no back-end."
          : "O item foi salvo e sincronizado com o Supabase.",
        [
          {
            text: "Ver item",
            onPress: () => router.replace({ pathname: "/item/[id]", params: { id: storedItem.id } } as never),
          },
          {
            text: "Continuar",
            style: "cancel",
          },
        ],
      );
      setForm({ title: "", category: "", location: "", description: "", contact: "", date: "" });
      setCapturedPhoto(null);
      setCoordinates(null);
      setShowCamera(false);
    } catch (error) {
      Alert.alert("Erro ao salvar", error instanceof Error ? error.message : "Não foi possível salvar o item no Supabase.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <ScreenContainer className="px-5 pt-4">
      <ScrollView showsVerticalScrollIndicator={false} className="flex-1">
        <View className="gap-5 pb-10">
          <View className="gap-2">
            <Text className="text-3xl font-bold text-foreground">Cadastrar item</Text>
            <Text className="text-base leading-6 text-muted">
              Registre um objeto encontrado com informações claras para facilitar a devolução e sincronizar o cadastro com o Supabase.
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
              Use a câmera para registrar uma foto do item e o GPS para preencher rapidamente a localização atual antes de enviar o cadastro ao Supabase.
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

          <PrimaryButton title={submitting ? "Salvando..." : "Salvar cadastro no Supabase"} onPress={handleSubmit} />
        </View>
      </ScrollView>
    </ScreenContainer>
  );
}
