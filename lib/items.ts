import type { ItemFormValues } from "@/lib/validation/forms";
import type { LostItem } from "@/types/item";

const ACCENT_COLORS = ["#2563EB", "#7C3AED", "#0F766E", "#EA580C", "#DB2777", "#0891B2"];

export function buildStoredItem(values: ItemFormValues, reportedBy: string): LostItem {
  const numericSeed = Date.now();
  const colorIndex = numericSeed % ACCENT_COLORS.length;

  return {
    id: String(numericSeed),
    title: values.title.trim(),
    category: values.category.trim(),
    location: values.location.trim(),
    date: values.date.trim(),
    description: values.description.trim(),
    contact: values.contact.trim(),
    status: "Aguardando devolução",
    reportedBy,
    accentColor: ACCENT_COLORS[colorIndex],
  };
}

export function getTopCategory(items: LostItem[]) {
  if (!items.length) {
    return "Sem dados";
  }

  const counts = items.reduce<Record<string, number>>((accumulator, item) => {
    accumulator[item.category] = (accumulator[item.category] ?? 0) + 1;
    return accumulator;
  }, {});

  return Object.entries(counts).sort((left, right) => right[1] - left[1])[0]?.[0] ?? "Sem dados";
}

export function getTopLocation(items: LostItem[]) {
  if (!items.length) {
    return "Sem dados";
  }

  const counts = items.reduce<Record<string, number>>((accumulator, item) => {
    const baseLocation = item.location.split("-")[0]?.trim() || item.location.trim();
    accumulator[baseLocation] = (accumulator[baseLocation] ?? 0) + 1;
    return accumulator;
  }, {});

  return Object.entries(counts).sort((left, right) => right[1] - left[1])[0]?.[0] ?? "Sem dados";
}

