import { Text, TouchableOpacity, View } from "react-native";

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

