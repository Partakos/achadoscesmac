import AsyncStorage from "@react-native-async-storage/async-storage";
import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from "react";

import { mockItems } from "@/data/mock-items";
import { buildStoredItem } from "@/lib/items";
import type { ItemFormValues } from "@/lib/validation/forms";
import type { LostItem } from "@/types/item";

type ItemsContextValue = {
  items: LostItem[];
  isLoading: boolean;
  addItem: (values: ItemFormValues, reportedBy: string) => Promise<LostItem>;
  findItemById: (id: string) => LostItem | undefined;
};

const STORAGE_KEY = "campus-achados:items";
const ItemsContext = createContext<ItemsContextValue | undefined>(undefined);

export function ItemsProvider({ children }: { children: ReactNode }) {
  const [items, setItems] = useState<LostItem[]>(mockItems);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    async function loadItems() {
      try {
        const storedValue = await AsyncStorage.getItem(STORAGE_KEY);
        if (storedValue) {
          const parsed = JSON.parse(storedValue) as LostItem[];
          if (parsed.length) {
            setItems(parsed);
          }
        }
      } finally {
        setIsLoading(false);
      }
    }

    loadItems();
  }, []);

  async function persist(nextItems: LostItem[]) {
    setItems(nextItems);
    await AsyncStorage.setItem(STORAGE_KEY, JSON.stringify(nextItems));
  }

  async function addItem(values: ItemFormValues, reportedBy: string) {
    const nextItem = buildStoredItem(values, reportedBy);
    const nextItems = [nextItem, ...items];
    await persist(nextItems);
    return nextItem;
  }

  function findItemById(id: string) {
    return items.find((item) => item.id === id);
  }

  const value = useMemo(
    () => ({
      items,
      isLoading,
      addItem,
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

