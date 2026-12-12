import React, { useEffect, useState } from "react"
import { Button, Card, Col, Row, Typography, Badge, Spinner } from "antd"
import { UseQuery } from "@tanstack/react-query"
import { Globe, Lock, Clock, GraduationCap, ShieldCheck } from "lucide-react"
import "./ExamInstructions.css"

interface ExamInfo {
  exam_type: string
  part: string
  duration_minutes: number
  total_questions: number
  section_i_marks: number
  section_ii_marks: number
}

const ExamInstructionsPage: React.FC = () => {
  const [examInfo, setExamInfo] = useState<ExamInfo | null>(null)
  const [loading, setLoading] = useState(true)

  // Fetch exam configuration
  useEffect(() => {
    const loadExamInfo = async () => {
      try {
        const res = await fetch("/api/examinations/start/?part=part_a&exam_type=mock")
        const data = await res.json()
        setExamInfo({
          exam_type: data.exam_type,
          part: data.part,
          duration_minutes: data.duration_minutes,
          total_questions: data.questions_available,
          section_i_marks: data.section_i_marks,
          section_ii_marks: data.section_ii_marks,
        })
      } catch (error) {
        console.error("Failed to load exam info:", error)
      } finally {
        setLoading(false)
      }
    }

    loadExamInfo()
  }, [])

  if (loading) {
    return <div className="center"><Spinner size="large" /></div>
  }

  if (!examInfo) {
    return <div className="center">Exam configuration not found</div>
  }

  const { duration_minutes, total_questions, section_i_marks, section_ii_marks } = examInfo

  return (
    <div className="exam-instructions-page">
      <header className="page-header">
        <h1>
          <Globe size="lg" /> Online NSCT Examination
        </h1>
      </header>

      <div className="container">
        <Card className="exam-card">
          <Card.Header>
            <Typography.Title3>Examination Instructions</Typography.Title3>
          </Card.Header>

          <Card.Body>
            <Typography.Paragraph>
              <Badge type="info">
                {exam_info.part.toUpperCase()} Examination
              </Badge>
            </Typography.Paragraph>

            <Typography.Paragraph>
              <strong>Duration:</strong> {duration_minutes} minutes
            </Typography.Paragraph>

            <Typography.Paragraph>
              <strong>Total Questions:</strong> {total_questions}
            </Typography.Paragraph>

            <Typography.Paragraph>
              <strong>Section I (Computing Core):</strong> {section_i_marks} marks (75%)
            </Typography.Paragraph>

            <Typography.Paragraph>
              <strong>Section II (Domain Core):</strong> {section_ii_marks} marks (25%)
            </Typography.Paragraph>

            <Typography.Paragraph>
              <strong>Question Format:</strong> Multiple Choice Questions (MCQ)
            </Typography.Paragraph>

            <Typography.Paragraph>
              <strong>Answer Format:</strong> Four options (A, B, C, D) with one correct answer
            </Typography.Paragraph>

            <Typography.Paragraph>
              <strong>Marking:</strong> Equal marks per question, no negative marking
            </Typography.Paragraph>

            <Typography.Paragraph>
              <strong>Navigation:</strong> Previous, Next, and Question palette navigation
            </Typography.Paragraph>

            <Typography.Paragraph>
              <strong>Auto-save:</strong> Answers are saved automatically every 10 seconds
            </Typography.Paragraph>

            <Typography.Paragraph>
              <strong>Submission:</strong> Automatic submission on expiry or manual submission
            </Typography.Paragraph>
          </Card.Body>

          <Card.Footer>
            <Button
              primary
              onClick={() => window.location.href="/dashboard/full-exam"}
              style={{ width: "100%" }}
            >
              Start Examination
            </Button>
          </Card.Footer>
        </Card>
      </div>
    </div>
  )
}

export default ExamInstructionsPage