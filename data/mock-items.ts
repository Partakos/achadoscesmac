import type { LostItem } from "@/types/item";

export const categories = ["Todos", "Documentos", "Eletrônicos", "Acessórios", "Materiais", "Outros"];

export const mockItems: LostItem[] = [
  {
    id: "1",
    title: "Carteira preta",
    category: "Documentos",
    location: "Biblioteca - Mesa 12",
    date: "14/04/2026",
    description: "Carteira de couro preta com documentos universitários e alguns cartões bancários.",
    contact: "achados@campus.edu",
    status: "Aguardando devolução",
    reportedBy: "Marina Lopes",
    accentColor: "#2563EB",
  },
  {
    id: "2",
    title: "Fone Bluetooth",
    category: "Eletrônicos",
    location: "Bloco B - Laboratório 03",
    date: "13/04/2026",
    description: "Fone sem fio branco encontrado próximo ao computador da bancada central.",
    contact: "blocoB@campus.edu",
    status: "Aguardando devolução",
    reportedBy: "Lucas Silva",
    accentColor: "#7C3AED",
  },
  {
    id: "3",
    title: "Caderno espiral azul",
    category: "Materiais",
    location: "Cantina",
    date: "12/04/2026",
    description: "Caderno universitário azul com anotações de cálculo e etiqueta no verso.",
    contact: "cantina@campus.edu",
    status: "Em triagem",
    reportedBy: "João Pedro",
    accentColor: "#0F766E",
  },
  {
    id: "4",
    title: "Chaveiro com 3 chaves",
    category: "Acessórios",
    location: "Estacionamento sul",
    date: "11/04/2026",
    description: "Chaveiro metálico com chave de carro e duas chaves menores sem identificação.",
    contact: "portaria@campus.edu",
    status: "Devolvido",
    reportedBy: "Ana Beatriz",
    accentColor: "#EA580C",
  },
];

