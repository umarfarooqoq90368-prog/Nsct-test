import React, { useEffect, useState } from "react"
import { Button, Card, Row, Col } from "react-bootstrap"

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

  useEffect(() => {
    // Mock data - in production, fetch from API
    const mockExams: StudentExamResult[] = [
      {
        examination_id: 1,
        part: "A",
        exam_type: "Midterm",
        status: "Completed",
        score: 85,
        percentage: 85,
        correct_count: 17,
        total_questions: 20,
        started_at: "2024-01-15",
        completed_at: "2024-01-15",
      },
      {
        examination_id: 2,
        part: "B",
        exam_type: "Final",
        status: "Completed",
        score: 92,
        percentage: 92,
        correct_count: 23,
        total_questions: 25,
        started_at: "2024-03-10",
        completed_at: "2024-03-10",
      },
    ]
    setExams(mockExams)
  }, [studentId])

  return (
    <div>
      <h2>Previous Tests</h2>
      <Card>
        <Card.Header>Exam History</Card.Header>
        <Card.Body>
          {exams.map((exam) => (
            <div key={exam.examination_id} className="mb-3">
              <Row>
                <Col md={6}>
                  <strong>{exam.exam_type} - Part {exam.part}</strong>
                </Col>
                <Col md={3}>
                  {exam.score}/{exam.total_questions}
                </Col>
                <Col md={3}>
                  {exam.percentage}%
                </Col>
              </Row>
              <p>Status: {exam.status}</p>
              <p>Correct: {exam.correct_count}/{exam.total_questions}</p>
              <p>Taken on: {exam.started_at}</p>
            </div>
          ))}
          {exams.length === 0 && <p>No previous tests found.</p>}
        </Card.Body>
      </Card>
    </div>
  )
}

export default PreviousTestsPage