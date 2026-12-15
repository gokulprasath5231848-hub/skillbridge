import { lazy, Suspense } from "react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { BrowserRouter, Route, Routes } from "react-router-dom";
import { AppShell } from "./layouts/AppShell";
import {
  ForgotPasswordPage,
  LoginPage,
  MfaVerifyPage,
  RegisterPage,
  ResetPasswordPage,
} from "./pages/AuthPages";
import { FoundationPage } from "./pages/FoundationPage";
import { ProfilePage } from "./pages/ProfilePage";

const DashboardPage = lazy(() =>
  import("./pages/DashboardPage").then((m) => ({ default: m.DashboardPage }))
);
const SkillDnaPage = lazy(() =>
  import("./pages/SkillDnaPage").then((m) => ({ default: m.SkillDnaPage }))
);
const DsaExplorerPage = lazy(() =>
  import("./pages/DsaExplorerPage").then((m) => ({ default: m.DsaExplorerPage }))
);
const DsaTopicDetailPage = lazy(() =>
  import("./pages/DsaTopicDetailPage").then((m) => ({ default: m.DsaTopicDetailPage }))
);
const MyRoadmapPage = lazy(() =>
  import("./pages/MyRoadmapPage").then((m) => ({ default: m.MyRoadmapPage }))
);
const DailyMissionsPage = lazy(() =>
  import("./pages/DailyMissionsPage").then((m) => ({ default: m.DailyMissionsPage }))
);
const CompetitiveTrackerPage = lazy(() =>
  import("./pages/CompetitiveTrackerPage").then((m) => ({ default: m.CompetitiveTrackerPage }))
);
const AdminPage = lazy(() =>
  import("./pages/AdminPage").then((m) => ({ default: m.AdminPage }))
);

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 30_000,
      refetchOnWindowFocus: false,
    },
  },
});

export function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <AppShell>
          <Suspense
            fallback={
              <p className="font-mono text-xs text-[var(--text-secondary)]">
                Loading workspace...
              </p>
            }
          >
            <Routes>
              <Route path="/" element={<FoundationPage />} />
              <Route path="/dashboard" element={<DashboardPage />} />
              <Route path="/login" element={<LoginPage />} />
              <Route path="/register" element={<RegisterPage />} />
              <Route path="/forgot-password" element={<ForgotPasswordPage />} />
              <Route path="/reset-password" element={<ResetPasswordPage />} />
              <Route path="/mfa-verify" element={<MfaVerifyPage />} />
              <Route path="/profile" element={<ProfilePage />} />
              <Route path="/skill-dna" element={<SkillDnaPage />} />
              <Route path="/dsa" element={<DsaExplorerPage />} />
              <Route path="/dsa/topics/:topicId" element={<DsaTopicDetailPage />} />
              <Route path="/roadmap" element={<MyRoadmapPage />} />
              <Route path="/missions" element={<DailyMissionsPage />} />
              <Route path="/competitive" element={<CompetitiveTrackerPage />} />
              <Route path="/admin" element={<AdminPage />} />
            </Routes>
          </Suspense>
        </AppShell>
      </BrowserRouter>
    </QueryClientProvider>
  );
}

export default App;
