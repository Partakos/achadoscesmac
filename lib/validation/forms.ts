import { z } from "zod";

export const loginSchema = z.object({
  email: z.string().email("Digite um e-mail válido."),
  password: z.string().min(6, "A senha deve ter pelo menos 6 caracteres."),
});

export const itemSchema = z.object({
  title: z.string().min(3, "Informe um nome para o item."),
  category: z.string().min(1, "Escolha uma categoria."),
  location: z.string().min(3, "Informe o local onde o item foi encontrado."),
  description: z.string().min(10, "Descreva melhor o item."),
  contact: z.string().min(8, "Informe um contato válido."),
  date: z.string().min(3, "Informe a data do achado."),
});

export type LoginFormValues = z.infer<typeof loginSchema>;
export type ItemFormValues = z.infer<typeof itemSchema>;

