import React, { useEffect, useState } from "react"
import { Button, Card, Col, Row, Typography } from "antd"
import { useQuery, useMutation } from "@tanstack/react-query"

interface QuestionResult {
  question_id: number
  question_text: string
  score: number
}

interface ResultsPageProps {
  exam_id?: number
  exam_token?: string
}

const ResultsPage: React.FC<ResultsPageProps> = ({ exam_id = 0, exam_token = "" }) => {
  const [questions, setQuestions] = useState<QuestionResult[]>([])
  const [showResults, setShowResults] = useState(false)

  const handleFinish = (info: any) => {
    setShowResults(true)
  }

  return (
    <div>
      <h2>Results Page</h2>
      <p>Exam ID: {exam_id}</p>
      <p>Exam Token: {exam_token}</p>
      <Button type="primary" onClick={handleFinish}>
        View Results
      </Button>
    </div>
  )
}

export default ResultsPage