import { router } from "expo-router";
import { Text, View } from "react-native";

import { PrimaryButton } from "@/components/primary-button";
import { ScreenContainer } from "@/components/screen-container";
import { useSession } from "@/providers/session-provider";

export default function ProfileScreen() {
  const { user, logout } = useSession();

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

