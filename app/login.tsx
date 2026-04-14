import { useState } from "react";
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
      .replace(/\w/g, (char) => char.toUpperCase());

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

