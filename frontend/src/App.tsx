import React from "react"
import { BrowserRouter as Router, Routes, Route } from "react-router-dom"
import { QueryClient, QueryClientProvider } from "@tanstack/react-query"
import { FormProvider } from "react-hook-form"
import "react-bootstrap/css/bootstrap.min.css"

const queryClient = new QueryClient()

import LandingPage from "./pages/LandingPage"
import RegisterPage from "./pages/auth/RegisterPage"
import LoginPage from "./pages/auth/LoginPage"
import ForgotPasswordPage from "./pages/auth/ForgotPasswordPage"
import StudentDashboard from "./pages/student/Dashboard"
import StudyCenter from "./pages/study-center/StudyCenter"
import SubjectDetails from "./pages/study-center/SubjectDetails"
import MCPQPractice from "./pages/mcq-practice/MCQPractice"
import ExaminationPage from "./pages/examination/ExaminationPage"
import PartBExamPage from "./pages/examination/PartBExamPage"
import ResultsPage from "./pages/results/ResultsPage"
import PreviousTests from "./pages/previous-tests/PreviousTests"
import AITutor from "./pages/ai-tutor/AITutor"
import PerformanceAnalytics from "./pages/analytics/PerformanceAnalytics"
import StudentProfile from "./pages/profile/StudentProfile"
import SettingsPage from "./pages/settings/SettingsPage"
import AdminDashboard from "./pages/admin/AdminDashboard"

function App() {
  return (
    <Router basename="/Nsct-test">
      <QueryClientProvider client={queryClient}>
        <Routes>
          <Route path="/" element={<LandingPage />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/forgot-password" element={<ForgotPasswordPage />} />
          <Route path="/dashboard" element={<StudentDashboard />} />
          <Route path="/study-center" element={<StudyCenter />} />
          <Route path="/subject/:subjectId" element={<SubjectDetails />} />
          <Route path="/mcp-practice" element={<MCPQPractice />} />
          <Route path="/full-exam" element={<ExaminationPage />} />
          <Route path="/part-b-exam" element={<PartBExamPage />} />
          <Route path="/results" element={<ResultsPage />} />
          <Route path="/previous-tests" element={<PreviousTests />} />
          <Route path="/ai-tutor" element={<AITutor />} />
          <Route path="/analytics" element={<PerformanceAnalytics />} />
          <Route path="/profile" element={<StudentProfile />} />
          <Route path="/settings" element={<SettingsPage />} />
          <Route path="/admin" element={<AdminDashboard />} />
        </Routes>
      </QueryClientProvider>
    </Router>
  )
}

export default App