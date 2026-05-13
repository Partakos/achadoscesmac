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
      Alert.alert("Item atualizado", `O status foi alterado para "${nextStatus}" no Supabase.`);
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
