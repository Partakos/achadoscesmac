import { describe, expect, it } from "vitest";

import { itemSchema, loginSchema } from "../lib/validation/forms";

describe("loginSchema", () => {
  it("aceita credenciais válidas", () => {
    const result = loginSchema.safeParse({
      email: "aluno@faculdade.edu",
      password: "123456",
    });

    expect(result.success).toBe(true);
  });

  it("rejeita e-mail inválido", () => {
    const result = loginSchema.safeParse({
      email: "aluno-sem-email",
      password: "123456",
    });

    expect(result.success).toBe(false);
  });
});

describe("itemSchema", () => {
  it("aceita um cadastro completo", () => {
    const result = itemSchema.safeParse({
      title: "Carteira preta",
      category: "Documentos",
      location: "Biblioteca",
      description: "Carteira encontrada próxima à saída principal.",
      contact: "(81) 99999-9999",
      date: "14/04/2026",
    });

    expect(result.success).toBe(true);
  });

  it("rejeita descrição curta", () => {
    const result = itemSchema.safeParse({
      title: "Item",
      category: "Outros",
      location: "Bloco A",
      description: "Pouco",
      contact: "12345678",
      date: "14/04/2026",
    });

    expect(result.success).toBe(false);
  });
});

