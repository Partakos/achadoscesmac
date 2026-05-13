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
