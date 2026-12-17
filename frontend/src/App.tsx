import { BrowserRouter, Routes, Route } from "react-router-dom";
import { ThemeProvider } from "./context/ThemeContext";
import Sidebar from "./components/Sidebar";
import Dashboard from "./pages/Dashboard";
import EmailList from "./pages/EmailList";
import EmailDetail from "./pages/EmailDetail";
import Analytics from "./pages/Analytics";
import Settings from "./pages/Settings";

export default function App() {
  return (
    <ThemeProvider>
      <BrowserRouter>
        <div className="flex min-h-screen bg-slate-50 dark:bg-slate-950">
          <Sidebar />
          <main className="flex-1 p-6 overflow-x-hidden">
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/emails" element={<EmailList title="All Emails" />} />
              <Route path="/phishing" element={<EmailList title="Phishing Detection" fixedLabel="Phishing" />} />
              <Route path="/spam" element={<EmailList title="Spam Detection" fixedLabel="Spam" />} />
              <Route path="/urgent" element={<EmailList title="Urgent Emails" fixedUrgency="Urgent" />} />
              <Route path="/emails/:id" element={<EmailDetail />} />
              <Route path="/analytics" element={<Analytics />} />
              <Route path="/settings" element={<Settings />} />
            </Routes>
          </main>
        </div>
      </BrowserRouter>
    </ThemeProvider>
  );
}
