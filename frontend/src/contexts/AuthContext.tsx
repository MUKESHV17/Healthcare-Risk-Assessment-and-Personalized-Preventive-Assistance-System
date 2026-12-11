import * as React from "react";
import { createContext, useCallback, useContext, useEffect, useState } from "react";

import { setAppLanguage } from "@/i18n";
import {
  fetchMeApi,
  getStoredToken,
  loginApi,
  registerApi,
  setStoredToken,
  type UserProfile,
} from "@/lib/api";

interface AuthContextValue {
  user: UserProfile | null;
  token: string | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<UserProfile>;
  register: (payload: {
    name: string;
    email: string;
    password: string;
    age?: number;
    gender?: "Male" | "Female" | "Other";
    language?: "en" | "ta";
  }) => Promise<UserProfile>;
  logout: () => void;
  refreshUser: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<UserProfile | null>(null);
  const [token, setToken] = useState<string | null>(() => getStoredToken());
  const [loading, setLoading] = useState<boolean>(() => Boolean(getStoredToken()));

  const logout = useCallback(() => {
    setStoredToken(null);
    setToken(null);
    setUser(null);
  }, []);

  const refreshUser = useCallback(async () => {
    const currentToken = getStoredToken();
    if (!currentToken) {
      setLoading(false);
      return;
    }
    try {
      const profile = await fetchMeApi();
      setUser(profile);
      if (profile.language === "en" || profile.language === "ta") {
        setAppLanguage(profile.language);
      }
    } catch {
      logout();
    } finally {
      setLoading(false);
    }
  }, [logout]);

  useEffect(() => {
    void refreshUser();
  }, [refreshUser]);

  useEffect(() => {
    const handleUnauthorized = () => logout();
    window.addEventListener("medrisk:unauthorized", handleUnauthorized);
    return () =>
      window.removeEventListener("medrisk:unauthorized", handleUnauthorized);
  }, [logout]);

  const login = useCallback(async (email: string, password: string) => {
    const res = await loginApi({ email, password });
    setStoredToken(res.access_token);
    setToken(res.access_token);
    setUser(res.user);
    if (res.user.language === "en" || res.user.language === "ta") {
      setAppLanguage(res.user.language);
    }
    return res.user;
  }, []);

  const register = useCallback(
    async (payload: {
      name: string;
      email: string;
      password: string;
      age?: number;
      gender?: "Male" | "Female" | "Other";
      language?: "en" | "ta";
    }) => {
      const res = await registerApi(payload);
      setStoredToken(res.access_token);
      setToken(res.access_token);
      setUser(res.user);
      return res.user;
    },
    []
  );

  return (
    <AuthContext.Provider
      value={{ user, token, loading, login, register, logout, refreshUser }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth must be used within AuthProvider");
  }
  return ctx;
}
