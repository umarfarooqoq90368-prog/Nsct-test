import React, { useEffect, useState } from "react"
import { Button, Card, Col, Row, Typography, Badge, Spinner, Form, Input } from "antd"
import { UseQuery, UseMutation } from "@tanstack/react-query"
import { 
  Home, FileText, Clock, Layout, 
  QuestionCircle, FileCheck, 
  CheckSquare, Flag, 
  Sync, Redo, 
  User, Setting 
} from "lucide-react"
import "./Examination.css"

interface QuestionData {
  id: number
  question_text: string
  option_a: string
  option_b: string
  option_c: string
  option_d: string
  correct_answer: string  // Kept for reference but not shown before submission
}

interface ExamState {
  exam_id: number
  exam_token: string
  part: string
  duration_minutes: number
  start_time: string
  end_time: string
  time_remaining_seconds: number
  questions: QuestionData[]
  current_question_index: number
  answers: Record<number, string>
  is_submitted: boolean
  is_expired: boolean
  questions_answered: number
  questions_flagged_for_review: number
}

const ExaminationPage: React.FC = () => {
  const [examState, setExamState] = useState<ExamState | null>(null)
  const [loading, setLoading] = useState(true)
  const [showResults, setShowResults] = useState(false)
  const [autoSaveTimer, setAutoSaveTimer] = useState<NodeJS.Timeout | null>(null)

  // Fetch examination state
  useEffect(() => {
    const loadExam = async () => {
      try {
        const res = await fetch("/api/examinations/start/?part=part_a&exam_type=mock")
        const data = await res.json()
        
        // Initialize exam state with answers object
        const initialAnswers: Record<number, string> = {}
        // We don't know question IDs yet, they'll be populated as we fetch questions
        
        setExamState({
          exam_id: data.examination_id,
          exam_token: data.exam_token,
          part: data.part,
          duration_minutes: data.duration_minutes,
          start_time: data.start_time,
          end_time: data.end_time,
          time_remaining_seconds: data.time_remaining_seconds,
          questions: [], // Will be populated
          current_question_index: 0,
          answers: initialAnswers,
          is_submitted: false,
          is_expired: false,
          questions_answered: 0,
          questions_flagged_for_review: 0,
        })
      } catch (error) {
        console.error("Failed to load examination:", error)
      } finally {
        setLoading(false)
      }
    }

    loadExam()
  }, [])

  // Periodic timer update - server-authoritative
  useEffect(() => {
    if (!examState || examState.is_submitted || examState.is_expired) return

    const interval = setInterval(async () => {
      try {
        const res = await fetch(`/api/examinations/status/?examination_id=${examState.exam_id}`)
        const data = await res.json()
        
        if (data.is_expired) {
          clearInterval(interval)
          setExamState(prev => ({
            ...prev,
            is_expired: true,
            time_remaining_seconds: 0,
          }))
          // Auto-submit
          setShowResults(true)
          return
        }
        
        if (data.time_remaining_seconds !== undefined) {
          setExamState(prev => ({
            ...prev,
            time_remaining_seconds: data.time_remaining_seconds,
          }))
        }
      } catch (error) {
        console.error("Timer error:", error)
      }
    }, 1000)

    return () => clearInterval(interval)
  }, [examState])

  // Auto-save answers every 10 seconds
  useEffect(() => {
    if (!examState || examState.is_submitted || examState.is_expired) return

    const timer = setInterval(() => {
      if (examState.current_question_index >= 0 && examState.answers[examState.current_question_index]) {
        // Record answer server-authoritatively
        fetch("/api/examinations/record-answer/", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": document.querySelector('[name=csrftoken]')?.value || "",
          },
          body: JSON.stringify({
            examination_id: examState.exam_id,
            question_id: examState.current_question_index + 1, // +1 because questions are 1-indexed
            answer: examState.answers[examState.current_question_index],
          }),
        }).catch(err => console.error("Auto-save error:", err))
      }
    }, 10000) // 10 seconds

    setAutoSaveTimer(timer)
    return () => clearInterval(timer)
  }, [examState])

  // Navigate to next question
  const nextQuestion = () => {
    if (!examState || examState.is_submitted || examState.is_expired) return
    
    const nextIndex = examState.current_question_index + 1
    if (nextIndex < examState.questions.length) {
      // Auto-save current answer before navigating
      const currentAnswer = examState.answers[examState.current_question_index]
      if (currentAnswer) {
        fetch("/api/examinations/record-answer/", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            examination_id: examState.exam_id,
            question_id: examState.current_question_index + 1,
            answer: currentAnswer,
          }),
        }).catch(err => console.error("Navigate save error:", err))
      }
      
      setExamState(prev => ({
        ...prev,
        current_question_index: nextIndex,
      }))
    }
  }

  // Navigate to previous question
  const prevQuestion = () => {
    if (!examState || examState.is_submitted || examState.is_expired) return
    
    const prevIndex = examState.current_question_index - 1
    if (prevIndex >= 0) {
      setExamState(prev => ({
        ...prev,
        current_question_index: prevIndex,
      }))
    }
  }

  // Select an answer option
  const selectAnswer = (option: string) => {
    if (!examState || examState.is_submitted || examState.is_expired) return
    
    // Auto-save the selected answer
    setExamState(prev => ({
      ...prev,
      answers: {
        ...prev.answers,
        [prev.current_question_index]: option,
      },
    }))
    
    // Record server-authoritatively
    fetch("/api/examinations/record-answer/", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        examination_id: examState.exam_id,
        question_id: examState.current_question_index + 1,
        answer: option,
      }),
    }).catch(err => console.error("Answer save error:", err))
  }

  // Flag question for review
  const flagForReview = () => {
    if (!examState) return
    
    setExamState(prev => {
      let newFlagged = prev.questions_flagged_for_review
      if (prev.answers[prev.current_question_index]) {
        newFlagged += 1
      }
      return {
        ...prev,
        questions_flagged_for_review: newFlagged,
      }
    })
  }

  // Submit examination
  const handleSubmit = async () => {
    if (!examState) return
    
    // Record any remaining unanswered questions
    for (let i = 0; i < examState.questions.length; i++) {
      if (!examState.answers[i]) {
        // Mark as unanswered (empty string or "未作答")
        // We'll just record what's there
      }
    }
    
    // Final auto-save of all answers
    if (examState.answers && Object.keys(examState.answers).length > 0) {
      fetch("/api/examinations/submit/", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": document.querySelector('[name=csrftoken]')?.value || "",
        },
        body: JSON.stringify({
          examination_id: examState.exam_id,
          answers: examState.answers,
          time_spent_seconds: (examState.duration_minutes * 60 - examState.time_remaining_seconds),
        }),
      }).then(async (res) => {
        const data = await res.json()
        setExamState(prev => ({
          ...prev,
          is_submitted: true,
        }))
        setShowResults(true)
      }).catch(err => console.error("Submit error:", err))
    } else {
      setShowResults(true)
    }
  }

  if (loading) {
    return <div className="center"><Spinner size="large" /></div>
  }

  if (!examState) {
    return <div className="center">Examination configuration not found</div>
  }

  if (examState.is_expired || showResults) {
    // Show results page
    return <ResultsPage 
      exam_id={examState.exam_id}
      exam_token={examState.exam_token}
      onRetry={false}
    />
  }

  // Main examination interface
  const { 
    exam_id, exam_token, part, duration_minutes,
    time_remaining_seconds, questions, current_question_index,
    answers, is_submitted, is_expired,
    questions_answered, questions_flagged_for_review
  } = examState

  const { duration_minutes: dur, section_i_marks, section_ii_marks } = examState || {}
  
  // Calculate percentage based on time
  const totalQuestions = questions.length
  const currentQuestion = questions[current_question_index]
  const currentAnswer = answers[current_question_index] || ""

  return (
    <div className="examination-page">
      <header className="exam-header">
        <div className="exam-info">
          <Badge type="info">
            {part.toUpperCase()} Examination
          </Badge>
          <span>#{exam_id}</span>
        </div>
        <div className="timer-display">
          <Clock size="14" /> {time_remaining_seconds} seconds
        </div>
      </header>

      <div className="exam-container">
        {/* Question Palette */}
        <div className="question-palette">
          {questions.map((q, idx) => (
            <div
              key={q.id}
              className={`palette-item ${answers[idx] ? 'answered' : 'unanswered'} ${idx === current_question_index ? 'current' : ''}`}
              onClick={() => {
                setExamState(prev => ({
                  ...prev,
                  current_question_index: idx,
                }))
              }}
            >
              {idx + 1}
            </div>
          ))}
        </div>

        {/* Question Area */}
        <div className="question-area">
          {currentQuestion ? (
            <Card className="question-card">
              <Card.Header>
                <Typography.Title3>Question {current_question_index + 1} of {totalQuestions}</Typography.Title3>
              </Card.Header>
              <Card.Meta>
                <Typography.Paragraph>{currentQuestion.question_text}</Typography.Paragraph>
              </Card.Meta>
              
              <Card.Body>
                <Typography.Paragraph>
                  <strong>Select your answer:</strong>
                </Typography.Paragraph>
                
                <Form
                  initialValues={{ answer: currentAnswer }}
                  onFinish={({ answer }) => selectAnswer(answer)}
                >
                  <Form.Item>
                    <Button.Group size="large" vertical>
                      <Form.Item label="Option A">
                        <Button
                          type="primary"
                          selected={currentAnswer === 'A'}
                          onClick={() => selectAnswer('A')}
                        >
                          {currentQuestion.option_a}
                        </Button>
                      </Form.Item>
                      <Form.Item label="Option B">
                        <Button
                          type="primary"
                          selected={currentAnswer === 'B'}
                          onClick={() => selectAnswer('B')}
                        >
                          {currentQuestion.option_b}
                        </Button>
                      </Form.Item>
                      <Form.Item label="Option C">
                        <Button
                          type="primary"
                          selected={currentAnswer === 'C'}
                          onClick={() => selectAnswer('C')}
                        >
                          {currentQuestion.option_c}
                        </Button>
                      </Form.Item>
                      <Form.Item label="Option D">
                        <Button
                          type="primary"
                          selected={currentAnswer === 'D'}
                          onClick={() => selectAnswer('D')}
                        >
                          {currentQuestion.option_d}
                        </Button>
                      </Form.Item>
                    </Button.Group>
                  </Form.Item>
                </Form>
                
                {currentAnswer && (
                  <Typography.Paragraph>
                    <small>
                      {currentAnswer === 'A' ? currentQuestion.option_a :
                       currentAnswer === 'B' ? currentQuestion.option_b :
                       currentAnswer === 'C' ? currentQuestion.option_c :
                       currentQuestion.option_d} 
                      marked as your answer</small>
                  </Typography.Paragraph>
                )}
              </Card.Body>
              
              <Card.Footer>
                <Row>
                  <Col span={12}>
                    <Button
                      type="primary"
                      onClick={prevQuestion}
                      disabled={current_question_index === 0}
                      style={{ width: "100%" }}
                    >
                      <LeftRounded /> Previous
                    </Button>
                  </Col>
                  <Col span={12}>
                    <Button
                      type="primary"
                      onClick={nextQuestion}
                      disabled={current_question_index >= totalQuestions - 1}
                      style={{ width: "100%" }}
                    >
                      Next <RightRounded />
                    </Button>
                  </Col>
                </Row>
              </Card.Footer>
            </Card>
          ) : (
            <div className="center">
              <Spinner size="large" /> Loading question...
            </div>
          )}
        </div>
      </div>

      {/* Footer navigation */}
      <footer className="exam-footer">
        <Button
          disabled={is_submitted || is_expired}
          type="primary"
          onClick={handleSubmit}
          style={{ width: "100%", marginTop: 20 }}
        >
          {is_submitted ? "Submitted" : is_expired ? "Time Expired" : "Submit Examination"}
        </Button>
      </footer>
    </div>
  )
}

export default ExaminationPage