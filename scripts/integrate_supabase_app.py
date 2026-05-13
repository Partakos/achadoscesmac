from pathlib import Path
from textwrap import dedent

base = Path('/home/ubuntu/campus-achados')

files = {
    'types/item.ts': dedent('''
        export type LostItem = {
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

        export const itemStatuses = ["Aguardando devolução", "Em triagem", "Devolvido"] as const;
        export type ItemStatus = (typeof itemStatuses)[number];
    '''),
    'lib/items.ts': dedent('''
        import type { ItemFormValues } from "@/lib/validation/forms";
        import type { LostItem } from "@/types/item";

        export type DbItemRow = {
          id: string;
          user_id: string;
          title: string;
          category: string;
          location: string;
          date: string;
          description: string;
          contact: string;
          status: string;
          reported_by: string;
          accent_color: string;
          created_at: string;
          updated_at: string;
        };

        const ACCENT_COLORS = ["#2563EB", "#7C3AED", "#0F766E", "#EA580C", "#DB2777", "#0891B2"];

        function pickAccentColor(seed: string) {
          const numericSeed = seed.split("").reduce((accumulator, char) => accumulator + char.charCodeAt(0), 0);
          return ACCENT_COLORS[numericSeed % ACCENT_COLORS.length];
        }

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

        export function buildItemInsert(values: ItemFormValues, reportedBy: string, userId: string) {
          const seed = `${values.title}-${values.category}-${values.date}-${reportedBy}`;
          return {
            user_id: userId,
            title: values.title.trim(),
            category: values.category.trim(),
            location: values.location.trim(),
            date: values.date.trim(),
            description: values.description.trim(),
            contact: values.contact.trim(),
            status: "Aguardando devolução",
            reported_by: reportedBy.trim(),
            accent_color: pickAccentColor(seed),
          };
        }

        export function mapDbItemToLostItem(row: DbItemRow): LostItem {
          return {
            id: row.id,
            title: row.title,
            category: row.category,
            location: row.location,
            date: row.date,
            description: row.description,
            contact: row.contact,
            status: row.status,
            reportedBy: row.reported_by,
            accentColor: row.accent_color || pickAccentColor(`${row.title}-${row.category}`),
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
    '''),
    'lib/supabase.ts': dedent('''
        import AsyncStorage from "@react-native-async-storage/async-storage";
        import { createClient } from "@supabase/supabase-js";
        import { Platform } from "react-native";
        import * as SecureStore from "expo-secure-store";

        const supabaseUrl = process.env.EXPO_PUBLIC_SUPABASE_URL ?? "";
        const supabasePublishableKey = process.env.EXPO_PUBLIC_SUPABASE_PUBLISHABLE_KEY ?? "";

        export const isSupabaseConfigured = Boolean(supabaseUrl && supabasePublishableKey);

        const expoStorage = {
          getItem: async (key: string) => {
            if (Platform.OS === "web") {
              return AsyncStorage.getItem(key);
            }
            return SecureStore.getItemAsync(key);
          },
          setItem: async (key: string, value: string) => {
            if (Platform.OS === "web") {
              await AsyncStorage.setItem(key, value);
              return;
            }
            await SecureStore.setItemAsync(key, value);
          },
          removeItem: async (key: string) => {
            if (Platform.OS === "web") {
              await AsyncStorage.removeItem(key);
              return;
            }
            await SecureStore.deleteItemAsync(key);
          },
        };

        export const supabase = createClient(
          supabaseUrl || "https://example.supabase.co",
          supabasePublishableKey || "public-anon-key",
          {
            auth: {
              storage: expoStorage,
              autoRefreshToken: true,
              persistSession: true,
              detectSessionInUrl: false,
            },
          },
        );
    '''),
    'providers/session-provider.tsx': dedent('''
        import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
        import type { Session, User } from "@supabase/supabase-js";

        import { isSupabaseConfigured, supabase } from "@/lib/supabase";

        type SessionUser = {
          id: string;
          name: string;
          email: string;
        };

        type AuthCredentials = {
          email: string;
          password: string;
        };

        type RegisterResult = "signed_in" | "confirm_email";

        type SessionContextValue = {
          user: SessionUser | null;
          session: Session | null;
          isLoading: boolean;
          login: (credentials: AuthCredentials) => Promise<void>;
          register: (credentials: AuthCredentials) => Promise<RegisterResult>;
          logout: () => Promise<void>;
        };

        const SessionContext = createContext<SessionContextValue | undefined>(undefined);

        function buildNameFromEmail(email: string) {
          return email
            .split("@")[0]
            .replace(/[._-]/g, " ")
            .replace(/\b\w/g, (char) => char.toUpperCase());
        }

        function mapAuthUser(user: User | null): SessionUser | null {
          if (!user?.email) {
            return null;
          }

          const metadataName = typeof user.user_metadata?.name === "string"
            ? user.user_metadata.name
            : typeof user.user_metadata?.full_name === "string"
              ? user.user_metadata.full_name
              : null;

          return {
            id: user.id,
            name: metadataName || buildNameFromEmail(user.email),
            email: user.email,
          };
        }

        function mapAuthError(message: string) {
          const normalized = message.toLowerCase();

          if (normalized.includes("invalid login credentials")) {
            return "E-mail ou senha inválidos.";
          }

          if (normalized.includes("email not confirmed")) {
            return "Confirme o e-mail da conta no Supabase antes de entrar.";
          }

          if (normalized.includes("user already registered")) {
            return "Já existe uma conta com este e-mail. Tente entrar.";
          }

          if (normalized.includes("signup is disabled")) {
            return "O cadastro por e-mail está desativado no projeto do Supabase.";
          }

          if (normalized.includes("network")) {
            return "Não foi possível conectar ao Supabase. Verifique sua internet e as chaves públicas do projeto.";
          }

          return message;
        }

        export function SessionProvider({ children }: { children: ReactNode }) {
          const [user, setUser] = useState<SessionUser | null>(null);
          const [session, setSession] = useState<Session | null>(null);
          const [isLoading, setIsLoading] = useState(true);

          useEffect(() => {
            if (!isSupabaseConfigured) {
              setIsLoading(false);
              return;
            }

            let isMounted = true;

            async function loadSession() {
              const { data, error } = await supabase.auth.getSession();

              if (!isMounted) {
                return;
              }

              if (error) {
                console.warn("Erro ao carregar sessão do Supabase:", error.message);
                setIsLoading(false);
                return;
              }

              setSession(data.session ?? null);
              setUser(mapAuthUser(data.session?.user ?? null));
              setIsLoading(false);
            }

            loadSession();

            const { data: subscription } = supabase.auth.onAuthStateChange((_event, nextSession) => {
              setSession(nextSession);
              setUser(mapAuthUser(nextSession?.user ?? null));
              setIsLoading(false);
            });

            return () => {
              isMounted = false;
              subscription.subscription.unsubscribe();
            };
          }, []);

          async function login(credentials: AuthCredentials) {
            if (!isSupabaseConfigured) {
              throw new Error("Configure EXPO_PUBLIC_SUPABASE_URL e EXPO_PUBLIC_SUPABASE_PUBLISHABLE_KEY antes de entrar.");
            }

            const { data, error } = await supabase.auth.signInWithPassword({
              email: credentials.email.trim(),
              password: credentials.password,
            });

            if (error) {
              throw new Error(mapAuthError(error.message));
            }

            setSession(data.session);
            setUser(mapAuthUser(data.user));
          }

          async function register(credentials: AuthCredentials): Promise<RegisterResult> {
            if (!isSupabaseConfigured) {
              throw new Error("Configure EXPO_PUBLIC_SUPABASE_URL e EXPO_PUBLIC_SUPABASE_PUBLISHABLE_KEY antes de cadastrar uma conta.");
            }

            const email = credentials.email.trim();
            const { data, error } = await supabase.auth.signUp({
              email,
              password: credentials.password,
              options: {
                data: {
                  name: buildNameFromEmail(email),
                },
              },
            });

            if (error) {
              throw new Error(mapAuthError(error.message));
            }

            setSession(data.session ?? null);
            setUser(mapAuthUser(data.user));
            return data.session ? "signed_in" : "confirm_email";
          }

          async function logout() {
            const { error } = await supabase.auth.signOut();

            if (error) {
              throw new Error(mapAuthError(error.message));
            }

            setSession(null);
            setUser(null);
          }

          const value = useMemo(
            () => ({ user, session, isLoading, login, register, logout }),
            [user, session, isLoading],
          );

          return <SessionContext.Provider value={value}>{children}</SessionContext.Provider>;
        }

        export function useSession() {
          const context = useContext(SessionContext);

          if (!context) {
            throw new Error("useSession deve ser usado dentro de SessionProvider.");
          }

          return context;
        }
    '''),
    'providers/items-provider.tsx': dedent('''
        import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from "react";

        import { buildItemInsert, mapDbItemToLostItem, type DbItemRow } from "@/lib/items";
        import { supabase } from "@/lib/supabase";
        import type { ItemFormValues } from "@/lib/validation/forms";
        import { useSession } from "@/providers/session-provider";
        import type { LostItem } from "@/types/item";

        type ItemUpdates = Partial<{
          title: string;
          category: string;
          location: string;
          date: string;
          description: string;
          contact: string;
          status: string;
          reportedBy: string;
        }>;

        type ItemsContextValue = {
          items: LostItem[];
          isLoading: boolean;
          addItem: (values: ItemFormValues, reportedBy: string) => Promise<LostItem>;
          updateItem: (id: string, updates: ItemUpdates) => Promise<LostItem>;
          deleteItem: (id: string) => Promise<void>;
          refreshItems: () => Promise<void>;
          findItemById: (id: string) => LostItem | undefined;
        };

        const ItemsContext = createContext<ItemsContextValue | undefined>(undefined);

        export function ItemsProvider({ children }: { children: ReactNode }) {
          const { user, isLoading: sessionLoading } = useSession();
          const [items, setItems] = useState<LostItem[]>([]);
          const [isLoading, setIsLoading] = useState(true);

          async function refreshItems() {
            if (!user?.id) {
              setItems([]);
              setIsLoading(false);
              return;
            }

            setIsLoading(true);
            const { data, error } = await supabase
              .from("items")
              .select("*")
              .eq("user_id", user.id)
              .order("created_at", { ascending: false });

            if (error) {
              setIsLoading(false);
              throw new Error(error.message);
            }

            setItems(((data ?? []) as DbItemRow[]).map(mapDbItemToLostItem));
            setIsLoading(false);
          }

          useEffect(() => {
            if (sessionLoading) {
              return;
            }

            refreshItems().catch((error) => {
              console.warn("Erro ao buscar itens no Supabase:", error.message);
              setIsLoading(false);
            });
          }, [user?.id, sessionLoading]);

          async function addItem(values: ItemFormValues, reportedBy: string) {
            if (!user?.id) {
              throw new Error("Faça login antes de cadastrar um item.");
            }

            const payload = buildItemInsert(values, reportedBy, user.id);
            const { data, error } = await supabase.from("items").insert(payload).select().single();

            if (error) {
              throw new Error(error.message);
            }

            const nextItem = mapDbItemToLostItem(data as DbItemRow);
            setItems((current) => [nextItem, ...current]);
            return nextItem;
          }

          async function updateItem(id: string, updates: ItemUpdates) {
            if (!user?.id) {
              throw new Error("Faça login antes de atualizar um item.");
            }

            const payload = {
              ...(updates.title ? { title: updates.title.trim() } : {}),
              ...(updates.category ? { category: updates.category.trim() } : {}),
              ...(updates.location ? { location: updates.location.trim() } : {}),
              ...(updates.date ? { date: updates.date.trim() } : {}),
              ...(updates.description ? { description: updates.description.trim() } : {}),
              ...(updates.contact ? { contact: updates.contact.trim() } : {}),
              ...(updates.status ? { status: updates.status } : {}),
              ...(updates.reportedBy ? { reported_by: updates.reportedBy.trim() } : {}),
            };

            const { data, error } = await supabase
              .from("items")
              .update(payload)
              .eq("id", id)
              .eq("user_id", user.id)
              .select()
              .single();

            if (error) {
              throw new Error(error.message);
            }

            const nextItem = mapDbItemToLostItem(data as DbItemRow);
            setItems((current) => current.map((item) => (item.id === id ? nextItem : item)));
            return nextItem;
          }

          async function deleteItem(id: string) {
            if (!user?.id) {
              throw new Error("Faça login antes de excluir um item.");
            }

            const { error } = await supabase.from("items").delete().eq("id", id).eq("user_id", user.id);

            if (error) {
              throw new Error(error.message);
            }

            setItems((current) => current.filter((item) => item.id != id));
          }

          function findItemById(id: string) {
            return items.find((item) => item.id === id);
          }

          const value = useMemo(
            () => ({
              items,
              isLoading,
              addItem,
              updateItem,
              deleteItem,
              refreshItems,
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
    '''),
    'app/login.tsx': dedent('''
        import { Alert, KeyboardAvoidingView, Platform, ScrollView, Text, TouchableOpacity, View } from "react-native";
        import { router } from "expo-router";
        import { useState } from "react";

        import { PrimaryButton } from "@/components/primary-button";
        import { ScreenContainer } from "@/components/screen-container";
        import { TextField } from "@/components/text-field";
        import { loginSchema } from "@/lib/validation/forms";
        import { useSession } from "@/providers/session-provider";

        type FormMode = "login" | "register";

        export default function LoginScreen() {
          const { login, register } = useSession();
          const [mode, setMode] = useState<FormMode>("login");
          const [email, setEmail] = useState("");
          const [password, setPassword] = useState("");
          const [errors, setErrors] = useState<{ email?: string; password?: string; auth?: string }>({});
          const [submitting, setSubmitting] = useState(false);

          async function handleSubmit() {
            const result = loginSchema.safeParse({ email, password });

            if (!result.success) {
              const fieldErrors = result.error.flatten().fieldErrors;
              setErrors({
                email: fieldErrors.email?.[0],
                password: fieldErrors.password?.[0],
                auth: undefined,
              });
              return;
            }

            setErrors({});
            setSubmitting(true);

            try {
              if (mode === "login") {
                await login(result.data);
                router.replace("/(tabs)");
                return;
              }

              const registerResult = await register(result.data);
              if (registerResult === "confirm_email") {
                Alert.alert(
                  "Conta criada",
                  "O Supabase criou a conta, mas o projeto está exigindo confirmação por e-mail antes do primeiro login.",
                );
                setMode("login");
                return;
              }

              router.replace("/(tabs)");
            } catch (error) {
              setErrors({ auth: error instanceof Error ? error.message : "Não foi possível autenticar no Supabase." });
            } finally {
              setSubmitting(false);
            }
          }

          const isLogin = mode === "login";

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
                          Entre com sua conta do Supabase para consultar objetos perdidos, cadastrar novos itens e sincronizar os registros na nuvem.
                        </Text>
                      </View>
                    </View>

                    <View className="rounded-3xl border border-border bg-surface p-5">
                      <View className="mb-5 flex-row rounded-full bg-background p-1">
                        <TouchableOpacity
                          onPress={() => setMode("login")}
                          className={isLogin ? "flex-1 rounded-full bg-primary px-4 py-3" : "flex-1 rounded-full px-4 py-3"}
                        >
                          <Text className={isLogin ? "text-center font-semibold text-white" : "text-center font-semibold text-muted"}>Entrar</Text>
                        </TouchableOpacity>
                        <TouchableOpacity
                          onPress={() => setMode("register")}
                          className={!isLogin ? "flex-1 rounded-full bg-primary px-4 py-3" : "flex-1 rounded-full px-4 py-3"}
                        >
                          <Text className={!isLogin ? "text-center font-semibold text-white" : "text-center font-semibold text-muted"}>Criar conta</Text>
                        </TouchableOpacity>
                      </View>

                      <Text className="mb-5 text-lg font-semibold text-foreground">
                        {isLogin ? "Acessar conta" : "Cadastrar nova conta"}
                      </Text>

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
                        {errors.auth ? <Text className="text-sm text-error">{errors.auth}</Text> : null}
                        <PrimaryButton
                          title={submitting ? (isLogin ? "Entrando..." : "Criando conta...") : isLogin ? "Entrar com Supabase" : "Criar conta no Supabase"}
                          onPress={handleSubmit}
                        />
                      </View>
                    </View>

                    <View className="mt-6 rounded-2xl bg-[#DBEAFE] p-4">
                      <Text className="text-sm leading-6 text-foreground">
                        Esta tela usa autenticação real com Supabase. Se o projeto estiver com confirmação de e-mail habilitada, o primeiro acesso pode exigir validação na caixa de entrada.
                      </Text>
                    </View>
                  </View>
                </ScrollView>
              </KeyboardAvoidingView>
            </ScreenContainer>
          );
        }
    '''),
    'app/(tabs)/create.tsx': dedent('''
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
    '''),
    'app/item/[id].tsx': dedent('''
        import { Alert, ScrollView, Text, View } from "react-native";
        import { router, Stack, useLocalSearchParams } from "expo-router";
        import { useState } from "react";

        import { PrimaryButton } from "@/components/primary-button";
        import { ScreenContainer } from "@/components/screen-container";
        import { useItems } from "@/providers/items-provider";

        const statusFlow = ["Aguardando devolução", "Em triagem", "Devolvido"] as const;

        export default function ItemDetailScreen() {
          const { id } = useLocalSearchParams<{ id: string }>();
          const { findItemById, updateItem, deleteItem, isLoading } = useItems();
          const [processing, setProcessing] = useState(false);
          const item = findItemById(id);

          const currentIndex = statusFlow.findIndex((status) => status === item?.status);
          const nextStatus = statusFlow[(currentIndex + 1 + statusFlow.length) % statusFlow.length];

          async function handleAdvanceStatus() {
            if (!item) {
              return;
            }

            try {
              setProcessing(true);
              await updateItem(item.id, { status: nextStatus });
              Alert.alert("Item atualizado", `O status foi alterado para \"${nextStatus}\" no Supabase.`);
            } catch (error) {
              Alert.alert("Erro ao atualizar", error instanceof Error ? error.message : "Não foi possível atualizar o item.");
            } finally {
              setProcessing(false);
            }
          }

          function handleDelete() {
            if (!item) {
              return;
            }

            Alert.alert("Excluir item", "Deseja remover este cadastro do Supabase?", [
              {
                text: "Cancelar",
                style: "cancel",
              },
              {
                text: "Excluir",
                style: "destructive",
                onPress: async () => {
                  try {
                    setProcessing(true);
                    await deleteItem(item.id);
                    router.replace("/items");
                  } catch (error) {
                    Alert.alert("Erro ao excluir", error instanceof Error ? error.message : "Não foi possível excluir o item.");
                    setProcessing(false);
                  }
                },
              },
            ]);
          }

          if (isLoading) {
            return (
              <ScreenContainer className="items-center justify-center px-6">
                <Text className="text-2xl font-bold text-foreground">Carregando item</Text>
                <Text className="mt-3 text-center text-base leading-6 text-muted">
                  Buscando o registro sincronizado com o Supabase.
                </Text>
              </ScreenContainer>
            );
          }

          if (!item) {
            return (
              <ScreenContainer className="items-center justify-center px-6">
                <Text className="text-2xl font-bold text-foreground">Item não encontrado</Text>
                <Text className="mt-3 text-center text-base leading-6 text-muted">
                  O registro solicitado não está disponível no Supabase ou não pertence à conta atual.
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

                    <View className="rounded-3xl bg-[#EFF6FF] p-5">
                      <Text className="text-base font-semibold text-foreground">CRUD com back-end</Text>
                      <Text className="mt-2 text-sm leading-6 text-muted">
                        Esta tela demonstra o Update e o Delete diretamente no Supabase: você pode avançar o status do item e excluir o registro remoto.
                      </Text>
                    </View>

                    <PrimaryButton
                      title={processing ? "Atualizando..." : `Alterar status para ${nextStatus}`}
                      onPress={handleAdvanceStatus}
                    />
                    <PrimaryButton title={processing ? "Processando..." : "Excluir item do Supabase"} onPress={handleDelete} variant="secondary" />
                  </View>
                </ScrollView>
              </ScreenContainer>
            </>
          );
        }
    '''),
    'app/(tabs)/items.tsx': dedent('''
        import { FlatList, Text, TextInput, TouchableOpacity, View } from "react-native";
        import { router } from "expo-router";
        import { useMemo, useState } from "react";

        import { ItemCard } from "@/components/item-card";
        import { ScreenContainer } from "@/components/screen-container";
        import { categories } from "@/data/mock-items";
        import { useItems } from "@/providers/items-provider";

        export default function ItemsScreen() {
          const { items, isLoading } = useItems();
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
                  Use a busca e os filtros para localizar objetos sincronizados com o Supabase.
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

              {isLoading ? (
                <View className="rounded-3xl border border-dashed border-border bg-surface p-6">
                  <Text className="text-lg font-semibold text-foreground">Carregando registros</Text>
                  <Text className="mt-2 text-sm leading-6 text-muted">
                    Buscando seus itens no Supabase para montar a listagem.
                  </Text>
                </View>
              ) : (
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
                        Tente ajustar a busca ou crie seu primeiro registro no Supabase para aparecer aqui.
                      </Text>
                    </View>
                  }
                />
              )}
            </ScreenContainer>
          );
        }
    '''),
    'app/(tabs)/index.tsx': dedent('''
        import { ScrollView, Text, View } from "react-native";
        import { router } from "expo-router";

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
                      Consulte objetos encontrados, cadastre novos itens e acompanhe os últimos registros sincronizados com o campus.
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
                      <Text className="text-sm font-medium text-primary">Sincronizados no Supabase</Text>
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
    '''),
    'app/(tabs)/profile.tsx': dedent('''
        import { Text, View } from "react-native";
        import { router } from "expo-router";

        import { PrimaryButton } from "@/components/primary-button";
        import { ScreenContainer } from "@/components/screen-container";
        import { useItems } from "@/providers/items-provider";
        import { useSession } from "@/providers/session-provider";

        export default function ProfileScreen() {
          const { user, logout } = useSession();
          const { items } = useItems();
          const waitingItems = items.filter((item) => item.status !== "Devolvido").length;

          async function handleLogout() {
            await logout();
            router.replace("../login");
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
                      <Text className="mt-2 text-2xl font-bold text-white">{items.length}</Text>
                    </View>
                    <View className="flex-1 rounded-2xl bg-white/15 p-4">
                      <Text className="text-xs text-white/75">Pendentes</Text>
                      <Text className="mt-2 text-2xl font-bold text-white">{waitingItems}</Text>
                    </View>
                  </View>
                </View>

                <View className="rounded-3xl border border-border bg-surface p-5">
                  <Text className="text-lg font-semibold text-foreground">Sobre esta conta</Text>
                  <Text className="mt-3 text-sm leading-6 text-muted">
                    Esta versão usa autenticação real com Supabase e mantém o CRUD dos itens sincronizado por usuário no back-end.
                  </Text>
                </View>

                <PrimaryButton title="Sair da conta" onPress={handleLogout} variant="secondary" />
              </View>
            </ScreenContainer>
          );
        }
    '''),
}

for relative_path, content in files.items():
    target = base / relative_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content.strip() + '\n', encoding='utf-8')
