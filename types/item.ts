export type LostItem = {
  id: string;
  title: string;
  category: string;
  location: string;
  date: string;
  description: string;
  contact: string;
  status: string;
  reportedBy: string;
  accentColor: string;
};

export const itemStatuses = ["Aguardando devolução", "Em triagem", "Devolvido"] as const;
export type ItemStatus = (typeof itemStatuses)[number];
