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
