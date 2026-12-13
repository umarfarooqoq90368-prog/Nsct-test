import React, { useState, useEffect } from "react"
import { Button, Card, Row, Col } from "react-bootstrap"

interface Question {
  id: number
  text: string
  options: string[]
  correctAnswer: number
  marked: boolean
}

interface ExamState {
  exam_id: number
  exam_token: string
  part: "A" | "B"
  duration_minutes: number
  start_time: string
  end_time?: string
  current_question_index: number
  answers: number[]
  submitted: boolean
}

const ExaminationPage: React.FC = () => {
  const [examState, setExamState] = useState<ExamState | null>(null)
  const [currentQuestion, setCurrentQuestion] = useState(0)
  const [showResults, setShowResults] = useState(false)

  // Mock exam data
  const questions: Question[] = [
    {
      id: 1,
      text: "What is the capital of France?",
      options: ["London", "Paris", "Berlin", "Madrid"],
      correctAnswer: 1,
      marked: false,
    },
    {
      id: 2,
      text: "What is 2 + 2?",
      options: ["3", "4", "5", "6"],
      correctAnswer: 1,
      marked: false,
    },
  ]

  if (!examState) {
    return (
      <div>
        <h2>Examination Page</h2>
        <p>Please start an examination to begin.</p>
        <Button variant="primary">Start Examination</Button>
      </div>
    )
  }

  if (showResults || currentQuestion >= questions.length) {
    return (
      <div>
        <h2>Examination Complete</h2>
        <p>You have completed the examination.</p>
        <Button variant="primary">View Results</Button>
      </div>
    )
  }

  const question = questions[currentQuestion]
  const handleNext = () => {
    setCurrentQuestion(currentQuestion + 1)
  }

  return (
    <div>
      <h2>Examination - Part {examState!.part}</h2>
      <p>Question {currentQuestion + 1} of {questions.length}</p>
      <Card>
        <Card.Header>{question.text}</Card.Header>
        <Card.Body>
          {question.options.map((option, i) => (
            <div key={i} className="mb-2">
              <Button
                key={option}
                variant="outline"
                onClick={() => handleNext()}
              >
                {option}
              </Button>
            </div>
          ))}
        </Card.Body>
      </Card>
      <div className="mt-3">
        <Button onClick={handleNext}>Next</Button>
      </div>
    </div>
  )
}

export default ExaminationPage