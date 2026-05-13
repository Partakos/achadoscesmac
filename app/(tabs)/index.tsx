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
