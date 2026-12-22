import React from 'react';
import { BrowserRouter, HashRouter, Navigate, Route, Routes, useLocation } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import { ThemeProvider } from './context/ThemeContext';
import { WorkspaceLayout } from './components/WorkspaceLayout';
import { publicDemo } from './lib/publicDemo';
import { LandingPage } from './pages/LandingPage';
const ChatWorkspacePage = React.lazy(() => import('./pages/ChatWorkspacePage').then(m => ({ default: m.ChatWorkspacePage })));
const KnowledgeExplorerPage = React.lazy(() => import('./pages/KnowledgeExplorerPage').then(m => ({ default: m.KnowledgeExplorerPage })));
const KnowledgeManagementPage = React.lazy(() => import('./pages/KnowledgeManagementPage').then(m => ({ default: m.KnowledgeManagementPage })));
const AnalyticsDashboardPage = React.lazy(() => import('./pages/AnalyticsDashboardPage').then(m => ({ default: m.AnalyticsDashboardPage })));
const KnowledgeGapsPage = React.lazy(() => import('./pages/KnowledgeGapsPage').then(m => ({ default: m.KnowledgeGapsPage })));
const TestingPlaygroundPage = React.lazy(() => import('./pages/TestingPlaygroundPage').then(m => ({ default: m.TestingPlaygroundPage })));
const SettingsPage = React.lazy(() => import('./pages/SettingsPage').then(m => ({ default: m.SettingsPage })));

function ResetScroll() {
  const { pathname } = useLocation();
  React.useLayoutEffect(() => {
    window.scrollTo({ top: 0, behavior: 'instant' });
  }, [pathname]);
  return null;
}

export const App: React.FC = () => {
  if (publicDemo) {
    return <ThemeProvider>
      <HashRouter>
        <ResetScroll />
        <React.Suspense fallback={<div role="status" className="p-8 text-center">Loading…</div>}>
          <Routes>
            <Route path="/" element={<LandingPage />} />
            <Route path="/explorer" element={<KnowledgeExplorerPage />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </React.Suspense>
      </HashRouter>
    </ThemeProvider>;
  }
  return (
    <ThemeProvider>
      <AuthProvider>
        <BrowserRouter>
          <ResetScroll />
          <React.Suspense fallback={<div role="status" className="p-8 text-center">Loading…</div>}>
          <Routes>
            <Route path="/" element={<LandingPage />} />
            <Route element={<WorkspaceLayout />}>
              <Route path="/chat" element={<ChatWorkspacePage />} />
              <Route path="/explorer" element={<KnowledgeExplorerPage />} />
              <Route path="/admin/knowledge" element={<KnowledgeManagementPage />} />
              <Route path="/admin/analytics" element={<AnalyticsDashboardPage />} />
              <Route path="/admin/gaps" element={<KnowledgeGapsPage />} />
              <Route path="/admin/playground" element={<TestingPlaygroundPage />} />
              <Route path="/settings" element={<SettingsPage />} />
            </Route>
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
          </React.Suspense>
        </BrowserRouter>
      </AuthProvider>
    </ThemeProvider>
  );
};

export default App;
