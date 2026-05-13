import type { ItemFormValues } from "@/lib/validation/forms";
import type { LostItem } from "@/types/item";

export type DbItemRow = {
  id: string;
  user_id: string;
  title: string;
  category: string;
  location: string;
  date: string;
  description: string;
  contact: string;
  status: string;
  reported_by: string;
  accent_color: string;
  created_at: string;
  updated_at: string;
};

const ACCENT_COLORS = ["#2563EB", "#7C3AED", "#0F766E", "#EA580C", "#DB2777", "#0891B2"];

function pickAccentColor(seed: string) {
  const numericSeed = seed.split("").reduce((accumulator, char) => accumulator + char.charCodeAt(0), 0);
  return ACCENT_COLORS[numericSeed % ACCENT_COLORS.length];
}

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

export function buildItemInsert(values: ItemFormValues, reportedBy: string, userId: string) {
  const seed = `${values.title}-${values.category}-${values.date}-${reportedBy}`;
  return {
    user_id: userId,
    title: values.title.trim(),
    category: values.category.trim(),
    location: values.location.trim(),
    date: values.date.trim(),
    description: values.description.trim(),
    contact: values.contact.trim(),
    status: "Aguardando devolução",
    reported_by: reportedBy.trim(),
    accent_color: pickAccentColor(seed),
  };
}

export function mapDbItemToLostItem(row: DbItemRow): LostItem {
  return {
    id: row.id,
    title: row.title,
    category: row.category,
    location: row.location,
    date: row.date,
    description: row.description,
    contact: row.contact,
    status: row.status,
    reportedBy: row.reported_by,
    accentColor: row.accent_color || pickAccentColor(`${row.title}-${row.category}`),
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
