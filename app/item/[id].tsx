import { Stack, useLocalSearchParams } from "expo-router";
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

