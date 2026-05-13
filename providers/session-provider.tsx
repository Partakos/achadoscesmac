import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import type { Session, User } from "@supabase/supabase-js";

import { isSupabaseConfigured, supabase } from "@/lib/supabase";

type SessionUser = {
  id: string;
  name: string;
  email: string;
};

type AuthCredentials = {
  email: string;
  password: string;
};

type RegisterResult = "signed_in" | "confirm_email";

type SessionContextValue = {
  user: SessionUser | null;
  session: Session | null;
  isLoading: boolean;
  login: (credentials: AuthCredentials) => Promise<void>;
  register: (credentials: AuthCredentials) => Promise<RegisterResult>;
  logout: () => Promise<void>;
};

const SessionContext = createContext<SessionContextValue | undefined>(undefined);

function buildNameFromEmail(email: string) {
  return email
    .split("@")[0]
    .replace(/[._-]/g, " ")
    .replace(/\w/g, (char) => char.toUpperCase());
}

function mapAuthUser(user: User | null): SessionUser | null {
  if (!user?.email) {
    return null;
  }

  const metadataName = typeof user.user_metadata?.name === "string"
    ? user.user_metadata.name
    : typeof user.user_metadata?.full_name === "string"
      ? user.user_metadata.full_name
      : null;

  return {
    id: user.id,
    name: metadataName || buildNameFromEmail(user.email),
    email: user.email,
  };
}

function mapAuthError(message: string) {
  const normalized = message.toLowerCase();

  if (normalized.includes("invalid login credentials")) {
    return "E-mail ou senha inválidos.";
  }

  if (normalized.includes("email not confirmed")) {
    return "Confirme o e-mail da conta no Supabase antes de entrar.";
  }

  if (normalized.includes("user already registered")) {
    return "Já existe uma conta com este e-mail. Tente entrar.";
  }

  if (normalized.includes("signup is disabled")) {
    return "O cadastro por e-mail está desativado no projeto do Supabase.";
  }

  if (normalized.includes("network")) {
    return "Não foi possível conectar ao Supabase. Verifique sua internet e as chaves públicas do projeto.";
  }

  return message;
}

export function SessionProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<SessionUser | null>(null);
  const [session, setSession] = useState<Session | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    if (!isSupabaseConfigured) {
      setIsLoading(false);
      return;
    }

    let isMounted = true;

    async function loadSession() {
      const { data, error } = await supabase.auth.getSession();

      if (!isMounted) {
        return;
      }

      if (error) {
        console.warn("Erro ao carregar sessão do Supabase:", error.message);
        setIsLoading(false);
        return;
      }

      setSession(data.session ?? null);
      setUser(mapAuthUser(data.session?.user ?? null));
      setIsLoading(false);
    }

    loadSession();

    const { data: subscription } = supabase.auth.onAuthStateChange((_event, nextSession) => {
      setSession(nextSession);
      setUser(mapAuthUser(nextSession?.user ?? null));
      setIsLoading(false);
    });

    return () => {
      isMounted = false;
      subscription.subscription.unsubscribe();
    };
  }, []);

  async function login(credentials: AuthCredentials) {
    if (!isSupabaseConfigured) {
      throw new Error("Configure EXPO_PUBLIC_SUPABASE_URL e EXPO_PUBLIC_SUPABASE_PUBLISHABLE_KEY antes de entrar.");
    }

    const { data, error } = await supabase.auth.signInWithPassword({
      email: credentials.email.trim(),
      password: credentials.password,
    });

    if (error) {
      throw new Error(mapAuthError(error.message));
    }

    setSession(data.session);
    setUser(mapAuthUser(data.user));
  }

  async function register(credentials: AuthCredentials): Promise<RegisterResult> {
    if (!isSupabaseConfigured) {
      throw new Error("Configure EXPO_PUBLIC_SUPABASE_URL e EXPO_PUBLIC_SUPABASE_PUBLISHABLE_KEY antes de cadastrar uma conta.");
    }

    const email = credentials.email.trim();
    const { data, error } = await supabase.auth.signUp({
      email,
      password: credentials.password,
      options: {
        data: {
          name: buildNameFromEmail(email),
        },
      },
    });

    if (error) {
      throw new Error(mapAuthError(error.message));
    }

    setSession(data.session ?? null);
    setUser(mapAuthUser(data.user));
    return data.session ? "signed_in" : "confirm_email";
  }

  async function logout() {
    const { error } = await supabase.auth.signOut();

    if (error) {
      throw new Error(mapAuthError(error.message));
    }

    setSession(null);
    setUser(null);
  }

  const value = useMemo(
    () => ({ user, session, isLoading, login, register, logout }),
    [user, session, isLoading],
  );

  return <SessionContext.Provider value={value}>{children}</SessionContext.Provider>;
}

export function useSession() {
  const context = useContext(SessionContext);

  if (!context) {
    throw new Error("useSession deve ser usado dentro de SessionProvider.");
  }

  return context;
}
