import { describe, expect, it, vi } from "vitest";

import { buildStoredItem, getTopCategory, getTopLocation } from "../lib/items";

describe("buildStoredItem", () => {
  it("normaliza um novo cadastro para o formato exibido nas telas", () => {
    vi.spyOn(Date, "now").mockReturnValue(1713080000000);

    const item = buildStoredItem(
      {
        title: "  Mochila azul  ",
        category: "Materiais",
        location: "  Biblioteca - mesa 4 ",
        date: "14/04/2026",
        description: "  Mochila com cadernos e estojo.  ",
        contact: "  aluno@faculdade.edu  ",
      },
      "Ana Clara",
    );

    expect(item).toMatchObject({
      id: "1713080000000",
      title: "Mochila azul",
      category: "Materiais",
      location: "Biblioteca - mesa 4",
      date: "14/04/2026",
      description: "Mochila com cadernos e estojo.",
      contact: "aluno@faculdade.edu",
      status: "Aguardando devolução",
      reportedBy: "Ana Clara",
    });
  });
});

describe("item summaries", () => {
  it("calcula a categoria predominante", () => {
    const category = getTopCategory([
      { id: "1", title: "A", category: "Documentos", location: "Biblioteca", date: "1", description: "x", contact: "y", status: "Aguardando devolução", reportedBy: "A", accentColor: "#111" },
      { id: "2", title: "B", category: "Documentos", location: "Bloco B", date: "1", description: "x", contact: "y", status: "Aguardando devolução", reportedBy: "A", accentColor: "#111" },
      { id: "3", title: "C", category: "Eletrônicos", location: "Bloco B", date: "1", description: "x", contact: "y", status: "Aguardando devolução", reportedBy: "A", accentColor: "#111" },
    ]);

    expect(category).toBe("Documentos");
  });

  it("calcula o local predominante considerando o prefixo do local", () => {
    const location = getTopLocation([
      { id: "1", title: "A", category: "Documentos", location: "Biblioteca - Mesa 1", date: "1", description: "x", contact: "y", status: "Aguardando devolução", reportedBy: "A", accentColor: "#111" },
      { id: "2", title: "B", category: "Documentos", location: "Biblioteca - Mesa 4", date: "1", description: "x", contact: "y", status: "Aguardando devolução", reportedBy: "A", accentColor: "#111" },
      { id: "3", title: "C", category: "Eletrônicos", location: "Cantina", date: "1", description: "x", contact: "y", status: "Aguardando devolução", reportedBy: "A", accentColor: "#111" },
    ]);

    expect(location).toBe("Biblioteca");
  });
});

