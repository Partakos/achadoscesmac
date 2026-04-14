from pathlib import Path

project = Path('/home/ubuntu/campus-achados')

files = {
    'types/item.ts': '''export type LostItem = {
  id: string;
  title: string;
  category: string;
  location: string;
  date: string;
  description: string;
  contact: string;
  status: string;
  reportedBy: string;
  accentColor: string;
};
''',
    'data/mock-items.ts': '''import type { LostItem } from "@/types/item";

export const categories = ["Todos", "Documentos", "Eletrônicos", "Acessórios", "Materiais", "Outros"];

export const mockItems: LostItem[] = [
  {
    id: "1",
    title: "Carteira preta",
    category: "Documentos",
    location: "Biblioteca - Mesa 12",
    date: "14/04/2026",
    description: "Carteira de couro preta com documentos universitários e alguns cartões bancários.",
    contact: "achados@campus.edu",
    status: "Aguardando devolução",
    reportedBy: "Marina Lopes",
    accentColor: "#2563EB",
  },
  {
    id: "2",
    title: "Fone Bluetooth",
    category: "Eletrônicos",
    location: "Bloco B - Laboratório 03",
    date: "13/04/2026",
    description: "Fone sem fio branco encontrado próximo ao computador da bancada central.",
    contact: "blocoB@campus.edu",
    status: "Aguardando devolução",
    reportedBy: "Lucas Silva",
    accentColor: "#7C3AED",
  },
  {
    id: "3",
    title: "Caderno espiral azul",
    category: "Materiais",
    location: "Cantina",
    date: "12/04/2026",
    description: "Caderno universitário azul com anotações de cálculo e etiqueta no verso.",
    contact: "cantina@campus.edu",
    status: "Em triagem",
    reportedBy: "João Pedro",
    accentColor: "#0F766E",
  },
  {
    id: "4",
    title: "Chaveiro com 3 chaves",
    category: "Acessórios",
    location: "Estacionamento sul",
    date: "11/04/2026",
    description: "Chaveiro metálico com chave de carro e duas chaves menores sem identificação.",
    contact: "portaria@campus.edu",
    status: "Devolvido",
    reportedBy: "Ana Beatriz",
    accentColor: "#EA580C",
  },
];
''',
    'lib/items.ts': '''import type { ItemFormValues } from "@/lib/validation/forms";
import type { LostItem } from "@/types/item";

const ACCENT_COLORS = ["#2563EB", "#7C3AED", "#0F766E", "#EA580C", "#DB2777", "#0891B2"];

export function buildStoredItem(values: ItemFormValues, reportedBy: string): LostItem {
  const numericSeed = Date.now();
  const colorIndex = numericSeed % ACCENT_COLORS.length;

  return {
    id: String(numericSeed),
    title: values.title.trim(),
    category: values.category.trim(),
    location: values.location.trim(),
    date: values.date.trim(),
    description: values.description.trim(),
    contact: values.contact.trim(),
    status: "Aguardando devolução",
    reportedBy,
    accentColor: ACCENT_COLORS[colorIndex],
  };
}

export function getTopCategory(items: LostItem[]) {
  if (!items.length) {
    return "Sem dados";
  }

  const counts = items.reduce<Record<string, number>>((accumulator, item) => {
    accumulator[item.category] = (accumulator[item.category] ?? 0) + 1;
    return accumulator;
  }, {});

  return Object.entries(counts).sort((left, right) => right[1] - left[1])[0]?.[0] ?? "Sem dados";
}

export function getTopLocation(items: LostItem[]) {
  if (!items.length) {
    return "Sem dados";
  }

  const counts = items.reduce<Record<string, number>>((accumulator, item) => {
    const baseLocation = item.location.split("-")[0]?.trim() || item.location.trim();
    accumulator[baseLocation] = (accumulator[baseLocation] ?? 0) + 1;
    return accumulator;
  }, {});

  return Object.entries(counts).sort((left, right) => right[1] - left[1])[0]?.[0] ?? "Sem dados";
}
''',
    'providers/items-provider.tsx': '''import AsyncStorage from "@react-native-async-storage/async-storage";
import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from "react";

import { mockItems } from "@/data/mock-items";
import { buildStoredItem } from "@/lib/items";
import type { ItemFormValues } from "@/lib/validation/forms";
import type { LostItem } from "@/types/item";

type ItemsContextValue = {
  items: LostItem[];
  isLoading: boolean;
  addItem: (values: ItemFormValues, reportedBy: string) => Promise<LostItem>;
  findItemById: (id: string) => LostItem | undefined;
};

const STORAGE_KEY = "campus-achados:items";
const ItemsContext = createContext<ItemsContextValue | undefined>(undefined);

export function ItemsProvider({ children }: { children: ReactNode }) {
  const [items, setItems] = useState<LostItem[]>(mockItems);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    async function loadItems() {
      try {
        const storedValue = await AsyncStorage.getItem(STORAGE_KEY);
        if (storedValue) {
          const parsed = JSON.parse(storedValue) as LostItem[];
          if (parsed.length) {
            setItems(parsed);
          }
        }
      } finally {
        setIsLoading(false);
      }
    }

    loadItems();
  }, []);

  async function persist(nextItems: LostItem[]) {
    setItems(nextItems);
    await AsyncStorage.setItem(STORAGE_KEY, JSON.stringify(nextItems));
  }

  async function addItem(values: ItemFormValues, reportedBy: string) {
    const nextItem = buildStoredItem(values, reportedBy);
    const nextItems = [nextItem, ...items];
    await persist(nextItems);
    return nextItem;
  }

  function findItemById(id: string) {
    return items.find((item) => item.id === id);
  }

  const value = useMemo(
    () => ({
      items,
      isLoading,
      addItem,
      findItemById,
    }),
    [items, isLoading],
  );

  return <ItemsContext.Provider value={value}>{children}</ItemsContext.Provider>;
}

export function useItems() {
  const context = useContext(ItemsContext);

  if (!context) {
    throw new Error("useItems deve ser usado dentro de ItemsProvider.");
  }

  return context;
}
''',
    'app/_layout.tsx': '''import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { Stack } from "expo-router";
import { StatusBar } from "expo-status-bar";
import { useCallback, useEffect, useMemo, useState } from "react";
import { Platform } from "react-native";
import { GestureHandlerRootView } from "react-native-gesture-handler";
import "react-native-reanimated";
import {
  SafeAreaFrameContext,
  SafeAreaInsetsContext,
  SafeAreaProvider,
  initialWindowMetrics,
} from "react-native-safe-area-context";
import type { EdgeInsets, Metrics, Rect } from "react-native-safe-area-context";

import "@/lib/_core/nativewind-pressable";
import { initManusRuntime, subscribeSafeAreaInsets } from "@/lib/_core/manus-runtime";
import { ThemeProvider } from "@/lib/theme-provider";
import { createTRPCClient, trpc } from "@/lib/trpc";
import { ItemsProvider } from "@/providers/items-provider";
import { SessionProvider } from "@/providers/session-provider";

const DEFAULT_WEB_INSETS: EdgeInsets = { top: 0, right: 0, bottom: 0, left: 0 };
const DEFAULT_WEB_FRAME: Rect = { x: 0, y: 0, width: 0, height: 0 };

export default function RootLayout() {
  const initialInsets = initialWindowMetrics?.insets ?? DEFAULT_WEB_INSETS;
  const initialFrame = initialWindowMetrics?.frame ?? DEFAULT_WEB_FRAME;

  const [insets, setInsets] = useState<EdgeInsets>(initialInsets);
  const [frame, setFrame] = useState<Rect>(initialFrame);

  useEffect(() => {
    initManusRuntime();
  }, []);

  const handleSafeAreaUpdate = useCallback((metrics: Metrics) => {
    setInsets(metrics.insets);
    setFrame(metrics.frame);
  }, []);

  useEffect(() => {
    if (Platform.OS !== "web") return;
    const unsubscribe = subscribeSafeAreaInsets(handleSafeAreaUpdate);
    return () => unsubscribe();
  }, [handleSafeAreaUpdate]);

  const [queryClient] = useState(
    () =>
      new QueryClient({
        defaultOptions: {
          queries: {
            refetchOnWindowFocus: false,
            retry: 1,
          },
        },
      }),
  );
  const [trpcClient] = useState(() => createTRPCClient());

  const providerInitialMetrics = useMemo(() => {
    const metrics = initialWindowMetrics ?? { insets: initialInsets, frame: initialFrame };
    return {
      ...metrics,
      insets: {
        ...metrics.insets,
        top: Math.max(metrics.insets.top, 16),
        bottom: Math.max(metrics.insets.bottom, 12),
      },
    };
  }, [initialInsets, initialFrame]);

  const content = (
    <GestureHandlerRootView style={{ flex: 1 }}>
      <trpc.Provider client={trpcClient} queryClient={queryClient}>
        <QueryClientProvider client={queryClient}>
          <SessionProvider>
            <ItemsProvider>
              <Stack screenOptions={{ headerShown: false }}>
                <Stack.Screen name="index" />
                <Stack.Screen name="login" />
                <Stack.Screen name="(tabs)" />
                <Stack.Screen name="item/[id]" />
                <Stack.Screen name="oauth/callback" />
              </Stack>
              <StatusBar style="dark" />
            </ItemsProvider>
          </SessionProvider>
        </QueryClientProvider>
      </trpc.Provider>
    </GestureHandlerRootView>
  );

  const shouldOverrideSafeArea = Platform.OS === "web";

  if (shouldOverrideSafeArea) {
    return (
      <ThemeProvider>
        <SafeAreaProvider initialMetrics={providerInitialMetrics}>
          <SafeAreaFrameContext.Provider value={frame}>
            <SafeAreaInsetsContext.Provider value={insets}>{content}</SafeAreaInsetsContext.Provider>
          </SafeAreaFrameContext.Provider>
        </SafeAreaProvider>
      </ThemeProvider>
    );
  }

  return (
    <ThemeProvider>
      <SafeAreaProvider initialMetrics={providerInitialMetrics}>{content}</SafeAreaProvider>
    </ThemeProvider>
  );
}
''',
    'app/(tabs)/index.tsx': '''import { router } from "expo-router";
import { ScrollView, Text, View } from "react-native";

import { ItemCard } from "@/components/item-card";
import { PrimaryButton } from "@/components/primary-button";
import { ScreenContainer } from "@/components/screen-container";
import { getTopCategory, getTopLocation } from "@/lib/items";
import { useItems } from "@/providers/items-provider";
import { useSession } from "@/providers/session-provider";

export default function HomeScreen() {
  const { user } = useSession();
  const { items } = useItems();
  const recentItems = items.slice(0, 3);
  const waitingItems = items.filter((item) => item.status === "Aguardando devolução").length;
  const returnedItems = items.filter((item) => item.status === "Devolvido").length;

  return (
    <ScreenContainer className="px-5 pt-4">
      <ScrollView showsVerticalScrollIndicator={false} className="flex-1">
        <View className="gap-6 pb-10">
          <View className="gap-2">
            <Text className="text-sm font-medium uppercase tracking-[1px] text-primary">Bem-vindo</Text>
            <Text className="text-3xl font-bold text-foreground">Olá, {user?.name ?? "Visitante"}</Text>
            <Text className="text-base leading-6 text-muted">
              Consulte objetos encontrados, cadastre novos itens e acompanhe os últimos registros feitos no campus.
            </Text>
          </View>

          <View className="rounded-[28px] bg-primary p-5">
            <Text className="text-sm font-medium text-white/80">Resumo de hoje</Text>
            <Text className="mt-2 text-4xl font-bold text-white">{items.length} itens</Text>
            <Text className="mt-2 text-sm leading-6 text-white/80">
              {waitingItems} aguardando contato e {returnedItems} já devolvidos.
            </Text>
            <View className="mt-5 flex-row gap-3">
              <View className="flex-1 rounded-2xl bg-white/15 p-4">
                <Text className="text-xs uppercase tracking-[1px] text-white/80">Mais comum</Text>
                <Text className="mt-2 text-lg font-semibold text-white">{getTopCategory(items)}</Text>
              </View>
              <View className="flex-1 rounded-2xl bg-white/15 p-4">
                <Text className="text-xs uppercase tracking-[1px] text-white/80">Ponto crítico</Text>
                <Text className="mt-2 text-lg font-semibold text-white">{getTopLocation(items)}</Text>
              </View>
            </View>
          </View>

          <View className="flex-row gap-3">
            <View className="flex-1">
              <PrimaryButton title="Ver itens" onPress={() => router.push("/items" as never)} />
            </View>
            <View className="flex-1">
              <PrimaryButton title="Novo cadastro" variant="secondary" onPress={() => router.push("/create" as never)} />
            </View>
          </View>

          <View className="gap-4">
            <View className="flex-row items-center justify-between">
              <Text className="text-xl font-semibold text-foreground">Registros recentes</Text>
              <Text className="text-sm font-medium text-primary">Persistidos no dispositivo</Text>
            </View>
            <View className="gap-3">
              {recentItems.map((item) => (
                <ItemCard
                  key={item.id}
                  item={item}
                  compact
                  onPress={() => router.push({ pathname: "/item/[id]", params: { id: item.id } } as never)}
                />
              ))}
            </View>
          </View>
        </View>
      </ScrollView>
    </ScreenContainer>
  );
}
''',
    'app/(tabs)/items.tsx': '''import { useMemo, useState } from "react";
import { FlatList, Text, TextInput, TouchableOpacity, View } from "react-native";
import { router } from "expo-router";

import { ItemCard } from "@/components/item-card";
import { ScreenContainer } from "@/components/screen-container";
import { categories } from "@/data/mock-items";
import { useItems } from "@/providers/items-provider";

export default function ItemsScreen() {
  const { items } = useItems();
  const [query, setQuery] = useState("");
  const [selectedCategory, setSelectedCategory] = useState("Todos");

  const filteredItems = useMemo(() => {
    return items.filter((item) => {
      const matchesQuery =
        item.title.toLowerCase().includes(query.toLowerCase()) ||
        item.location.toLowerCase().includes(query.toLowerCase()) ||
        item.category.toLowerCase().includes(query.toLowerCase());
      const matchesCategory = selectedCategory === "Todos" || item.category === selectedCategory;
      return matchesQuery && matchesCategory;
    });
  }, [items, query, selectedCategory]);

  return (
    <ScreenContainer className="px-5 pt-4">
      <View className="mb-5 gap-2">
        <Text className="text-3xl font-bold text-foreground">Itens encontrados</Text>
        <Text className="text-base leading-6 text-muted">
          Use a busca e os filtros para localizar objetos registrados no campus.
        </Text>
      </View>

      <TextInput
        value={query}
        onChangeText={setQuery}
        placeholder="Buscar por item, local ou categoria"
        placeholderTextColor="#9CA3AF"
        className="mb-4 rounded-2xl border border-border bg-surface px-4 py-4 text-base text-foreground"
      />

      <View className="mb-4 flex-row flex-wrap gap-2">
        {categories.map((category) => {
          const active = selectedCategory === category;
          return (
            <TouchableOpacity
              key={category}
              onPress={() => setSelectedCategory(category)}
              className={active ? "rounded-full bg-primary px-4 py-2" : "rounded-full bg-[#DBEAFE] px-4 py-2"}
            >
              <Text className={active ? "text-sm font-semibold text-white" : "text-sm font-semibold text-primary"}>{category}</Text>
            </TouchableOpacity>
          );
        })}
      </View>

      <FlatList
        data={filteredItems}
        keyExtractor={(item) => item.id}
        showsVerticalScrollIndicator={false}
        contentContainerStyle={{ paddingBottom: 120, gap: 12 }}
        renderItem={({ item }) => (
          <ItemCard item={item} onPress={() => router.push({ pathname: "/item/[id]", params: { id: item.id } } as never)} />
        )}
        ListEmptyComponent={
          <View className="rounded-3xl border border-dashed border-border bg-surface p-6">
            <Text className="text-lg font-semibold text-foreground">Nenhum item encontrado</Text>
            <Text className="mt-2 text-sm leading-6 text-muted">
              Tente ajustar a busca ou escolha outra categoria para localizar um registro.
            </Text>
          </View>
        }
      />
    </ScreenContainer>
  );
}
''',
    'app/item/[id].tsx': '''import { Stack, useLocalSearchParams } from "expo-router";
import { ScrollView, Text, View } from "react-native";

import { ScreenContainer } from "@/components/screen-container";
import { useItems } from "@/providers/items-provider";

export default function ItemDetailScreen() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const { findItemById } = useItems();
  const item = findItemById(id);

  if (!item) {
    return (
      <ScreenContainer className="items-center justify-center px-6">
        <Text className="text-2xl font-bold text-foreground">Item não encontrado</Text>
        <Text className="mt-3 text-center text-base leading-6 text-muted">
          O registro solicitado não está disponível no armazenamento local desta demonstração.
        </Text>
      </ScreenContainer>
    );
  }

  return (
    <>
      <Stack.Screen options={{ headerShown: false }} />
      <ScreenContainer className="px-5 pt-4">
        <ScrollView showsVerticalScrollIndicator={false} className="flex-1">
          <View className="gap-5 pb-10">
            <View className="rounded-[32px] bg-primary p-6">
              <Text className="text-sm uppercase tracking-[1px] text-white/75">{item.category}</Text>
              <Text className="mt-2 text-3xl font-bold text-white">{item.title}</Text>
              <Text className="mt-3 text-sm leading-6 text-white/80">{item.description}</Text>
            </View>

            <View className="rounded-3xl border border-border bg-surface p-5">
              <Text className="text-lg font-semibold text-foreground">Informações do registro</Text>
              <View className="mt-4 gap-4">
                <View>
                  <Text className="text-xs uppercase tracking-[1px] text-muted">Status</Text>
                  <Text className="mt-1 text-base font-semibold text-foreground">{item.status}</Text>
                </View>
                <View>
                  <Text className="text-xs uppercase tracking-[1px] text-muted">Local</Text>
                  <Text className="mt-1 text-base font-semibold text-foreground">{item.location}</Text>
                </View>
                <View>
                  <Text className="text-xs uppercase tracking-[1px] text-muted">Data do achado</Text>
                  <Text className="mt-1 text-base font-semibold text-foreground">{item.date}</Text>
                </View>
                <View>
                  <Text className="text-xs uppercase tracking-[1px] text-muted">Contato</Text>
                  <Text className="mt-1 text-base font-semibold text-foreground">{item.contact}</Text>
                </View>
                <View>
                  <Text className="text-xs uppercase tracking-[1px] text-muted">Registrado por</Text>
                  <Text className="mt-1 text-base font-semibold text-foreground">{item.reportedBy}</Text>
                </View>
              </View>
            </View>
          </View>
        </ScrollView>
      </ScreenContainer>
    </>
  );
}
''',
    'app/(tabs)/create.tsx': '''import { useRef, useState } from "react";
import { Alert, Image, ScrollView, StyleSheet, Text, TouchableOpacity, View } from "react-native";
import { router } from "expo-router";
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

    try {
      setSubmitting(true);
      setErrors({});
      const storedItem = await addItem(result.data, user?.name ?? "Usuário local");
      Alert.alert(
        "Cadastro realizado",
        capturedPhoto || coordinates
          ? "O item foi salvo no dispositivo com foto e recursos nativos para demonstração."
          : "O item foi salvo no armazenamento local do dispositivo.",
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

          <PrimaryButton title={submitting ? "Salvando..." : "Salvar cadastro"} onPress={handleSubmit} />
        </View>
      </ScrollView>
    </ScreenContainer>
  );
}
''',
    'tests/items.persistence.test.ts': '''import { describe, expect, it, vi } from "vitest";

import { buildStoredItem, getTopCategory, getTopLocation } from "../lib/items";

describe("buildStoredItem", () => {
  it("normaliza um novo cadastro para o formato exibido nas telas", () => {
    vi.spyOn(Date, "now").mockReturnValue(1713080000000);

    const item = buildStoredItem(
      {
        title: "  Mochila azul  ",
        category: "Materiais",
        location: "  Biblioteca - mesa 4 ",
        date: "14/04/2026",
        description: "  Mochila com cadernos e estojo.  ",
        contact: "  aluno@faculdade.edu  ",
      },
      "Ana Clara",
    );

    expect(item).toMatchObject({
      id: "1713080000000",
      title: "Mochila azul",
      category: "Materiais",
      location: "Biblioteca - mesa 4",
      date: "14/04/2026",
      description: "Mochila com cadernos e estojo.",
      contact: "aluno@faculdade.edu",
      status: "Aguardando devolução",
      reportedBy: "Ana Clara",
    });
  });
});

describe("item summaries", () => {
  it("calcula a categoria predominante", () => {
    const category = getTopCategory([
      { id: "1", title: "A", category: "Documentos", location: "Biblioteca", date: "1", description: "x", contact: "y", status: "Aguardando devolução", reportedBy: "A", accentColor: "#111" },
      { id: "2", title: "B", category: "Documentos", location: "Bloco B", date: "1", description: "x", contact: "y", status: "Aguardando devolução", reportedBy: "A", accentColor: "#111" },
      { id: "3", title: "C", category: "Eletrônicos", location: "Bloco B", date: "1", description: "x", contact: "y", status: "Aguardando devolução", reportedBy: "A", accentColor: "#111" },
    ]);

    expect(category).toBe("Documentos");
  });

  it("calcula o local predominante considerando o prefixo do local", () => {
    const location = getTopLocation([
      { id: "1", title: "A", category: "Documentos", location: "Biblioteca - Mesa 1", date: "1", description: "x", contact: "y", status: "Aguardando devolução", reportedBy: "A", accentColor: "#111" },
      { id: "2", title: "B", category: "Documentos", location: "Biblioteca - Mesa 4", date: "1", description: "x", contact: "y", status: "Aguardando devolução", reportedBy: "A", accentColor: "#111" },
      { id: "3", title: "C", category: "Eletrônicos", location: "Cantina", date: "1", description: "x", contact: "y", status: "Aguardando devolução", reportedBy: "A", accentColor: "#111" },
    ]);

    expect(location).toBe("Biblioteca");
  });
});
''',
}

for relative_path, content in files.items():
    destination = project / relative_path
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(content + "\n", encoding='utf-8')

print(f'Arquivos atualizados: {len(files)}')
