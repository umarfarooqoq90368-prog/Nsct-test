import React, { useEffect, useState } from "react"
import { 
  Card, Col, Row, Typography, 
  Button, Dropdown, Select, Menu, 
  Table, TableRow, TableCell, TableHead,
  Alert, Spinner, Badge
} from "antd"
import { UseQuery, UseMutation } from "@tanstack/react-query"
import { 
  Shield, Building, FolderText, 
  GraduationCap, BarChart, 
  List, User, Settings, 
  FileUpload, Clipboard, 
  Bell, Eye, Trash, CheckCircle,
  Warning, ExclamationCircle
} from "lucide-react"
import { API_BASE_URL } from "../utils/api"
import "./AdminDashboard.css"

interface University {
  id: number
  name: string
  short_name: string
  type: string
  classification: string
  is_active: boolean
}

interface Department {
  id: number
  name: string
  code: string
  university_name: string
}

interface Program {
  id: number
  major: string
  degree_type: string
  degree_level: string
  name: string
  short_name: string
}

interface Subject {
  id: number
  name: string
  code: string
  program_name: string
}

interface ExaminationStats {
  total_exams: number
  completed_exams: number
  average_score: number
  pass_rate: number
}

interface StudentExam {
  id: number
  student_name: string
  exam_type: string
  part: string
  status: string
  start_time: string
  score: number
  percentage: number
}

interface PendingEvaluation {
  id: number
  student_name: string
  scenario_name: string
  prompt_text: string
  word_count: number
  total_score: number
  status: string
}

interface AiQuestion {
  id: number
  subject_name: string
  difficulty: string
  cognitive_level: string
  status: string
  is_approved: boolean
}

const AdminDashboard: React.FC = () => {
  const [currentUser, setCurrentUser] = useState<any>(null)
  const [selectedTab, setSelectedTab] = useState<string>('dashboard')
  const [confirmModal, setConfirmModal] = useState<{ show: boolean; id: any; action: string }>({ show: false, id: null, action: '' })
  const queryClient = useQueryClient()

  // Check authentication and role
  useEffect(() => {
    const checkAuth = async () => {
      try {
        const res = await fetch(`${API_BASE_URL}/api/auth/me`, {
          credentials: "include",
        })
        const data = await res.json()
        if (data.success) {
          setCurrentUser(data.user)
        } else {
          window.location.href = "/login"
        }
      } catch (error) {
        window.location.href = "/login"
      }
    }
    checkAuth()
  }, [])

  // Tab navigation
  const tabs = [
    { label: 'Dashboard', key: 'dashboard' },
    { label: 'Universities', key: 'universities' },
    { label: 'Departments', key: 'departments' },
    { label: 'Programs', key: 'programs' },
    { label: 'Subjects', key: 'subjects' },
    { label: 'Syllabus', key: 'syllabus' },
    { label: 'Questions', key: 'questions' },
    { label: 'Examinations', key: 'exams' },
    { label: 'Evaluations', key: 'evaluations' },
    { label: 'Analytics', key: 'analytics' },
  ]

  // Load data based on tab
  const [tabData, setTabData] = useState<any>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const loadTabData = async () => {
      if (!currentUser) return
      
      setLoading(true)
      try {
        const userRole = currentUser.role
        
        // Fetch data based on role and selected tab
        let data = null
        
        if (userRole === 'super_admin') {
          // Super admin sees all data
          switch (selectedTab) {
            case 'universities':
              const uniRes = await fetch(`${API_BASE_URL}/api/universities/`, {
                credentials: "include",
              })
              data = await uniRes.json()
              break
            case 'departments':
              const deptRes = await fetch(`${API_BASE_URL}/api/departments/`, {
                credentials: "include",
              })
              data = await deptRes.json()
              break
            case 'programs':
              const progRes = await fetch(`${API_BASE_URL}/api/programs/`, {
                credentials: "include",
              })
              data = await progRes.json()
              break
            case 'subjects':
              const subjRes = await fetch(`${API_BASE_URL}/api/subjects/`, {
                credentials: "include",
              })
              data = await subjRes.json()
              break
            case 'evaluations':
              const evalRes = await fetch(`${API_BASE_URL}/api/prompts/evaluations/`, {
                credentials: "include",
              })
              data = await evalRes.json()
              break
            case 'analytics':
              const analyRes = await fetch(`${API_BASE_URL}/api/analytics/university/`, {
                credentials: "include",
              })
              data = await analyRes.json()
              break
          }
        } else if (userRole === 'university_admin') {
          // University admin sees only their university data
          const uniName = currentUser.university_name || currentUser.university
          
          switch (selectedTab) {
            case 'dashboard':
              const dashRes = await fetch(`${API_BASE_URL}/api/analytics/university/`, {
                credentials: "include",
              })
              data = await dashRes.json()
              break
            case 'universities':
              // University admins can see all universities but filtered
              const uniRes = await fetch(`${API_BASE_URL}/api/universities/`, {
                credentials: "include",
              })
              data = await uniRes.json()
              break
            case 'evaluations':
              const evalRes = await fetch(`${API_BASE_URL}/api/prompts/evaluations/`, {
                credentials: "include",
              })
              data = await evalRes.json()
              break
          }
        }

        if (data && data.success) {
          setTabData(data)
        }
      } catch (error: any) {
        console.error("Failed to load tab data:", error)
      } finally {
        setLoading(false)
      }
    }

    loadTabData()
  }, [selectedTab, currentUser])

  // Handle row action (approve/reject)
  const handleRowAction = (id: any, action: string) => {
    setConfirmModal({ show: true, id, action })
  }

  const confirmAction = async () => {
    const { show, id, action: act } = confirmModal
    if (!show) return
    
    setConfirmModal({ show: false, id: null, action: '' })
    
    try {
      const res = await fetch(`${API_BASE_URL}/api/admin/confirm-action/`, {
        method: "POST",
        credentials: "include",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ id, action: act }),
      })
      const data = await res.json()
      if (data.success) {
        queryClient.invalidateQueries({ queryKey: ['admin-data'] })
        // Refresh the current tab
        const currentTabKey = Object.keys(tabs.find(t => t.key === selectedTab) || {}).pop()
        // Reload by re-fetching
        window.location.reload()
      } else {
        alert(data.error || "Action failed")
      }
    } catch (error) {
      alert("Failed to perform action")
    }
  }

  if (loading || !currentUser) {
    return <div className="center"><Spinner size="large" /></div>
  }

  if (!tabData) {
    return <div>Loading dashboard...</div>
  }

  return (
    <div className="admin-dashboard">
      <header className="admin-header">
        <div className="header-left">
          <h1>
            <Shield className="icon" /> NSCT AI Platform
          </h1>
          <Typography.Paragraph>Welcome, {currentUser.get_full_name || currentUser.username}</Typography.Paragraph>
        </div>
        <div className="header-right">
          <Badge type="dot" dot />
          <Dropdown>
            <DropdownTrigger>Profile</DropdownTrigger>
            <DropdownMenu>
              <Dropdown.Item onClick={() => alert('View Profile')}>Profile</Dropdown.Item>
              <Dropdown.Item onClick={() => alert('Settings')}>Settings</Dropdown.Item>
              <Dropdown.Divider />
              <Dropdown.Item onClick={() => window.location.href = '/logout'}>Logout</Dropdown.Item>
            </DropdownMenu>
          </Dropdown>
        </div>
      </header>

      <div className="main-content">
        {/* Sidebar */}
        <aside className="sidebar">
          <div className="sidebar-header">
            <h3>Navigation</h3>
          </div>
          <nav>
            <ul>
              {tabs.map((tab) => {
                // Check if user has access to this tab
                const hasAccess = 
                  currentUser.role === 'super_admin' ||
                  (currentUser.role === 'university_admin' && tab.key !== 'universities') ||
                  (currentUser.role === 'student' && tab.key === 'dashboard')
                
                const isActive = selectedTab === tab.key
                
                return (
                  <li key={tab.key} className={isActive ? 'active' : ''}>
                    <a 
                      onClick={() => setSelectedTab(tab.key)}
                      className={isActive ? 'nav-link active' : 'nav-link'}
                    >
                      <tab.icon />
                      <span>{tab.label}</span>
                    </a>
                  </li>
                )
              })}
            </ul>
          </nav>
        </aside>

        {/* Main Content */}
        <main className="main-content-area">
          <div className="page-header">
            <h2>{tabs.find(t => t.key === selectedTab)?.label || 'Dashboard'}</h2>
            <Typography.Paragraph>Administration Panel</Typography.Paragraph>
          </div>

          {/* Tab Content */}
          {selectedTab === 'dashboard' && (
            <div className="dashboard-stats">
              {currentUser.role === 'super_admin' && tabData.aggregates && (
                <div className="stat-card">
                  <Typography.Paragraph><strong>Total Students:</strong> {tabData.aggregates.total_students}</Typography.Paragraph>
                  <Typography.Paragraph><strong>Total Exams:</strong> {tabData.aggregates.total_examinations}</Typography.Paragraph>
                  <Typography.Paragraph><strong>Average Percentage:</strong> {tabData.aggregates.average_percentage.toFixed(2)}%</Typography.Paragraph>
                  <Typography.Paragraph><strong>Top Performers:</strong> {tabData.aggregates.top_performers?.length || 0}</Typography.Paragraph>
                </div>
              )}
              
              {currentUser.role === 'university_admin' && tabData.aggregates && (
                <div className="stat-card">
                  <Typography.Paragraph><strong>Students:</strong> {tabData.aggregates.total_students}</Typography.Paragraph>
                  <Typography.Paragraph><strong>Exams:</strong> {tabData.aggregates.total_examinations}</Typography.Paragraph>
                </div>
              )}
            </div>
          )}

          {selectedTab === 'universities' && (
            <UniversitiesTable data={tabData.universities || []} onDelete={handleRowAction} userRole={currentUser.role} />
          )}

          {selectedTab === 'departments' && (
            <DepartmentsTable data={tabData.departments || []} onDelete={handleRowAction} userRole={currentUser.role} />
          )}

          {selectedTab === 'programs' && (
            <ProgramsTable data={tabData.programs || []} onDelete={handleRowAction} userRole={currentUser.role} />
          )}

          {selectedTab === 'subjects' && (
            <SubjectsTable data={tabData.subjects || []} onDelete={handleRowAction} userRole={currentUser.role} />
          )}

          {selectedTab === 'syllabus' && (
            <SyllabusManagement data={tabData.syllabusUploads || []} userRole={currentUser.role} />
          )}

          {selectedTab === 'questions' && (
            <QuestionsManagement data={tabData.questions || []} onAction={handleRowAction} userRole={currentUser.role} />
          )}

          {selectedTab === 'exams' && (
            <ExaminationsTable data={tabData.examinations || []} userRole={currentUser.role} />
          )}

          {selectedTab === 'evaluations' && (
            <EvaluationsTable data={tabData.evaluations || []} userRole={currentUser.role} />
          )}

          {selectedTab === 'analytics' && (
            <UniversityAnalytics data={tabData.aggregates} userRole={currentUser.role} />
          )}
        </main>
      </div>
    </div>
  )
}

export default AdminDashboard

interface UniversityTableRow {
  id: number
  name: string
  short_name: string
  type: string
  classification: string
  is_active: boolean
  actions?: React.ReactNode
}

interface DepartmentTableRow {
  id: number
  name: string
  code: string
  university_name: string
  actions?: React.ReactNode
}

interface ProgramTableRow {
  id: number
  major: string
  degree_type: string
  degree_level: string
  name: string
  short_name: string
  actions?: React.ReactNode
}

interface SubjectTableRow {
  id: number
  name: string
  code: string
  program_name: string
  actions?: React.ReactNode
}

interface SyllabusUploadRow {
  id: number
  title: string
  uploaded_by: string
  subject_name: string
  program: string
  section: string
  extraction_status: string
  actions?: React.ReactNode
}

interface QuestionRow {
  id: number
  question_text: string
  subject_name: string
  difficulty: string
  cognitive_level: string
  status: string
  is_approved: boolean
  actions?: React.ReactNode
}

interface ExamRow {
  id: number
  student_name: string
  exam_type: string
  part: string
  status: string
  start_time: string
  score: number
  percentage: number
}

interface EvaluationRow {
  id: number
  student_name: string
  scenario_name: string
  prompt_text: string
  word_count: number
  total_score: number
  status: string
}

interface UniversityAnalytics {
  total_students: number
  total_examinations: number
  average_percentage: number
  grade_distribution: Record<string, number>
  subject_performances: any[]
  top_performers: any[]
  weak_topics: any[]
}