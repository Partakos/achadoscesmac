from pathlib import Path

project = Path('/home/ubuntu/campus-achados')

files = {
    'app/_layout.tsx': '''import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { Stack } from "expo-router";
import { StatusBar } from "expo-status-bar";
import { useCallback, useEffect, useMemo, useState } from "react";
import { GestureHandlerRootView } from "react-native-gesture-handler";
import "react-native-reanimated";
import { Platform } from "react-native";
import "@/lib/_core/nativewind-pressable";
import { ThemeProvider } from "@/lib/theme-provider";
import {
  SafeAreaFrameContext,
  SafeAreaInsetsContext,
  SafeAreaProvider,
  initialWindowMetrics,
} from "react-native-safe-area-context";
import type { EdgeInsets, Metrics, Rect } from "react-native-safe-area-context";

import { trpc, createTRPCClient } from "@/lib/trpc";
import { initManusRuntime, subscribeSafeAreaInsets } from "@/lib/_core/manus-runtime";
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
            <Stack screenOptions={{ headerShown: false }}>
              <Stack.Screen name="index" />
              <Stack.Screen name="login" />
              <Stack.Screen name="(tabs)" />
              <Stack.Screen name="item/[id]" />
              <Stack.Screen name="oauth/callback" />
            </Stack>
            <StatusBar style="dark" />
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
    'app/index.tsx': '''import { Redirect } from "expo-router";
import { ActivityIndicator, View } from "react-native";

import { useSession } from "@/providers/session-provider";

export default function IndexPage() {
  const { isLoading, user } = useSession();

  if (isLoading) {
    return (
      <View className="flex-1 items-center justify-center bg-background">
        <ActivityIndicator size="large" color="#2563EB" />
      </View>
    );
  }

  return <Redirect href={user ? "/(tabs)" : "/login"} />;
}
''',
    'app/login.tsx': '''import { useState } from "react";
import { KeyboardAvoidingView, Platform, ScrollView, Text, View } from "react-native";
import { router } from "expo-router";
import { z } from "zod";

import { PrimaryButton } from "@/components/primary-button";
import { TextField } from "@/components/text-field";
import { ScreenContainer } from "@/components/screen-container";
import { useSession } from "@/providers/session-provider";

const loginSchema = z.object({
  email: z.string().email("Digite um e-mail válido."),
  password: z.string().min(6, "A senha deve ter pelo menos 6 caracteres."),
});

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

    const name = result.data.email.split("@")[0].replace(/[._-]/g, " ").replace(/\b\w/g, (char) => char.toUpperCase());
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
    'app/(tabs)/_layout.tsx': '''import { Tabs } from "expo-router";
import { Platform } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { HapticTab } from "@/components/haptic-tab";
import { IconSymbol } from "@/components/ui/icon-symbol";
import { useColors } from "@/hooks/use-colors";

export default function TabLayout() {
  const colors = useColors();
  const insets = useSafeAreaInsets();
  const bottomPadding = Platform.OS === "web" ? 12 : Math.max(insets.bottom, 10);
  const tabBarHeight = 64 + bottomPadding;

  return (
    <Tabs
      screenOptions={{
        headerShown: false,
        tabBarActiveTintColor: colors.primary,
        tabBarInactiveTintColor: colors.muted,
        tabBarButton: HapticTab,
        tabBarLabelStyle: {
          fontSize: 11,
          fontWeight: "600",
        },
        tabBarStyle: {
          paddingTop: 10,
          paddingBottom: bottomPadding,
          height: tabBarHeight,
          backgroundColor: colors.background,
          borderTopColor: colors.border,
          borderTopWidth: 0.5,
        },
      }}
    >
      <Tabs.Screen
        name="index"
        options={{
          title: "Início",
          tabBarIcon: ({ color }) => <IconSymbol size={24} name="house.fill" color={color} />,
        }}
      />
      <Tabs.Screen
        name="items"
        options={{
          title: "Itens",
          tabBarIcon: ({ color }) => <IconSymbol size={24} name="magnifyingglass" color={color} />,
        }}
      />
      <Tabs.Screen
        name="create"
        options={{
          title: "Cadastrar",
          tabBarIcon: ({ color }) => <IconSymbol size={24} name="plus.circle.fill" color={color} />,
        }}
      />
      <Tabs.Screen
        name="profile"
        options={{
          title: "Perfil",
          tabBarIcon: ({ color }) => <IconSymbol size={24} name="person.crop.circle.fill" color={color} />,
        }}
      />
    </Tabs>
  );
}
''',
    'app/(tabs)/index.tsx': '''import { router } from "expo-router";
import { ScrollView, Text, View } from "react-native";

import { PrimaryButton } from "@/components/primary-button";
import { ScreenContainer } from "@/components/screen-container";
import { ItemCard } from "@/components/item-card";
import { mockItems } from "@/data/mock-items";
import { useSession } from "@/providers/session-provider";

export default function HomeScreen() {
  const { user } = useSession();
  const recentItems = mockItems.slice(0, 3);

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
            <Text className="mt-2 text-4xl font-bold text-white">{mockItems.length} itens</Text>
            <Text className="mt-2 text-sm leading-6 text-white/80">
              {mockItems.filter((item) => item.status === "Aguardando devolução").length} aguardando contato e {mockItems.filter((item) => item.status === "Devolvido").length} já devolvidos.
            </Text>
            <View className="mt-5 flex-row gap-3">
              <View className="flex-1 rounded-2xl bg-white/15 p-4">
                <Text className="text-xs uppercase tracking-[1px] text-white/80">Mais comum</Text>
                <Text className="mt-2 text-lg font-semibold text-white">Documentos</Text>
              </View>
              <View className="flex-1 rounded-2xl bg-white/15 p-4">
                <Text className="text-xs uppercase tracking-[1px] text-white/80">Ponto crítico</Text>
                <Text className="mt-2 text-lg font-semibold text-white">Bloco B</Text>
              </View>
            </View>
          </View>

          <View className="flex-row gap-3">
            <View className="flex-1">
              <PrimaryButton title="Ver itens" onPress={() => router.push("/(tabs)/items")} />
            </View>
            <View className="flex-1">
              <PrimaryButton title="Novo cadastro" variant="secondary" onPress={() => router.push("/(tabs)/create")} />
            </View>
          </View>

          <View className="gap-4">
            <View className="flex-row items-center justify-between">
              <Text className="text-xl font-semibold text-foreground">Registros recentes</Text>
              <Text className="text-sm font-medium text-primary">Atualizado agora</Text>
            </View>
            <View className="gap-3">
              {recentItems.map((item) => (
                <ItemCard key={item.id} item={item} compact onPress={() => router.push(`/item/${item.id}`)} />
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

import { ScreenContainer } from "@/components/screen-container";
import { ItemCard } from "@/components/item-card";
import { categories, mockItems } from "@/data/mock-items";

export default function ItemsScreen() {
  const [query, setQuery] = useState("");
  const [selectedCategory, setSelectedCategory] = useState("Todos");

  const filteredItems = useMemo(() => {
    return mockItems.filter((item) => {
      const matchesQuery =
        item.title.toLowerCase().includes(query.toLowerCase()) ||
        item.location.toLowerCase().includes(query.toLowerCase()) ||
        item.category.toLowerCase().includes(query.toLowerCase());
      const matchesCategory = selectedCategory === "Todos" || item.category === selectedCategory;
      return matchesQuery && matchesCategory;
    });
  }, [query, selectedCategory]);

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
        renderItem={({ item }) => <ItemCard item={item} onPress={() => router.push(`/item/${item.id}`)} />}
        ListEmptyComponent={
          <View className="rounded-3xl border border-dashed border-border bg-surface p-6">
            <Text className="text-lg font-semibold text-foreground">Nenhum item encontrado</Text>
            <Text className="mt-2 text-sm leading-6 text-muted">
              Tente ajustar a busca ou escolher outra categoria para localizar um registro.
            </Text>
          </View>
        }
      />
    </ScreenContainer>
  );
}
''',
    'app/(tabs)/create.tsx': '''import { useState } from "react";
import { Alert, ScrollView, Text, TouchableOpacity, View } from "react-native";
import { z } from "zod";

import { PrimaryButton } from "@/components/primary-button";
import { ScreenContainer } from "@/components/screen-container";
import { TextField } from "@/components/text-field";
import { categories } from "@/data/mock-items";

const itemSchema = z.object({
  title: z.string().min(3, "Informe um nome para o item."),
  category: z.string().min(1, "Escolha uma categoria."),
  location: z.string().min(3, "Informe o local onde o item foi encontrado."),
  description: z.string().min(10, "Descreva melhor o item."),
  contact: z.string().min(8, "Informe um contato válido."),
  date: z.string().min(3, "Informe a data do achado."),
});

export default function CreateScreen() {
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
    Alert.alert("Cadastro realizado", "O item foi registrado localmente para demonstração.");
    setForm({ title: "", category: "", location: "", description: "", contact: "", date: "" });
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
            <Text className="text-base font-semibold text-foreground">Recursos nativos</Text>
            <Text className="mt-2 text-sm leading-6 text-muted">
              Nesta primeira estrutura, o formulário já está validado. Na próxima etapa, a câmera e a localização GPS serão conectadas a esta tela.
            </Text>
          </View>

          <PrimaryButton title="Salvar cadastro" onPress={handleSubmit} />
        </View>
      </ScrollView>
    </ScreenContainer>
  );
}
''',
    'app/(tabs)/profile.tsx': '''import { router } from "expo-router";
import { Text, View } from "react-native";

import { PrimaryButton } from "@/components/primary-button";
import { ScreenContainer } from "@/components/screen-container";
import { useSession } from "@/providers/session-provider";

export default function ProfileScreen() {
  const { user, logout } = useSession();

  async function handleLogout() {
    await logout();
    router.replace("/login");
  }

  return (
    <ScreenContainer className="px-5 pt-4">
      <View className="gap-5">
        <View className="items-center rounded-[28px] border border-border bg-surface px-6 py-8">
          <View className="h-24 w-24 items-center justify-center rounded-full bg-primary/10">
            <Text className="text-3xl font-bold text-primary">{user?.name?.slice(0, 1) ?? "U"}</Text>
          </View>
          <Text className="mt-4 text-2xl font-bold text-foreground">{user?.name ?? "Usuário"}</Text>
          <Text className="mt-1 text-base text-muted">{user?.email ?? "email@faculdade.edu"}</Text>
        </View>

        <View className="rounded-[28px] bg-primary p-5">
          <Text className="text-sm font-medium uppercase tracking-[1px] text-white/80">Atividade</Text>
          <View className="mt-4 flex-row gap-3">
            <View className="flex-1 rounded-2xl bg-white/15 p-4">
              <Text className="text-xs text-white/75">Cadastros</Text>
              <Text className="mt-2 text-2xl font-bold text-white">04</Text>
            </View>
            <View className="flex-1 rounded-2xl bg-white/15 p-4">
              <Text className="text-xs text-white/75">Pendentes</Text>
              <Text className="mt-2 text-2xl font-bold text-white">02</Text>
            </View>
          </View>
        </View>

        <View className="rounded-3xl border border-border bg-surface p-5">
          <Text className="text-lg font-semibold text-foreground">Sobre esta conta</Text>
          <Text className="mt-3 text-sm leading-6 text-muted">
            A autenticação desta versão é local, suficiente para demonstrar a navegação, os componentes e o fluxo principal do aplicativo sem depender de back-end.
          </Text>
        </View>

        <PrimaryButton title="Sair da conta" onPress={handleLogout} variant="secondary" />
      </View>
    </ScreenContainer>
  );
}
''',
    'app/item/[id].tsx': '''import { Stack, useLocalSearchParams } from "expo-router";
import { ScrollView, Text, View } from "react-native";

import { ScreenContainer } from "@/components/screen-container";
import { mockItems } from "@/data/mock-items";

export default function ItemDetailScreen() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const item = mockItems.find((entry) => entry.id === id);

  if (!item) {
    return (
      <ScreenContainer className="items-center justify-center px-6">
        <Text className="text-2xl font-bold text-foreground">Item não encontrado</Text>
        <Text className="mt-3 text-center text-base leading-6 text-muted">
          O registro solicitado não está disponível na lista local desta demonstração.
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
    'components/primary-button.tsx': '''import { Text, TouchableOpacity } from "react-native";

type PrimaryButtonProps = {
  title: string;
  onPress: () => void;
  variant?: "primary" | "secondary";
};

export function PrimaryButton({ title, onPress, variant = "primary" }: PrimaryButtonProps) {
  const buttonClassName =
    variant === "primary"
      ? "items-center rounded-2xl bg-primary px-5 py-4"
      : "items-center rounded-2xl border border-border bg-surface px-5 py-4";

  const textClassName = variant === "primary" ? "text-base font-semibold text-white" : "text-base font-semibold text-foreground";

  return (
    <TouchableOpacity onPress={onPress} className={buttonClassName} activeOpacity={0.85}>
      <Text className={textClassName}>{title}</Text>
    </TouchableOpacity>
  );
}
''',
    'components/text-field.tsx': '''import { Text, TextInput, type TextInputProps, View } from "react-native";

type TextFieldProps = TextInputProps & {
  label: string;
  error?: string;
};

export function TextField({ label, error, multiline, ...props }: TextFieldProps) {
  return (
    <View>
      <Text className="mb-2 text-sm font-medium text-foreground">{label}</Text>
      <TextInput
        {...props}
        multiline={multiline}
        placeholderTextColor="#9CA3AF"
        textAlignVertical={multiline ? "top" : "center"}
        className={multiline ? "min-h-[120px] rounded-2xl border border-border bg-background px-4 py-4 text-base text-foreground" : "rounded-2xl border border-border bg-background px-4 py-4 text-base text-foreground"}
      />
      {error ? <Text className="mt-2 text-sm text-error">{error}</Text> : null}
    </View>
  );
}
''',
    'components/item-card.tsx': '''import { Text, TouchableOpacity, View } from "react-native";

import { LostItem } from "@/types/item";

type ItemCardProps = {
  item: LostItem;
  onPress: () => void;
  compact?: boolean;
};

export function ItemCard({ item, onPress, compact = false }: ItemCardProps) {
  return (
    <TouchableOpacity onPress={onPress} activeOpacity={0.86} className="rounded-[28px] border border-border bg-surface p-4">
      <View className="flex-row gap-4">
        <View className="h-14 w-14 items-center justify-center rounded-2xl" style={{ backgroundColor: item.accentColor }}>
          <Text className="text-lg font-bold text-white">{item.title.slice(0, 1)}</Text>
        </View>
        <View className="flex-1">
          <View className="flex-row items-start justify-between gap-3">
            <View className="flex-1">
              <Text className="text-lg font-semibold text-foreground">{item.title}</Text>
              <Text className="mt-1 text-sm text-muted">{item.category}</Text>
            </View>
            <View className="rounded-full bg-[#DBEAFE] px-3 py-1">
              <Text className="text-xs font-semibold text-primary">{item.status}</Text>
            </View>
          </View>
          <Text className="mt-3 text-sm leading-6 text-muted">{compact ? item.location : item.description}</Text>
          <View className="mt-3 flex-row justify-between">
            <Text className="text-xs uppercase tracking-[1px] text-muted">{item.location}</Text>
            <Text className="text-xs uppercase tracking-[1px] text-muted">{item.date}</Text>
          </View>
        </View>
      </View>
    </TouchableOpacity>
  );
}
''',
    'components/ui/icon-symbol.tsx': '''import MaterialIcons from "@expo/vector-icons/MaterialIcons";
import { SymbolWeight, SymbolViewProps } from "expo-symbols";
import { ComponentProps } from "react";
import { OpaqueColorValue, type StyleProp, type TextStyle } from "react-native";

type IconMapping = Record<SymbolViewProps["name"], ComponentProps<typeof MaterialIcons>["name"]>;
type IconSymbolName = keyof typeof MAPPING;

const MAPPING = {
  "house.fill": "home",
  "magnifyingglass": "search",
  "plus.circle.fill": "add-circle",
  "person.crop.circle.fill": "account-circle",
  "mappin.circle.fill": "location-on",
  "camera.fill": "photo-camera",
  "rectangle.portrait.and.arrow.right": "logout",
  "clock.fill": "schedule",
  "paperplane.fill": "send",
  "chevron.left.forwardslash.chevron.right": "code",
  "chevron.right": "chevron-right",
} as IconMapping;

export function IconSymbol({
  name,
  size = 24,
  color,
  style,
}: {
  name: IconSymbolName;
  size?: number;
  color: string | OpaqueColorValue;
  style?: StyleProp<TextStyle>;
  weight?: SymbolWeight;
}) {
  return <MaterialIcons color={color} size={size} name={MAPPING[name]} style={style} />;
}
''',
    'providers/session-provider.tsx': '''import AsyncStorage from "@react-native-async-storage/async-storage";
import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from "react";

type SessionUser = {
  name: string;
  email: string;
};

type SessionContextValue = {
  user: SessionUser | null;
  isLoading: boolean;
  login: (user: SessionUser) => Promise<void>;
  logout: () => Promise<void>;
};

const STORAGE_KEY = "campus-achados:user";
const SessionContext = createContext<SessionContextValue | undefined>(undefined);

export function SessionProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<SessionUser | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    async function loadUser() {
      try {
        const storedValue = await AsyncStorage.getItem(STORAGE_KEY);
        if (storedValue) {
          setUser(JSON.parse(storedValue) as SessionUser);
        }
      } finally {
        setIsLoading(false);
      }
    }

    loadUser();
  }, []);

  async function login(nextUser: SessionUser) {
    await AsyncStorage.setItem(STORAGE_KEY, JSON.stringify(nextUser));
    setUser(nextUser);
  }

  async function logout() {
    await AsyncStorage.removeItem(STORAGE_KEY);
    setUser(null);
  }

  const value = useMemo(() => ({ user, isLoading, login, logout }), [user, isLoading]);

  return <SessionContext.Provider value={value}>{children}</SessionContext.Provider>;
}

export function useSession() {
  const context = useContext(SessionContext);

  if (!context) {
    throw new Error("useSession deve ser usado dentro de SessionProvider.");
  }

  return context;
}
''',
    'data/mock-items.ts': '''import { LostItem } from "@/types/item";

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
    'theme.config.js': '''/** @type {const} */
const themeColors = {
  primary: { light: '#2563EB', dark: '#3B82F6' },
  background: { light: '#F7F8FC', dark: '#0F172A' },
  surface: { light: '#FFFFFF', dark: '#111827' },
  foreground: { light: '#111827', dark: '#F8FAFC' },
  muted: { light: '#6B7280', dark: '#94A3B8' },
  border: { light: '#E5E7EB', dark: '#334155' },
  success: { light: '#16A34A', dark: '#22C55E' },
  warning: { light: '#D97706', dark: '#F59E0B' },
  error: { light: '#DC2626', dark: '#F87171' },
};

module.exports = { themeColors };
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
}

for relative_path, content in files.items():
    destination = project / relative_path
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(content + "\n", encoding='utf-8')

print(f'Arquivos atualizados: {len(files)}')
