import { useQuery, useQueryClient } from "@tanstack/react-query";
import { fetchMe, logoutUser, UserMe } from "../services/api";

export function useAuth() {
  const queryClient = useQueryClient();
  const { data: user, isLoading } = useQuery<UserMe | null>({
    queryKey: ["auth", "me"],
    queryFn: async () => {
      try {
        return await fetchMe();
      } catch {
        return null;
      }
    },
    retry: false,
    staleTime: 60_000,
  });

  const signOut = async () => {
    try {
      await logoutUser();
    } finally {
      queryClient.setQueryData(["auth", "me"], null);
    }
  };

  return {
    user: user ?? null,
    isLoading,
    signOut,
  };
}
