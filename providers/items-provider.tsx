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
