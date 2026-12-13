import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { BrowserRouter as Router, Routes, Route } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import "react-bootstrap/css/bootstrap.min.css";
const queryClient = new QueryClient();
import LandingPage from "./pages/LandingPage";
import RegisterPage from "./pages/auth/RegisterPage";
import LoginPage from "./pages/auth/LoginPage";
import ForgotPasswordPage from "./pages/auth/ForgotPasswordPage";
import StudentDashboard from "./pages/student/Dashboard";
import StudyCenter from "./pages/study-center/StudyCenter";
import SubjectDetails from "./pages/study-center/SubjectDetails";
import MCPQPractice from "./pages/mcq-practice/MCQPractice";
import ExaminationPage from "./pages/examination/ExaminationPage";
import PartBExamPage from "./pages/examination/PartBExamPage";
import ResultsPage from "./pages/results/ResultsPage";
import PreviousTests from "./pages/previous-tests/PreviousTests";
import AITutor from "./pages/ai-tutor/AITutor";
import PerformanceAnalytics from "./pages/analytics/PerformanceAnalytics";
import StudentProfile from "./pages/profile/StudentProfile";
import SettingsPage from "./pages/settings/SettingsPage";
import AdminDashboard from "./pages/admin/AdminDashboard";
function App() {
    return (_jsx(Router, { basename: "/Nsct-test", children: _jsx(QueryClientProvider, { client: queryClient, children: _jsxs(Routes, { children: [_jsx(Route, { path: "/", element: _jsx(LandingPage, {}) }), _jsx(Route, { path: "/register", element: _jsx(RegisterPage, {}) }), _jsx(Route, { path: "/login", element: _jsx(LoginPage, {}) }), _jsx(Route, { path: "/forgot-password", element: _jsx(ForgotPasswordPage, {}) }), _jsx(Route, { path: "/dashboard", element: _jsx(StudentDashboard, {}) }), _jsx(Route, { path: "/study-center", element: _jsx(StudyCenter, {}) }), _jsx(Route, { path: "/subject/:subjectId", element: _jsx(SubjectDetails, {}) }), _jsx(Route, { path: "/mcp-practice", element: _jsx(MCPQPractice, {}) }), _jsx(Route, { path: "/full-exam", element: _jsx(ExaminationPage, {}) }), _jsx(Route, { path: "/part-b-exam", element: _jsx(PartBExamPage, {}) }), _jsx(Route, { path: "/results", element: _jsx(ResultsPage, {}) }), _jsx(Route, { path: "/previous-tests", element: _jsx(PreviousTests, {}) }), _jsx(Route, { path: "/ai-tutor", element: _jsx(AITutor, {}) }), _jsx(Route, { path: "/analytics", element: _jsx(PerformanceAnalytics, {}) }), _jsx(Route, { path: "/profile", element: _jsx(StudentProfile, {}) }), _jsx(Route, { path: "/settings", element: _jsx(SettingsPage, {}) }), _jsx(Route, { path: "/admin", element: _jsx(AdminDashboard, {}) })] }) }) }));
}
export default App;
