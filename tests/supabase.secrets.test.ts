import { describe, expect, it } from "vitest";

const supabaseUrl = process.env.EXPO_PUBLIC_SUPABASE_URL;
const supabaseKey = process.env.EXPO_PUBLIC_SUPABASE_PUBLISHABLE_KEY;

describe("Supabase public configuration", () => {
  it("deve ter URL e chave pública configuradas", () => {
    expect(supabaseUrl).toBeTruthy();
    expect(supabaseKey).toBeTruthy();
    expect(supabaseUrl?.startsWith("https://")).toBe(true);
    expect(typeof supabaseKey).toBe("string");
  });

  it("deve conseguir acessar um endpoint público leve do projeto", async () => {
    const response = await fetch(`${supabaseUrl}/auth/v1/settings`, {
      method: "GET",
      headers: {
        apikey: supabaseKey as string,
      },
    });

    expect(response.ok).toBe(true);

    const data = (await response.json()) as { disable_signup?: boolean };
    expect(data).toBeTypeOf("object");
    expect("disable_signup" in data).toBe(true);
  });
});
