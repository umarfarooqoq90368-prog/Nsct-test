import React, { useEffect, useState } from "react"
import { 
  Button, Card, Col, Row, Typography, 
  Badge, Table,Tooltip
} from "antd"
import { UseQuery, UseMutation } from "@tanstack/react-query"
import { 
  BarChart, Bar, 
  Smile, Frown, 
  Loading, 
  History, 
  Eye, 
  Copy,
  Loading3Quarters
} from "lucide-react"
import "./Results.css"

interface QuestionResult {
  question_id: number
  question_text: string
  student_answer: string | null
  correct_answer: string
  is_correct: boolean | null
  option_a: string
  option_b: string
  option_c: string
  option_d: string
  explanation: string
}

interface ExaminationResult {
  examination_id: number
  score: number
  percentage: number
  correct_count: number
  total_questions: number
  part_a_score: number
  part_b_score: number
  part_a_max: number
  part_b_max: number
  status: string
  completed_at: string
  question_results: QuestionResult[]
}

interface ResultsPageProps {
  exam_id: number
  exam_token: string
  onRetry?: () => void
}

const ResultsPage: React.FC<ResultsPageProps> = ({ exam_id, exam_token, onRetry }) => {
  const [result, setResult] = useState<ExaminationResult | null>(null)
  const [loadingQuestions, setLoadingQuestions] = useState(true)
  const [showQuestionDetail, setShowQuestionDetail] = useState(false)
  const [currentQuestionIdx, setCurrentQuestionIdx] = useState(0)
  [showResults, setShowResults] = useState(false)

  // Fetch examination result
  useEffect(() => {
    const fetchResult = async () => {
      try {
        const res = await fetch(`/api/examinations/status/?examination_id=${exam_id}`)
        const data = await res.json()
        
        // If we get result data (score, etc.)
        if (data.percentage !== undefined) {
          setResult({
            examination_id: data.examination_id,
            score: data.score || 0,
            percentage: data.percentage || 0,
            correct_count: data.correct_count || 0,
            total_questions: data.total_questions || 0,
            part_a_score: data.part_a_score || 0,
            part_b_score: data.part_b_score || 0,
            part_a_max: data.part_a_max || 75,
            part_b_max: data.part_b_max || 25,
            status: data.status || "completed",
            completed_at: data.completed_at || new Date().toISOString(),
            question_results: data.question_results || [],
          })
        }
      } catch (error) {
        console.error("Failed to fetch result:", error)
      } finally {
        setLoadingQuestions(false)
      }
    }

    fetchResult()
  }, [exam_id])

  if (loadingQuestions) {
    return <div className="center"><Spinner size="large" /></div>
  }

  if (!result) {
    return <div className="center">Examination result not found</div>
  }

  const { 
    score, percentage, correct_count, total_questions,
    part_a_score, part_b_score, part_a_max, part_b_max,
    status, completed_at, question_results
  } = result

  // Compute performance band
  let performanceBand = "Competent"
  if (percentage >= 80) performanceBand = "Distinguished"
  else if (percentage >= 65) performanceBand = "Proficient"
  else if (percentage >= 50) performanceBand = "Competent"
  else performanceBand = "Not yet competent"

  return (
    <div className="results-page">
      <header className="results-header">
        <Card className="result-card">
          <Card.Header>
            <Typography.Title3>Examination Results</Typography.Title3>
          </Card.Header>
          <Card.Meta>
            <Typography.Paragraph>
              <strong>Status:</strong> {status}
            </Typography.Paragraph>
            <Typography.Paragraph>
              <strong>Completed:</strong> {completed_at ? new Date(completed_at).toLocaleString() : "N/A"}
            </Typography.Paragraph>
          </Card.Meta>
          
          {/* Score Summary */}
          <Card.Body>
            <Typography.Paragraph>
              <strong>Score:</strong> {score} / {total_questions} questions
            </Typography.Paragraph>
            <Typography.Paragraph>
              <strong>Percentage:</strong> {percentage.toFixed(2)}%
            </Typography.Paragraph>
            <Typography.Paragraph>
              <strong>Correct Answers:</strong> {correct_count} out of {total_questions}
            </Typography.Paragraph>
            
            <Row>
              <Col span={8}>
                <Typography.Paragraph>
                  <strong>Part A (MCQ):</strong> {part_a_score}/{part_a_max} marks
                </Typography.Paragraph>
              </Col>
              <Col span={8}>
                <Typography.Paragraph>
                  <strong>Part B (Prompt):</strong> {part_b_score}/{part_b_max} marks
                </Typography.Paragraph>
              </Col>
            </Row>
            
            <Typography.Paragraph>
              <strong>Performance Band:</strong> <Badge type={percentage >= 80 ? "success" : percentage >= 65 ? "info" : percentage >= 50 ? "warning" : "error"}>
                {performanceBand}
              </Badge>
            </Typography.Paragraph>
          </Card.Body>
        </Card>
      </header>

      {/* Question-by-Question Review */}
      <main className="results-main">
        <Card>
          <Card.Header>
            <Typography.Title3>Question-by-Question Review</Typography.Title3>
          </Card.Header>
          <Card.Body>
            {question_results.length === 0 ? (
              <Typography.Paragraph>
                No detailed question data available. The examination has been scored but individual question results are not stored.
              </Typography.Paragraph>
            ) : (
              <Table
                dataSource={question_results}
                columns={[
                  {
                    title: "Q#",
                    dataIndex: "question_id",
                    render: (text: any) => text || "-",
                  },
                  {
                    title: "Question",
                    dataIndex: "question_text",
                    width: "40%",
                    render: (text: any) => {
                      if (!text) return "-"
                      return text.length > 80 ? text.substring(0, 80) + "..." : text
                    },
                  },
                  {
                    title: "Student Answer",
                    dataIndex: "student_answer",
                    render: (text: any) => {
                      if (text === null) return "<span style='color: #8c8c8c'>Unanswered</span>"
                      return text
                    },
                  },
                  {
                    title: "Correct Answer",
                    dataIndex: "correct_answer",
                    render: (text: any) => text || "-",
                  },
                  {
                    title: "Result",
                    dataIndex: "is_correct",
                    render: (text: any, record: any) => {
                      if (record.is_correct === true) {
                        return <Typography.Type>Correct</Typography.Type>
                      } else if (record.is_correct === false) {
                        return <Typography.Type>Incorrect</Typography.Type>
                      } else {
                        return <Typography.Type>Unanswered</Typography.Type>
                      }
                    },
                  },
                  {
                    title: "Explanation",
                    dataIndex: "explanation",
                    width: "30%",
                    render: (text: any) => {
                      if (!text) return "No explanation available"
                      return text.length > 100 ? text.substring(0, 100) + "..." : text
                    },
                  },
                ]}
                loading={false}
              />
            )}
          </Card.Body>
        </Card>
      </main>

      {/* Action Footer */}
      <footer className="results-footer">
        <Button
          onClick={onRetry}
          disabled={true}
          style={{ marginRight: 10 }}
          >Retake</Button>
        <Button
          onClick={() => window.history.back()}
          >Back to Dashboard</Button>
      </footer>
    </div>
  )
}

export default ResultsPage