import React, { useEffect, useState } from "react"
import { 
  Button, Card, Col, Row, Typography, 
  Badge, Table, Spin
} from "antd"
import { UseQuery } from "@tanstack/react-query"
import { 
  History, 
  Loading,
  Alert
} from "lucide-react"
import "./PreviousTests.css"

interface StudentExamResult {
  examination_id: number
  part: string
  exam_type: string
  status: string
  score: number
  percentage: number
  correct_count: number
  total_questions: number
  started_at: string
  completed_at: string | null
}

interface PreviousTestsPageProps {
  studentId?: number
}

const PreviousTestsPage: React.FC<PreviousTestsPageProps> = ({ studentId }) => {
  const [exams, setExams] = useState<StudentExamResult[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  // Fetch examination history
  useEffect(() => {
    const fetchExamHistory = async () => {
      try {
        let url = "/api/examinations/status/"
        if (studentId) {
          url += `?student_id=${studentId}`
        }
        
        const res = await fetch(url)
        const data = await res.json()
        
        // Handle different response formats
        let examList = []
        
        if (data && Array.isArray(data)) {
          examList = data
        } else if (data && data.examinations) {
          examList = data.examinations
        } else if (data && data.length) {
          examList = data
        }
        
        setExams(examList.map((exam: any) => ({
          examination_id: exam.examination_id || exam.id,
          part: exam.part || "part_a",
          exam_type: exam.exam_type || "mock",
          status: exam.status || "completed",
          score: exam.score || 0,
          percentage: exam.percentage || 0,
          correct_count: exam.correct_count || 0,
          total_questions: exam.total_questions || 0,
          started_at: exam.started_at || "",
          completed_at: exam.completed_at || null,
        })))
      } catch (error: any) {
        console.error("Failed to fetch exam history:", error)
        setError(error.message || "Failed to load examination history")
      } finally {
        setLoading(false)
      }
    }

    fetchExamHistory()
  }, [studentId])

  if (loading) {
    return <div className="center"><Spinner size="large" /></div>
  }

  if (error) {
    return <div className="center">
      <Alert title="Error" content={error} />
    </div>
  }

  if (exams.length === 0) {
    return (
      <div className="center" style={{ padding: "40px" }}>
        <Loading size="large" />{" "}
        No examination history found. Start your first examination to see results here.
      </div>
    )
  }

  return (
    <div className="previous-tests-page">
      <header className="tests-header">
        <Card>
          <Card.Header>
            <Typography.Title3>Examination History</Typography.Title3>
          </Card.Header>
          <Card.Body>
            <Typography.Paragraph>
              View all completed and in-progress examinations
            </Typography.Paragraph>
          </Card.Body>
        </Card>
      </header>

      <main className="tests-main">
        <Table
          dataSource={exams}
          columns={[
            {
              title: "Exam ID",
              dataIndex: "examination_id",
              width: "80px",
              render: (text: any) => text || "-",
            },
            {
              title: "Part",
              dataIndex: "part",
              render: (text: any) => text ? text.replace("_", " ").toUpperCase() : "-",
            },
            {
              title: "Type",
              dataIndex: "exam_type",
              render: (text: any) => text || "-",
            },
            {
              title: "Status",
              dataIndex: "status",
              render: (text: any) => {
                if (text === "completed") {
                  return <Badge type="success">Completed</Badge>
                } else if (text === "in_progress" || text === "pending") {
                  return <Badge type="pending">In Progress</Badge>
                } else if (text === "expired") {
                  return <Badge type="error">Expired</Badge>
                }
                return text
              },
            },
            {
              title: "Score",
              dataIndex: "score",
              render: (text: any) => {
                return text !== null && text !== undefined ? text : "N/A"
              },
            },
            {
              title: "%",
              dataIndex: "percentage",
              render: (text: any) => {
                if (text !== null && text !== undefined) {
                  return `${text.toFixed(1)}%`
                }
                return "N/A"
              },
            },
            {
              title: "Correct",
              dataIndex: "correct_count",
              render: (text: any) => text || "0",
            },
            {
              title: "Total",
              dataIndex: "total_questions",
              render: (text: any) => text || "0",
            },
            {
              title: "Taken At",
              dataIndex: "started_at",
              render: (text: any) => {
                if (text) {
                  return new Date(text).toLocaleDateString()
                }
                return "-"
              },
            },
            {
              title: "Completed",
              dataIndex: "completed_at",
              render: (text: any) => {
                if (text) {
                  return new Date(text).toLocaleDateString()
                }
                "-"
              },
            },
          ]}
          loading={false}
        />
      </main>
    </div>
  )
}

export default PreviousTestsPage